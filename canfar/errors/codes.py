"""Codes that identify the errors of the CANFAR CLI and Python client."""

from __future__ import annotations

from enum import StrEnum


class ErrorCode(StrEnum):
    """Name of an error, for programs.

    A code never changes. The message and the hint can.
    """

    AUTHENTICATION_REQUIRED = "authentication.required"
    AUTHENTICATION_CREDENTIAL_MISSING = "authentication.credential_missing"
    AUTHENTICATION_EXPIRED = "authentication.expired"
    AUTHENTICATION_CREDENTIAL_INVALID = "authentication.credential_invalid"
    SERVER_DISCOVERY_FAILED = "server.discovery_failed"
    SERVER_NONE_AVAILABLE = "server.none_available"
    CONFIG_INVALID = "config.invalid"
    LOGGING_INVALID_ENV_VALUE = "logging.invalid_env_value"
    LOGGING_INVALID_FILE_PATH = "logging.invalid_file_path"
    LOGGING_FILE_SINK_UNAVAILABLE = "logging.file_sink_unavailable"
    TRANSPORT_FAILURE = "transport.failure"
    COMMAND_VALIDATION_FAILED = "command.validation_failed"
    COMMAND_CANCELLED = "command.cancelled"
