"""Codes and details of errors, for programs that use CANFAR."""

from canfar.errors.codes import ErrorCode
from canfar.errors.model import LoggingEnvironmentError, StructuredError

__all__ = [
    "ErrorCode",
    "LoggingEnvironmentError",
    "StructuredError",
]
