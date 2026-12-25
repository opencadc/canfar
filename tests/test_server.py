"""Tests for Server Selection, discovery and ``enrich``."""

from __future__ import annotations

import asyncio
import inspect
from threading import Barrier
from unittest.mock import AsyncMock, MagicMock, call, patch

import httpx2
import pytest
from pydantic import AnyHttpUrl

import canfar.server
from canfar._server_discovery import (
    _discover_for_idp,
    _discovered_to_server,
    _validate_server,
)
from canfar.auth.x509 import expiry
from canfar.client import HTTPClient
from canfar.errors import ErrorCode
from canfar.exceptions.context import AuthContextError
from canfar.models.active import ActiveConfig
from canfar.models.auth import (
    Client,
    OIDCCredential,
    RuntimeCredential,
    Token,
    X509Credential,
)
from canfar.models.config import Configuration
from canfar.models.http import (
    ResourceRange,
    Server,
    ServerResources,
    SessionResources,
    VOSpaceService,
)
from canfar.models.registry import IVOARegistry, ServerProbe
from canfar.models.registry import Server as Record
from canfar.server import (
    ServerDiscoveryError,
    ServerFetchError,
    ServerSelectionRequiredError,
    activate,
    activate_authentication,
    discover,
    enrich,
    list_servers,
    use,
)
from canfar.utils.discover import extract
from canfar.utils.registry import RegistryEvidenceError, select_storage
from tests.helpers.config import oidc_credential, server_at
from tests.helpers.platform import (
    REGISTRY_URL,
    SRC_REGISTRY_URL,
    VOSPACE,
    capabilities,
    platform,
)

URI = "ivo://cadc.nrc.ca/skaha"
URL = "https://ws-uv.canfar.net/skaha"
ARC = VOSpaceService(uri="ivo://cadc.nrc.ca/arc", url="https://storage.example/arc")
ARC_CAPABILITIES = "https://storage.example/arc/capabilities"
KNOWN_RESOURCES = ServerResources(sessions=1)

pytestmark = pytest.mark.usefixtures("config_path")


def _server(**updates: object) -> Server:
    """Build a CADC Server record."""
    values = {
        "idp": "cadc",
        "name": "CADC-CANFAR",
        "uri": URI,
        "url": URL,
        "version": "v1",
        "auths": ["x509"],
    }
    return Server(**{**values, **updates})


def _config(
    *servers: Server,
    idp: str = "cadc",
    credentials: tuple[OIDCCredential | X509Credential, ...] = (),
    **active: object,
) -> Configuration:
    """Build a Configuration whose X.509 record has no certificate path."""
    records = (X509Credential(idp=idp), *credentials)
    return Configuration(
        active=ActiveConfig(**{"authentication": idp, "server": None, **active}),
        authentication={record.idp: record for record in records},
        servers={server.name: server for server in servers},
    )


@pytest.fixture
def found(monkeypatch):
    """Let discovery find the given Server records."""

    def install(*servers: Server) -> None:
        monkeypatch.setattr(
            "canfar._server_discovery._discover_for_idp",
            AsyncMock(return_value=list(servers)),
        )

    return install


def test_public_exports_declare_server_api():
    """A name added to or removed from the public API shows up here."""
    assert set(canfar.server.__all__) == {
        "ServerActivation",
        "ServerDiscoveryError",
        "ServerFetchError",
        "ServerSelectionRequiredError",
        "ServerSelectorError",
        "activate",
        "activate_authentication",
        "discover",
        "enrich",
        "list_servers",
        "use",
    }


def test_enrich_shows_the_types_of_storage_resource():
    """Signatures and docs show that ``None`` differs from no argument."""
    parameters = inspect.signature(enrich).parameters

    assert parameters["storage_resource"].annotation == (
        "RegistryResource | _Unset | None"
    )


def test_errors_expose_structured_codes():
    """An error keeps the code it is given, or uses that of its class."""
    error = ServerDiscoveryError("none found", code=ErrorCode.SERVER_NONE_AVAILABLE)

    assert error.code == ErrorCode.SERVER_NONE_AVAILABLE
    assert ServerFetchError("unreachable").code == ErrorCode.TRANSPORT_FAILURE


def test_list_returns_servers_for_active_idp():
    """The list leaves out Servers of other Identity Providers."""
    _config(_server(), server_at("sweden", idp="srcnet")).editor.save()

    assert [server.name for server in list_servers()] == ["CADC-CANFAR"]


def test_list_empty_when_no_servers_for_active_idp():
    """Without discovery, no saved Server means an empty list."""
    _config(_server(), idp="srcnet").editor.save()

    assert list_servers(discover_if_empty=False) == []


def test_activate_saves_active_selection_and_history():
    """The object and the file both remember the Server of the provider."""
    target = _server(resources=KNOWN_RESOURCES)
    config = _config(_server())

    with patch("canfar.server._validate_server", return_value=target):
        activation = activate("cadc", "CADC-CANFAR", config=config)

    assert activation.server == target
    for active in (config.active, Configuration().active):
        assert active.server == active.servers["cadc"] == "CADC-CANFAR"


def test_activate_resolves_remembered_selection_by_server_name():
    """Without a selector, this takes the Server last used with the provider."""
    config = _config(server_at("a"), server_at("b"), servers={"cadc": "b"})

    with patch("canfar.server._validate_server", side_effect=lambda item, **_: item):
        activation = activate("cadc", config=config)

    assert (activation.reason, activation.server.name) == ("remembered", "b")
    assert config.active.server == config.active.servers["cadc"] == "b"


def test_activate_without_selector_requires_prompt_for_multiple_servers():
    """The error lists the Servers that the user can choose from."""
    _config(server_at("first"), server_at("second")).editor.save()

    with pytest.raises(ServerSelectionRequiredError) as exc_info:
        activate("cadc")

    assert [server.name for server in exc_info.value.servers] == ["first", "second"]


@pytest.mark.parametrize("selector", [URI, "CADC-CANFAR"])
def test_use_saves_the_server_named_by_uri_or_name(selector):
    """``use`` checks the Server once before it saves the selection."""
    _config(_server()).editor.save()

    with patch(
        "canfar.server._validate_server", return_value=_server()
    ) as mock_validate:
        use(selector)

    mock_validate.assert_called_once()
    assert Configuration().active.server == "CADC-CANFAR"


def test_use_runs_discovery_on_miss_then_succeeds(found):
    """``use`` runs a discovery for a Server that is not saved yet."""
    _config(_server()).editor.save()
    found(server_at("uk"))

    with patch("canfar.server._validate_server", side_effect=lambda item, **_: item):
        use("ivo://uk.example/skaha")

    assert Configuration().active.server == "uk"


@pytest.mark.parametrize(
    ("selector", "failing", "error"),
    [
        ("missing-server", "discover", ServerDiscoveryError("registry down")),
        (URI, "_validate_server", ServerFetchError("context unavailable")),
    ],
)
def test_use_failure_leaves_active_unchanged(selector, failing, error):
    """Neither a failed lookup nor an unusable Server changes the selection."""
    _config(_server(), server="CADC-CANFAR").editor.save()

    with (
        patch(f"canfar.server.{failing}", side_effect=error),
        pytest.raises(type(error)),
    ):
        use(selector)

    assert Configuration().active.server == "CADC-CANFAR"


@pytest.mark.parametrize("operation", [activate, activate_authentication, discover])
def test_unknown_provider_is_a_key_error(serve, operation):
    """An unknown name sends no request."""
    requests = serve({})

    with pytest.raises(KeyError, match="unknown"):
        operation("unknown")

    assert requests == []


@pytest.mark.parametrize("saved", [False, True], ids=["given-config", "saved-config"])
def test_discover_keeps_one_deterministic_server_per_name(found, saved):
    """Results are in name order, the same in the file and the given object."""
    config = None if saved else _config()
    alpha, winner = server_at("Alpha"), server_at("z", name="Duplicate")
    found(winner, alpha, server_at("a", name="Duplicate"))

    assert discover("cadc", config=config) == [alpha, winner]

    servers = Configuration().servers
    assert [servers["Alpha"], servers["Duplicate"]] == [alpha, winner]
    if config is not None:
        assert list(config.servers.values()) == [alpha, winner]


def test_rediscovery_updates_a_known_name_and_adds_a_renamed_one(found):
    """Discovery matches Servers by name, even when two share a URI."""
    first = server_at("first")
    found(first)
    discover("cadc")
    found(
        first.model_copy(update={"url": AnyHttpUrl("https://moved.example/skaha")}),
        first.model_copy(update={"name": "renamed"}),
    )
    discover("cadc")

    servers = Configuration().servers
    assert str(servers["first"].url) == "https://moved.example/skaha"
    assert servers["first"].uri == servers["renamed"].uri == first.uri


def test_registry_retains_only_skaha_and_preferred_storage_records():
    """Discovery drops ``vault``, because the provider prefers ``arc``."""
    content = """
        ivo://cadc.nrc.ca/skaha=https://platform.example/skaha/capabilities
        ivo://cadc.nrc.ca/arc=https://storage.example/custom/capabilities
        ivo://cadc.nrc.ca/vault=https://storage.example/vault/capabilities
        ivo://other.example/arc=https://platform.example/skaha-arc/capabilities
    """
    resources = extract(IVOARegistry(name="CADC", content=content), leaf="arc")

    assert [(resource.uri, resource.url) for resource in resources] == [
        ("ivo://cadc.nrc.ca/skaha", "https://platform.example/skaha"),
        ("ivo://cadc.nrc.ca/arc", "https://storage.example/custom"),
        ("ivo://other.example/arc", "https://platform.example/skaha-arc"),
    ]


def test_registry_records_keep_their_own_environment():
    """A development record in a production registry fits no production Server."""
    content = """
        ivo://example.org/skaha=https://platform.example/skaha/capabilities
        ivo://example.org/cavern=https://storage.example/dev/capabilities
    """
    registry = IVOARegistry(name="SRCNet", source=SRC_REGISTRY_URL, content=content)
    endpoint, storage = extract(registry, leaf="cavern", dev=True)

    assert (endpoint.development, storage.development) == (False, True)
    assert select_storage(endpoint, [storage], strict=True) is None


def test_storage_pairs_by_namespace_even_from_another_registry():
    """The registry of the Server comes first. Two equal mirrors are ambiguous."""

    def record(uri: str, registry: str) -> Record:
        return Record(registry=registry, uri=uri, url="https://site.example")

    endpoint = record("ivo://one.example/skaha", "main")
    own = record("ivo://one.example/cavern", "main")
    mirrors = [record("ivo://one.example/cavern", f"mirror-{n}") for n in (1, 2)]
    other = record("ivo://two.example/cavern", "main")

    assert select_storage(endpoint, [other, mirrors[0]], strict=True) is mirrors[0]
    assert select_storage(endpoint, [*mirrors, own], strict=True) is own
    assert select_storage(endpoint, mirrors, strict=False) is None
    with pytest.raises(RegistryEvidenceError, match="Multiple preferred VOSpace"):
        select_storage(endpoint, mirrors, strict=True)


def test_discover_refreshes_primary_storage_and_keeps_manual_entries(serve):
    """Discovery keeps storage that the user added."""
    manual = VOSpaceService(uri="ivo://cadc.nrc.ca/custom", url="https://m.example")
    old = VOSpaceService(uri="ivo://cadc.nrc.ca/arc", url="https://old.example/arc")
    known = _server(name="canfar", storage={"canfar": old, "archive": manual})
    registry = f"""
        {URI}={URL}/capabilities
        ivo://cadc.nrc.ca/arc=https://storage.example/arc/capabilities
        ivo://cadc.nrc.ca/vault=https://storage.example/vault/capabilities
    """
    serve(
        {
            REGISTRY_URL: registry,
            URL: 200,
            f"{URL}/capabilities": capabilities(URL, "tls-with-certificate"),
            f"{URL}/v1/context": 404,
            ARC_CAPABILITIES: VOSPACE,
        }
    )

    [server] = discover("cadc", config=_config(known))

    assert server.storage == {"canfar": ARC, "archive": manual}
    assert Configuration().servers["canfar"].storage == server.storage


def test_activation_inspects_storage_that_discovery_did_not_find(serve):
    """Discovery accepts a Server without storage. Activation does not."""
    config = _config()
    serve(
        {
            REGISTRY_URL: f"{URI}={URL}/capabilities",
            URL: 200,
            f"{URL}/capabilities": capabilities(URL, "tls-with-certificate"),
            f"{URL}/v1/context": 404,
        }
    )

    [server] = discover("cadc", config=config, save=False)

    assert (server.version, server.storage) == ("v1", {})
    with pytest.raises(ServerFetchError, match="same-namespace 'arc' registry record"):
        activate("cadc", URI, config=config)


@pytest.mark.parametrize(
    ("answer", "usable"),
    [
        ("", False),
        ("<capabilities>", False),
        (httpx2.ConnectError("connection refused"), False),
        (httpx2.ReadTimeout("timed out"), False),
        (503, False),
        (capabilities(URL, version="v2"), False),
        (capabilities(URL, "token", version="v2.1"), True),
    ],
    ids=["empty", "malformed", "network", "timeout", "503", "partial", "success"],
)
def test_discover_merges_only_complete_capability_metadata(serve, answer, usable):
    """A broken or partial reply keeps what is known about a Server."""
    known = _server(name="canfar", resources=KNOWN_RESOURCES)
    update = {"version": "v2.1", "auths": ["oidc"]} if usable else {}
    expected = known.model_copy(update=update)
    config = _config(known)
    serve(
        {
            REGISTRY_URL: f"{URI}={URL}/capabilities",
            URL: 200,
            f"{URL}/capabilities": answer,
            f"{URL}/v2.1/context": 404,
        }
    )

    assert discover("cadc", config=config) == [expected]
    assert config.servers["canfar"] == expected
    assert Configuration().servers["canfar"] == expected


@pytest.mark.parametrize("answer", [401, httpx2.ConnectError("connection refused")])
def test_discover_failure_does_not_change_configuration(config_path, serve, answer):
    """The object and the file stay as they were when no Server is usable."""
    config = _config()
    config.editor.save()
    before = config.model_dump_json(), config_path.read_bytes()
    serve(
        {
            REGISTRY_URL: f"{URI}={URL}/capabilities",
            URL: 200,
            f"{URL}/capabilities": answer,
        }
    )

    with pytest.raises(ServerDiscoveryError, match="No servers discovered"):
        discover("cadc", config=config)

    assert (config.model_dump_json(), config_path.read_bytes()) == before


def test_discover_fails_when_no_registry_answers(serve):
    """An unreachable registry is an error, not an empty result."""
    serve({REGISTRY_URL: httpx2.ConnectError("connection refused")})

    with pytest.raises(ServerDiscoveryError, match="Failed to discover"):
        discover("cadc")


def test_discover_honors_dev_sources_and_timeout(serve):
    """``dev`` adds one registry, and every request uses the timeout."""
    dev_url = "https://rc-ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/reg/resource-caps"
    record = "ivo://keel-dev.example/skaha=https://keel-dev.example/capabilities"
    requests = serve(lambda request: record if request.method == "GET" else 503)

    for dev, sources in ((False, 1), (True, 2)):
        requests.clear()
        probes: list[ServerProbe] = []
        with pytest.raises(ServerDiscoveryError, match="No servers discovered"):
            discover("cadc", dev=dev, timeout=11, on_probe=probes.append)
        urls = [str(request.url) for request in requests if request.method == "GET"]
        assert len(urls) == sources
        assert (dev_url in urls) is dev
        assert bool(probes) is dev
        assert {request.extensions["timeout"]["read"] for request in requests} == {11}


def test_capability_enrichment_runs_concurrently_off_event_loop(serve):
    """Workers run at the same time, with a copy of the configuration."""
    sites = ("one", "two")
    records = (f"ivo://{x}.example/skaha=https://{x}/capabilities" for x in sites)
    serve(
        {SRC_REGISTRY_URL: "\n".join(records), "https://one": 200, "https://two": 200}
    )
    config = _config(idp="srcnet")
    config.authentication = {"srcnet": OIDCCredential(idp="srcnet")}
    both_running = Barrier(2, timeout=2)
    configs = []

    def convert(endpoint, idp, *, config, token, certificate, **_kwargs):
        assert (token, certificate) == ("current-token", None)
        configs.append(config)
        both_running.wait()
        site = endpoint.url.removeprefix("https://")
        probe = ServerProbe(name=site, uri=URI, url=URL, status="connected")
        return server_at(site, idp=idp), probe

    materialize = AsyncMock(return_value=RuntimeCredential(token="current-token"))
    with (
        patch("canfar._server_discovery._discovered_to_server", side_effect=convert),
        patch("canfar.utils.registry.runtime_credential", materialize),
    ):
        servers = discover("srcnet", config=config, save=False)

    assert [server.name for server in servers] == ["one", "two"]
    materialize.assert_awaited_once()
    assert all(item is not config for item in configs)


@pytest.mark.parametrize("source", ["refreshed", "environment"])
def test_worker_requests_use_a_token_prepared_up_front(serve, monkeypatch, source):
    """One refresh serves every worker, even if the new token expires at once."""
    expired = oidc_credential("srcnet", access_expiry=1.0)
    config = _config(idp="srcnet", credentials=(expired,))
    token_url, site = "https://oidc.example.com/token", "https://site.example/skaha"
    if source == "environment":
        config = _config(idp="srcnet")
        monkeypatch.setenv("CANFAR_TOKEN", "worker-token")
        monkeypatch.setenv("CANFAR_URL", f"{site}/v1")
    requests = serve(
        {
            SRC_REGISTRY_URL: f"ivo://site.example/skaha={site}/capabilities",
            site: 200,
            token_url: {"access_token": "worker-token", "expires_at": 1},
            f"{site}/capabilities": capabilities(site, "token"),
            f"{site}/v1/context": {"maxInteractiveSessions": 3},
        }
    )

    [server] = discover("srcnet", config=config, save=False)

    assert (server.version, server.resources) == ("v1", ServerResources(sessions=3))
    refreshes = [str(request.url) for request in requests].count(token_url)
    assert refreshes == (source == "refreshed")
    assert [
        (item.url.path, item.headers["Authorization"]) for item in requests[-2:]
    ] == [
        ("/skaha/capabilities", "Bearer worker-token"),
        ("/skaha/v1/context", "Bearer worker-token"),
    ]


def test_worker_requests_use_the_environment_certificate(serve, monkeypatch, pem):
    """Both requests use ``CANFAR_CERTIFICATE``, even without a saved record."""
    site = "https://site.example/skaha"
    monkeypatch.setenv("CANFAR_CERTIFICATE", pem.as_posix())
    monkeypatch.setenv("CANFAR_URL", f"{site}/v1")
    serve(
        {
            SRC_REGISTRY_URL: f"ivo://site.example/skaha={site}/capabilities",
            site: 200,
            f"{site}/capabilities": capabilities(site, "tls-with-certificate"),
            f"{site}/v1/context": 404,
        }
    )

    with patch.object(
        HTTPClient, "_get_ssl_context", return_value=MagicMock()
    ) as context:
        [server] = discover("srcnet", config=Configuration(), save=False)

        assert server.version == "v1"
        assert context.call_args_list == [call(pem), call(pem)]

        monkeypatch.setenv("CANFAR_URL", "https://other.example/skaha/v1")
        monkeypatch.setenv("CANFAR_CERTIFICATE", "/missing.pem")
        assert discover("srcnet", config=Configuration(), save=False)
    assert context.call_count == 2


@pytest.mark.parametrize("saved", ["access-token", None], ids=["login", "no-login"])
@pytest.mark.parametrize(
    ("url", "own"),
    [
        ("https://ALPHA.example:443/skaha/v1", True),
        ("http://alpha.example:443/skaha/v1", False),
        ("https://alpha.example:8443/skaha/v1", False),
        ("https://alpha.example.org/skaha/v1", False),
        ("", False),
    ],
)
def test_environment_token_goes_only_to_canfar_url(serve, monkeypatch, url, own, saved):
    """Every other Server gets the saved login, or no credential."""
    monkeypatch.setenv("CANFAR_TOKEN", "environment-token")
    monkeypatch.setenv("CANFAR_URL", url)
    credentials = (oidc_credential("srcnet", access=saved),) if saved else ()
    config = _config(idp="srcnet", credentials=credentials)
    replies = platform(SRC_REGISTRY_URL, "alpha.example", "beta.example")
    requests = serve(replies)
    login = f"Bearer {saved}" if saved else None
    alpha = ("alpha.example", "Bearer environment-token" if own else login)
    beta = ("beta.example", login)

    def sent(function, *arguments):
        requests.clear()
        function("srcnet", *arguments, config=config)
        return {
            (item.url.host, item.headers.get("Authorization"))
            for item in requests
            if item.method == "GET" and str(item.url) != SRC_REGISTRY_URL
        }

    assert sent(discover) == {alpha, beta}
    assert sent(activate, "alpha-example") == {alpha}
    assert sent(activate, "beta-example") == {beta}

    replies[SRC_REGISTRY_URL] = str(replies[SRC_REGISTRY_URL]).replace(
        "https://alpha.example/cavern", "https://beta.example/cavern"
    )
    assert sent(discover) == {alpha, beta}


@pytest.mark.parametrize("name", [None, "Broken"])
def test_unusable_capabilities_keep_registry_metadata(serve, name):
    """The result keeps the Server, with a name from its URI if necessary."""
    serve({"https://broken.example/capabilities": "<capabilities>"})
    record = Record(
        registry="SRCNet",
        uri="ivo://example.org/skaha",
        url="https://broken.example",
        name=name,
    )

    server, probe = _discovered_to_server(
        record, "srcnet", config=_config(idp="srcnet")
    )

    shown = name or "example-org"
    assert (server.idp, server.name, server.version) == ("srcnet", shown, None)
    assert str(server.url) == "https://broken.example/"
    assert (probe.name, probe.status) == (shown, "error")


@pytest.mark.parametrize(
    "credential",
    [OIDCCredential(idp="cadc"), oidc_credential("cadc", access_expiry=1.0)],
    ids=["incomplete", "refresh-fails"],
)
def test_discover_keeps_known_servers_without_usable_credentials(serve, credential):
    """The probe explains why the Server was not inspected."""
    known = _server(name="canfar")
    token = str(credential.endpoints.token)
    serve({REGISTRY_URL: f"{URI} = {URL}/capabilities", URL: 200, token: 503})
    config = _config(known, credentials=(credential,))
    probes: list[ServerProbe] = []

    assert discover("cadc", config=config, on_probe=probes.append) == [known]

    assert (probes[-1].status, probes[-1].detail) == (
        "error",
        "No usable credentials to inspect session capabilities.",
    )


def test_discover_reports_each_outcome_and_reads_resources(serve, caplog):
    """Each Server gets one final state. The one that answers also gets its limits."""
    outcomes = {
        "ok": ("connected", 200, None),
        "slow": ("timeout", httpx2.ConnectTimeout("timed out"), None),
        "down": ("unreachable", httpx2.ConnectError("not resolved"), None),
        "broken": ("error", 503, None),
        "late": ("timeout", 200, httpx2.ReadTimeout("timed out")),
        "refused": ("unreachable", 200, httpx2.ConnectError("refused")),
        "denied": ("error", 200, 403),
    }
    answers = {
        REGISTRY_URL: "\n".join(
            f"ivo://{host}.example/skaha=https://{host}.example/skaha/capabilities"
            for host in outcomes
        ),
        "https://ok.example/skaha/v1/context": {
            "cores": {"defaultRequest": 1, "defaultLimit": 2, "options": [1, 2, 4]},
            "maxInteractiveSessions": 3,
        },
    }
    for host, (_, probe, inspection) in outcomes.items():
        url = f"https://{host}.example/skaha"
        answers[url] = probe
        answers[f"{url}/capabilities"] = inspection or capabilities(url, "token")
    requests = serve(answers)
    probes: list[ServerProbe] = []
    config = _config()

    with caplog.at_level("DEBUG", "canfar._server_discovery"):
        [server] = discover("cadc", config=config, on_probe=probes.append)

    pending, settled = probes[:7], probes[7:]
    assert {probe.status for probe in pending} == {"pending"}
    assert {probe.name for probe in pending} == {f"{host}-example" for host in outcomes}
    assert {probe.name: probe.status for probe in settled} == {
        f"{host}-example": status for host, (status, *_) in outcomes.items()
    }
    [broken] = [probe for probe in settled if probe.name == "broken-example"]
    assert broken.detail == "HTTP 503 from https://broken.example/skaha"
    assert {line for line in caplog.messages if line.startswith("Server ")} == {
        f"Server {probe.name} {probe.status}: {probe.detail}"
        for probe in settled
        if probe.status != "connected"
    }
    assert server.name == "ok-example"
    assert server.resources == ServerResources(
        flexible=SessionResources(cores=ResourceRange(min=1, max=2)),
        fixed=SessionResources(cores=ResourceRange(min=1, max=4)),
        sessions=3,
    )
    assert config.servers["ok-example"] == server
    assert Configuration().servers["ok-example"] == server
    assert not any("X-Skaha-Registry-Auth" in item.headers for item in requests)


async def test_one_slow_endpoint_does_not_delay_the_others(serve):
    """Discovery asks one Server for its details while another has not answered."""
    released = asyncio.Event()

    async def answer(request: httpx2.Request) -> httpx2.Response:
        if str(request.url) == SRC_REGISTRY_URL:
            text = "\n".join(
                f"ivo://{host}.example/skaha=https://{host}.example/capabilities"
                for host in ("slow", "fast", "dev")
            )
            return httpx2.Response(200, text=text)
        if request.url.host == "slow.example":
            await released.wait()
            message = "timed out"
            raise httpx2.ConnectTimeout(message)
        return httpx2.Response(200)

    def on_probe(probe: ServerProbe) -> None:
        if probe.status == "connected":
            released.set()

    fast = ServerProbe(name="fast", uri=URI, url=URL, status="connected")
    serve(answer)
    _config(idp="srcnet").editor.save()
    with patch(
        "canfar._server_discovery._discovered_to_server",
        return_value=(server_at("fast"), fast),
    ):
        servers = await asyncio.wait_for(
            _discover_for_idp("srcnet", config=Configuration(), on_probe=on_probe),
            timeout=5,
        )

    assert [server.name for server in servers] == ["fast"]


def test_activation_enriches_resources_and_round_trips_server_name(serve):
    """Activation saves the version, login modes and limits of the Server."""
    known = _server(storage={"CADC-CANFAR": ARC}, resources=KNOWN_RESOURCES)
    context = {
        "cores": {"defaultRequest": 1, "defaultLimit": 2, "options": [1, 34]},
        "memoryGB": {"defaultRequest": 2, "defaultLimit": 4, "options": [1, 384]},
        "gpus": {"options": []},
        "maxInteractiveSessions": 5,
    }
    requests = serve(
        {
            ARC_CAPABILITIES: VOSPACE,
            f"{URL}/capabilities": capabilities(URL, "token", version="v2"),
            f"{URL}/v2/context": context,
        }
    )

    server = activate("cadc", "CADC-CANFAR", config=_config(known), timeout=7).server

    assert server.model_dump(mode="json") == {
        **known.model_dump(mode="json"),
        "version": "v2",
        "auths": ["oidc"],
        "resources": {
            "flexible": {"cores": {"min": 1, "max": 2}, "ram": {"min": 2, "max": 4}},
            "fixed": {"cores": {"min": 1, "max": 34}, "ram": {"min": 1, "max": 384}},
            "gpus": {"min": 0, "max": 0},
            "sessions": 5,
        },
    }
    saved = Configuration()
    assert saved.active.server == "CADC-CANFAR"
    assert saved.servers["CADC-CANFAR"] == server
    assert [request.url.path for request in requests] == [
        "/arc/capabilities",
        "/skaha/capabilities",
        "/skaha/v2/context",
    ]
    for request in requests:
        assert set(request.extensions["timeout"].values()) == {7}


@pytest.mark.parametrize(
    "answer",
    [
        httpx2.ConnectError("context unavailable"),
        404,
        b"{",
        {"cores": {"default-limit": 16}},
    ],
    ids=["transport", "missing", "parse", "validation"],
)
def test_activation_keeps_known_resources_when_context_is_unusable(serve, answer):
    """Limits are optional, so a bad reply does not stop activation."""
    known = _server(storage={"CADC-CANFAR": ARC}, resources=KNOWN_RESOURCES)
    serve(
        {
            ARC_CAPABILITIES: VOSPACE,
            f"{URL}/capabilities": capabilities(URL, "token"),
            f"{URL}/v1/context": answer,
        }
    )

    server = activate("cadc", "CADC-CANFAR", config=_config(known)).server

    assert (server.name, server.resources) == ("CADC-CANFAR", KNOWN_RESOURCES)


@pytest.mark.parametrize("strict", [False, True])
@pytest.mark.parametrize("mode", ["oidc", "x509"])
def test_enrich_handles_invalid_saved_authentication_without_state_change(
    config_path, serve, tmp_path, mode, strict
):
    """Unusable credentials send and change nothing. The error shows no secret."""
    if mode == "oidc":
        credential: OIDCCredential | X509Credential = OIDCCredential(
            idp="cadc",
            client=Client(identity="client", secret="client-secret"),
            token=Token(refresh="refresh-secret"),
        )
    else:
        credential = X509Credential(idp="cadc", path=tmp_path, expiry=9_999_999_999.0)
    config = _config(_server(), credentials=(credential,), server="CADC-CANFAR")
    config.editor.save()
    before = config.model_dump_json(), config_path.read_bytes()
    requests = serve({})

    if strict:
        with pytest.raises(ServerFetchError) as exc_info:
            enrich(_server(), config=config)
        assert isinstance(exc_info.value.__cause__, AuthContextError)
        assert "-secret" not in str(exc_info.value)
    else:
        assert enrich(_server(), config=config, strict=False) == _server()

    assert requests == []
    assert (config.model_dump_json(), config_path.read_bytes()) == before


def test_enrich_returns_validated_capability_metadata(serve):
    """The reply sets the URL, version and login modes. The limits stay."""
    known = server_at("known", resources=KNOWN_RESOURCES)
    api = "https://api.example/skaha"
    serve(
        {
            "https://known.example/skaha/capabilities": capabilities(
                api, "token", "tls-with-certificate", version="v2"
            )
        }
    )

    assert enrich(known, config=_config(known)) == known.model_copy(
        update={
            "url": AnyHttpUrl(api),
            "version": "v2",
            "auths": ["x509", "oidc"],
        }
    )


@pytest.mark.parametrize(
    ("record", "mode", "sent", "auths"),
    [
        ("oidc", "token", ("Bearer access-token", "OIDC"), ["oidc"]),
        ("x509", "tls-with-certificate", (None, "X509"), ["x509"]),
        (None, "token", (None, None), ["oidc"]),
    ],
)
def test_enrich_uses_target_authentication_without_selecting_it(
    config_path, serve, pem, record, mode, sent, auths
):
    """The request uses the record of the target, not the active one."""
    credentials: tuple[OIDCCredential | X509Credential, ...] = ()
    if record == "oidc":
        credentials = (oidc_credential("srcnet"),)
    elif record == "x509":
        credentials = (X509Credential(idp="srcnet", path=pem, expiry=expiry(pem)),)
    target = server_at("target", idp="srcnet")
    config = _config(_server(), credentials=credentials, server="CADC-CANFAR")
    before = config.model_dump_json()
    url = "https://target.example/skaha"
    requests = serve({f"{url}/capabilities": capabilities(url, mode)})

    assert enrich(target, config=config).auths == auths

    [request] = requests
    headers = request.headers
    assert (
        headers.get("Authorization"),
        headers.get("X-Skaha-Authentication-Type"),
    ) == sent
    assert headers["Accept"] == "application/xml"
    assert "Content-Type" not in headers
    assert "X-Skaha-Registry-Auth" not in headers
    assert config.model_dump_json() == before
    assert not config_path.exists()


@pytest.mark.parametrize("token_answer", ["refreshed", 503])
def test_target_refresh_is_saved_without_selecting_its_server(
    config_path, serve, token_answer
):
    """Only a successful refresh changes the file, and only the tokens in it."""
    config = _config(
        _server(),
        credentials=(oidc_credential("srcnet", access_expiry=1.0),),
        server="CADC-CANFAR",
    )
    config.editor.save()
    before = config.model_dump_json(), config_path.read_bytes()
    active, servers = config.active.model_copy(deep=True), dict(config.servers)
    site = "https://target.example/skaha"
    target = server_at(
        "target", idp="srcnet", storage={"target": ARC}, version=None, auths=None
    )
    if token_answer == "refreshed":
        token_answer = {
            "access_token": "opaque-refreshed-access-token",
            "refresh_token": "rotated-refresh",
            "token_type": "Bearer",
            "expires_in": 300,
        }
    requests = serve(
        {
            "https://oidc.example.com/token": token_answer,
            ARC_CAPABILITIES: VOSPACE,
            f"{site}/capabilities": capabilities(site, "token", version="v2"),
            f"{site}/v2/context": 503,
        }
    )

    if token_answer == 503:
        with pytest.raises(ServerFetchError, match="Failed to fetch capabilities"):
            enrich(target, config=config)
        assert {str(item.url) for item in requests} == {
            "https://oidc.example.com/token"
        }
        assert (config.model_dump_json(), config_path.read_bytes()) == before
        return

    assert _validate_server(target, config=config).version == "v2"
    assert [item.headers["Authorization"] for item in requests[1:]] == [
        "Bearer opaque-refreshed-access-token"
    ] * 3
    for state in (config, Configuration()):
        assert (state.active, state.servers["CADC-CANFAR"]) == (
            active,
            servers["CADC-CANFAR"],
        )
        token = state.authentication["srcnet"].token.access
        assert token.get_secret_value() == "opaque-refreshed-access-token"
    assert config.servers == servers


@pytest.mark.parametrize("mode", ["missing", "malformed", "unreachable"])
def test_storage_inspection_fail_or_keep_outcomes(serve, mode):
    """With ``strict``, a storage failure raises. Without it, the Server stays."""
    storage = Record(registry="CADC", uri=str(ARC.uri), url=str(ARC.url))
    answer = (
        httpx2.ConnectError("storage unavailable")
        if mode == "unreachable"
        else "<capabilities />"
    )
    serve({ARC_CAPABILITIES: answer, f"{URL}/capabilities": answer})
    access = {
        "config": _config(),
        "storage_resource": None if mode == "missing" else storage,
    }

    assert enrich(_server(), **access, strict=False) == _server()
    with pytest.raises(ServerFetchError, match="VOSpace Service") as exc_info:
        enrich(_server(), **access)
    if mode == "malformed":
        assert isinstance(exc_info.value.__cause__, ValueError)


def test_enrich_keeps_the_server_only_when_not_strict(serve):
    """``strict`` decides whether a bad reply raises. A bug in the code always does."""
    server = _server(version=None, auths=None)
    serve({f"{URL}/capabilities": "<capabilities>"})
    assert enrich(server, config=_config(), strict=False) == server
    with pytest.raises(ServerFetchError, match="Failed to fetch capabilities"):
        enrich(server, config=_config())

    serve({f"{URL}/capabilities": AssertionError("a defect")})
    for strict in (False, True):
        with pytest.raises(AssertionError, match="a defect"):
            enrich(server, config=_config(), strict=strict)
