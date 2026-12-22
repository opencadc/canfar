"""Tests for structured errors and machine output."""

from __future__ import annotations

import json

import httpx2
import pytest
import yaml

from canfar.cli import machine, output
from canfar.cli.output import OutputMode
from canfar.errors import ErrorCode, StructuredError
from canfar.exceptions.context import AuthContextError, AuthExpiredError
from canfar.models.http import Server


def test_error_codes_are_stable():
    """Scripts match these values, so changing one breaks them."""
    assert {code.name: code.value for code in ErrorCode} == {
        "AUTHENTICATION_REQUIRED": "authentication.required",
        "AUTHENTICATION_CREDENTIAL_MISSING": "authentication.credential_missing",
        "AUTHENTICATION_EXPIRED": "authentication.expired",
        "AUTHENTICATION_CREDENTIAL_INVALID": "authentication.credential_invalid",
        "SERVER_DISCOVERY_FAILED": "server.discovery_failed",
        "SERVER_NONE_AVAILABLE": "server.none_available",
        "CONFIG_INVALID": "config.invalid",
        "LOGGING_INVALID_ENV_VALUE": "logging.invalid_env_value",
        "LOGGING_INVALID_FILE_PATH": "logging.invalid_file_path",
        "LOGGING_FILE_SINK_UNAVAILABLE": "logging.file_sink_unavailable",
        "TRANSPORT_FAILURE": "transport.failure",
        "COMMAND_VALIDATION_FAILED": "command.validation_failed",
        "COMMAND_CANCELLED": "command.cancelled",
    }


def test_modes_resolve_from_the_output_option():
    """No option means human output. An unknown format is an error."""
    modes = [machine.resolve_mode(value) for value in (None, "json", "yaml")]

    assert modes == ["human", "json", "yaml"]
    with pytest.raises(ValueError, match="not a valid OutputMode"):
        machine.resolve_mode("toml")


@pytest.mark.parametrize(
    ("mode", "load"),
    [(OutputMode.JSON, json.loads), (OutputMode.YAML, yaml.safe_load)],
)
def test_data_and_errors_keep_null_fields_on_their_own_stream(mode, load, capsys):
    """Data goes to stdout and errors to stderr, with text left unescaped."""
    error = StructuredError(code=ErrorCode.TRANSPORT_FAILURE, message="Échec")

    output.to_stdout([Server(name="CADC"), {"idp": "cadc"}], mode)
    output.to_stderr(error, mode)

    out, err = capsys.readouterr()
    server, record = load(out)
    assert (server["name"], server["resources"]) == ("CADC", None)
    assert record == {"idp": "cadc"}
    assert load(err) == {"code": "transport.failure", "message": "Échec", "hint": None}
    assert "Échec" in err


def test_human_output_has_no_machine_payload():
    """Human mode writes no data and shows an error as message and hint."""
    error = StructuredError(code=ErrorCode.CONFIG_INVALID, message="Bad.", hint="Fix.")

    assert type(error.code) is str
    assert output.render_stdout({"idp": "cadc"}, OutputMode.HUMAN) == ""
    assert output.render_stderr_error(error, OutputMode.HUMAN) == "Bad.\nFix.\n"


def test_boundary_failures_never_show_transport_details():
    """Transport errors get a fixed message. Login errors keep their reason."""
    failure = output.boundary_failure(httpx2.HTTPError("secret"))

    assert (failure.code, failure.message) == (
        "transport.failure",
        "Request to the Science Platform failed.",
    )
    expired = output.boundary_failure(AuthExpiredError("cadc", "certificate expired"))
    assert expired.message.endswith("expired.\nReason: certificate expired")
    invalid = output.boundary_failure(AuthContextError("cadc", "unreadable"))
    assert invalid.message == "Auth Context 'cadc' invalid.\nReason: unreadable"
