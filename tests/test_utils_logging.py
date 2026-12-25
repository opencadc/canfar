"""Tests for CANFAR logging on stderr and in JSON Lines files."""

from __future__ import annotations

import json
import logging
from io import StringIO
from logging.handlers import RotatingFileHandler
from unittest.mock import Mock

import pytest
from rich.console import Console
from rich.logging import RichHandler

from canfar.utils.logging import (
    LIBRARY_LOGGER_NAMES,
    LOGGER_NAME,
    MAX_LOGFILE_COUNT,
    MAX_LOGFILE_SIZE,
    InvalidLoggingEnvironmentError,
    configure_logging,
    get_logger,
    logs_through,
    safe_url,
)


@pytest.fixture(autouse=True)
def _own_handlers(monkeypatch):
    loggers = [logging.getLogger(name) for name in (LOGGER_NAME, *LIBRARY_LOGGER_NAMES)]
    for logger in loggers:
        monkeypatch.setattr(logger, "handlers", [])
    yield
    for logger in loggers:
        for handler in logger.handlers:
            handler.close()


def _events(path):
    """Return the logged events of one JSON Lines file."""
    return [json.loads(line) for line in path.read_text().splitlines()]


@pytest.mark.parametrize(
    ("options", "level"),
    [
        ({"loglevel": "DEBUG"}, "debug"),
        ({"loglevel": logging.INFO}, "info"),
        ({"verbosity": 1}, "info"),
        ({"verbosity": 2}, "debug"),
        ({}, "critical"),
    ],
)
def test_level_and_handlers_are_replaced_by_each_configuration(
    tmp_path, options, level
):
    configure_logging(loglevel="error", log_file=tmp_path / "first.jsonl")
    first = list(get_logger().handlers)

    assert configure_logging(**options, log_file=tmp_path / "second.jsonl") == level

    logger = get_logger()
    assert logger.level == getattr(logging, level.upper())
    assert not logger.propagate
    assert not {*first} & {*logger.handlers}
    stderr, file = logger.handlers
    assert isinstance(stderr, RichHandler)
    assert isinstance(file, RotatingFileHandler)
    assert (file.baseFilename, file.maxBytes, file.backupCount) == (
        str(tmp_path / "second.jsonl"),
        MAX_LOGFILE_SIZE,
        MAX_LOGFILE_COUNT,
    )


def test_invalid_levels_are_named(monkeypatch):
    with pytest.raises(ValueError, match="Invalid log level: chatty"):
        configure_logging("chatty")
    monkeypatch.setenv("CANFAR_LOGLEVEL", "chatty")
    with pytest.raises(InvalidLoggingEnvironmentError) as caught:
        configure_logging()

    error = caught.value.error
    assert (error.env_var, error.provided_value) == ("CANFAR_LOGLEVEL", "chatty")


def test_public_names_and_limits():
    assert get_logger().name == LOGGER_NAME == "canfar"
    assert get_logger("sessions").name == "canfar.sessions"
    assert get_logger("canfar.sessions").name == "canfar.sessions"
    assert MAX_LOGFILE_SIZE == 10 * 1024 * 1024
    assert MAX_LOGFILE_COUNT == 10


def test_safe_url_strips_userinfo_query_and_fragment():
    url = "https://user:pass@example.com/path?token=secret#frag"

    assert safe_url(url) == "https://example.com/path"


def test_file_holds_flat_events_of_canfar_and_its_storage_libraries(tmp_path):
    names = ["canfar.jsonl", *(f"{name}.transfer" for name in LIBRARY_LOGGER_NAMES)]
    configure_logging(verbosity=1, log_file=tmp_path / "events.jsonl")

    for name in names:
        logging.getLogger(name).info("copied")
        logging.getLogger(name).debug("hidden at -v")
    try:
        json.loads("not-json")
    except json.JSONDecodeError:
        get_logger("jsonl").exception("operation failed")

    *copied, failed = _events(tmp_path / "events.jsonl")
    assert [event["logger"] for event in copied] == names
    for event in copied:
        assert set(event) == {"timestamp", "level", "logger", "message"}
        assert (event["level"], event["message"]) == ("INFO", "copied")
        assert event["timestamp"].endswith("Z")
    assert "JSONDecodeError" in failed["exception"]


def test_file_rotates_at_its_size_limit(tmp_path, monkeypatch):
    monkeypatch.setattr("canfar.utils.logging.MAX_LOGFILE_SIZE", 256)
    configure_logging(loglevel="info", log_file=tmp_path / "log.jsonl")

    for index in range(4):
        get_logger().info("event-%d %s", index, "x" * 80)

    assert {"log.jsonl", "log.jsonl.1"} <= {path.name for path in tmp_path.iterdir()}


@pytest.mark.parametrize("failing", ["logging.FileHandler.emit", "doRollover"])
def test_failing_file_keeps_stderr_and_warns_once(
    tmp_path, monkeypatch, capsys, failing
):
    warn, broken = Mock(), Mock(side_effect=OSError("synthetic failure"))
    configure_logging(log_file=tmp_path / "log.jsonl", warning_writer=warn)
    _, file = get_logger().handlers
    if failing == "doRollover":
        monkeypatch.setattr(file, "shouldRollover", lambda _: True)
        monkeypatch.setattr(file, "doRollover", broken)
    else:
        monkeypatch.setattr(failing, broken)

    get_logger().critical("event-one")
    get_logger().critical("event-two")

    stderr = capsys.readouterr().err
    assert (stderr.count("event-one"), stderr.count("event-two")) == (1, 1)
    broken.assert_called_once()
    [[warning], _] = warn.call_args
    warn.assert_called_once()
    assert warning.code == "logging.file_sink_unavailable"


def test_file_in_an_unreadable_folder_is_only_a_warning(tmp_path):
    """An error of the file system never stops a command."""
    folder, warn = tmp_path / "locked", Mock()
    folder.mkdir(mode=0)

    configure_logging(log_file=folder / "canfar.jsonl", warning_writer=warn)

    warn.assert_called_once()


def test_logs_through_borrows_a_console_for_a_while():
    borrowed = StringIO()
    console = Console(file=borrowed, width=120)

    with logs_through(console):
        get_logger("live").critical("before logging is configured")
    configure_logging()
    with logs_through(console):
        get_logger("live").critical("inside")
    get_logger("live").critical("outside")

    assert "inside" in borrowed.getvalue()
    assert "before" not in borrowed.getvalue()
    assert "outside" not in borrowed.getvalue()
