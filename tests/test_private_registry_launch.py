"""Tests for the Container Registry credential of a private launch."""

from __future__ import annotations

from base64 import b64encode
from itertools import product

import pytest
import yaml

from canfar.exceptions.session import RegistryCredentialsRequired
from canfar.models.session import CreateRequest

HEADER = "X-Skaha-Registry-Auth"
SAVED = {
    "images.canfar.net": {"username": "ada", "secret": "saved-ada"},
    "harbor.example": {"username": "bob", "secret": "saved-bob"},
}
USER, SECRET = "CANFAR_REGISTRY__USERNAME", "CANFAR_REGISTRY__SECRET"
ENVIRONMENTS = (
    {},
    {USER: "robot"},
    {SECRET: "env-s3cret"},
    {USER: "robot", SECRET: "env-s3cret"},
    {USER.lower(): "robot", SECRET.lower(): "env-s3cret"},
)


def _header(username: str, secret: str) -> str:
    return b64encode(f"{username}:{secret}".encode()).decode()


async def test_every_private_launch_decision(
    call, serve, config_path, monkeypatch, caplog
):
    """The saved credential comes before the environment. A public launch sends none."""
    requests = serve(lambda _: "proto-id\n")
    caplog.set_level("DEBUG", logger="canfar.models.config")
    hosts = list(SAVED)
    cases = product(
        (False, True), hosts, ([], hosts[:1], hosts[1:], hosts), ENVIRONMENTS, (0, 1)
    )
    for case in cases:
        private, host, saved, environment, url = case
        config = {"version": 3, "registries": {name: SAVED[name] for name in saved}}
        content = yaml.dump(config)
        config_path.write_text(content)
        requests.clear()
        caplog.clear()

        with monkeypatch.context() as patched:
            for name, value in environment.items():
                patched.setenv(name, value)
            if url:
                patched.setenv("CANFAR_REGISTRY__URL", "https://images.canfar.net/v2")
            try:
                image = f"{host}/proj/img:1"
                created = await call("create", "proto", image, private=private)
            except RegistryCredentialsRequired as error:
                created = str(error)

        headers = [request.headers.get(HEADER) for request in requests]
        fallback = False
        if not private:
            expected = ["proto-id"], [None]
        elif host in saved:
            expected = ["proto-id"], [_header(**SAVED[host])]
        elif len(environment) == 2:
            expected, fallback = (["proto-id"], [_header("robot", "env-s3cret")]), True
        else:
            expected = (
                (
                    f"No container registry credential for {host}. "
                    f"Run `canfar registry login {host}`, or set {USER} and {SECRET}."
                ),
                [],
            )
        assert (case, created, headers) == (case, *expected)
        notice = f"No saved registry credential for {host}; using {USER} and {SECRET}"
        assert (case, caplog.messages) == (case, [notice] if fallback else [])
        assert config_path.read_text() == content


async def test_only_private_posts_carry_the_credential(call, serve, config_path):
    config_path.write_text(yaml.dump({"version": 3, "registries": SAVED}))
    requests = serve(lambda request: "id" if request.method == "POST" else [])
    names = {"name": "proto", "image": "images.canfar.net/lisa/lab"}

    await call("create", CreateRequest(**names, kind="headless", private=True))
    await call("create", **names, private=True, replicas=2)
    await call("create", **names, replicas=2)
    await call("fetch")

    header = _header(**SAVED["images.canfar.net"])
    assert [request.headers.get(HEADER) for request in requests] == [
        *[header] * 3,
        *[None] * 3,
    ]
    assert not any("private" in request.url.params for request in requests)

    request = CreateRequest(**names, kind="headless")
    with pytest.raises(TypeError, match="set private on the CreateRequest"):
        await call("create", request, private=True)
    assert len(requests) == 6
