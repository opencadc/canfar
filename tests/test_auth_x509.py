"""Tests for X.509 certificates and the CADC credential service."""

from __future__ import annotations

import base64
import datetime as dt

import pytest
from cryptography.x509 import load_pem_x509_certificate

from canfar.auth import x509
from canfar.models.auth import X509Credential
from tests.helpers.config import generate_cert
from tests.helpers.platform import REGISTRY_URL

CAPABILITIES = "https://cred.example/cred/capabilities"
GENERATE = "https://cred.example/cred/generate"


def _cred(*methods: str) -> str:
    """Describe a credential service with the given security methods."""
    security = "".join(
        f'<securityMethod standardID="ivo://ivoa.net/sso#{method}"/>'
        for method in methods
    )
    return (
        '<vosi:capabilities xmlns:vosi="http://www.ivoa.net/xml/VOSICapabilities/v1.0">'
        '<capability standardID="ivo://ivoa.net/std/CDP#proxy-1.0">'
        f'<interface><accessURL use="base">{GENERATE}</accessURL>{security}'
        "</interface></capability></vosi:capabilities>"
    )


@pytest.fixture
def path(tmp_path):
    """Path of a certificate that is valid for one day."""
    path = tmp_path / "cert.pem"
    generate_cert(path)
    return path


@pytest.fixture
def service(serve, path, monkeypatch, tmp_path):
    """Answer as the CADC credential service to one user at the prompt."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr("builtins.input", {"Username: ": "astronomer"}.__getitem__)
    monkeypatch.setattr("getpass.getpass", {"Password: ": "secret"}.__getitem__)
    return lambda **replies: serve(
        {
            REGISTRY_URL: f"ivo://cadc.nrc.ca/cred = {CAPABILITIES}\n",
            CAPABILITIES: _cred("tls-with-certificate", "BasicAA"),
            GENERATE: path.read_text(),
        }
        | replies
    )


def test_inspect_reads_path_and_expiry(path, tmp_path):
    """``inspect`` follows a link to the real file."""
    link = tmp_path / "link.pem"
    link.symlink_to(path)
    expires = load_pem_x509_certificate(path.read_bytes()).not_valid_after_utc

    assert x509.inspect(link) == {
        "path": str(path.resolve()),
        "expiry": expires.timestamp(),
    }


def test_valid_names_the_unusable_file(path, tmp_path):
    """The error says whether the file is missing, a folder or unreadable."""
    with pytest.raises(FileNotFoundError, match="does not exist"):
        x509.valid(tmp_path / "missing.pem")
    with pytest.raises(ValueError, match="is not a file"):
        x509.valid(tmp_path)
    path.chmod(0o000)
    with pytest.raises(PermissionError, match="is not readable"):
        x509.valid(path)


def test_expiry_rejects_unusable_certificates(path, tmp_path):
    """A missing file expires at zero. A broken, future or expired one raises."""
    assert x509.expiry(tmp_path / "missing.pem") == 0.0

    path.write_text("this is not a valid certificate")
    with pytest.raises(x509.CertificateError, match="Unable to load PEM file"):
        x509.expiry(path)

    generate_cert(path, not_before_days=2, valid_for_days=5)
    with pytest.raises(x509.CertificateError, match=r"valid from .+ until .+; current"):
        x509.expiry(path)

    generate_cert(path, expired=True)
    with pytest.raises(x509.CertificateError, match="expired on") as caught:
        x509.expiry(path)
    assert caught.value.expired_at < dt.datetime.now(dt.UTC)


def test_login_saves_a_certificate_for_the_prompted_user(service, path, tmp_path):
    """Only the owner can read the saved certificate."""
    requests = service()
    saved = tmp_path / ".ssl/cadcproxy.pem"
    record = X509Credential(idp="test")

    assert x509.authenticate_credential(record) is record

    assert {"path": str(record.path), "expiry": record.expiry} == x509.inspect(saved)
    assert saved.read_text() == path.read_text()
    assert saved.stat().st_mode & 0o777 == 0o600
    assert requests[-1].url.params["daysValid"] == "30"
    login = base64.b64encode(b"astronomer:secret").decode()
    assert requests[-1].headers["Authorization"] == f"Basic {login}"


def test_gather_takes_the_username_and_path(service, tmp_path):
    """A given username and path replace the prompt and the default."""
    requests = service()

    found = x509.gather(username="testuser", cert_path=tmp_path / "test.pem")

    assert found == x509.inspect(tmp_path / "test.pem")
    login = base64.b64encode(b"testuser:secret").decode()
    assert requests[-1].headers["Authorization"] == f"Basic {login}"


def test_the_key_waits_until_the_file_is_private(service, monkeypatch, tmp_path):
    """``gather`` writes nothing to a file that others can still read."""
    service()
    saved = tmp_path / "test.pem"
    saved.write_text("old")

    def refuse(*_):
        raise PermissionError

    monkeypatch.setattr("pathlib.Path.chmod", refuse)

    with pytest.raises(ValueError, match="Failed to obtain X509"):
        x509.gather(username="testuser", cert_path=saved)

    assert saved.read_text() == "old"


@pytest.mark.parametrize(
    ("password", "replies", "message", "sent"),
    [
        ("", {}, "Password cannot be empty", 0),
        ("wrong", {REGISTRY_URL: 401}, "401 Unauthorized", 1),
        ("secret", {REGISTRY_URL: "ivo://a = b"}, "registry does not list ivo", 1),
        ("secret", {CAPABILITIES: _cred("x")}, "offers no password login", 2),
    ],
)
def test_refused_login_saves_nothing(
    service, monkeypatch, tmp_path, password, replies, message, sent
):
    """Each refusal names its cause and ends the requests."""
    monkeypatch.setattr("getpass.getpass", lambda _: password)
    requests = service(**replies)
    record = X509Credential(idp="test")

    with pytest.raises(
        ValueError, match=r"Failed to authenticate .+: Failed to obtain X509"
    ) as caught:
        x509.authenticate_credential(record)

    assert message in str(caught.value)
    assert len(requests) == sent
    assert (record.path, record.expiry) == (None, 0.0)
    assert not (tmp_path / ".ssl").exists()
