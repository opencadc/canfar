"""Zensical builds the API reference from docstrings, so they have to be complete."""

from __future__ import annotations

import ast
import doctest
import inspect
import pkgutil
import re
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from pydantic import BaseModel

from canfar.sessions import AsyncSession, Session

if TYPE_CHECKING:
    from collections.abc import Iterator

DIRECTIVES = [
    (target, yaml.safe_load(settings) or {})
    for page in sorted((Path(__file__).parents[1] / "docs").rglob("*.md"))
    for target, settings in re.findall(
        r"^::: (\S+)\n((?:    .*\n)*)", page.read_text(encoding="utf-8"), re.MULTILINE
    )
]


def _members(item: Any) -> Iterator[str]:
    """Yield the names that belong to a module or class of ours."""
    if inspect.ismodule(item):
        own = (
            name
            for name, value in vars(item).items()
            if getattr(value, "__module__", None) == item.__name__
        )
        yield from getattr(item, "__all__", own)
    elif inspect.isclass(item) and item.__module__.startswith("canfar"):
        yield from (name for name in vars(item) if name != "__init__")
        if not issubclass(item, Exception):  # The pages hide how one is made.
            yield "__init__"


def _reference() -> Iterator[tuple[str, Any]]:
    """Yield the name and object of everything that the directives show."""
    for target, settings in DIRECTIVES:
        filters = settings.get("options", {}).get("filters", [])
        hidden = "|".join(
            ["^_(?!_init__$)", *(rule[1:] for rule in filters if rule != "!^_")]
        )
        pending = [(target, pkgutil.resolve_name(target))]
        while pending:
            name, item = pending.pop()
            yield name, item
            pending += [
                (f"{name}.{member}", getattr(item, member))
                for member in _members(item)
                if not re.search(hidden, member)
            ]


REFERENCE = dict(_reference())


def test_directives_have_no_ignored_keys():
    """Options below any other key, such as ``rendering``, have no effect."""
    assert {key for _, settings in DIRECTIVES for key in settings} == {"options"}


def test_parameters_and_fields_are_documented():
    """A parameter needs a line in ``Args``, and a model field a description."""
    missing = []
    for name, item in REFERENCE.items():
        if inspect.isclass(item) and issubclass(item, BaseModel):
            fields = item.model_fields.items()
            missing += [
                f"{name}.{field}" for field, info in fields if not info.description
            ]
        elif inspect.isroutine(item) and item.__module__.startswith("canfar"):
            text = f"{inspect.getdoc(item)}\n"
            args = re.search(r"^Args:\n((?:    .*\n|\n)*)", text, re.MULTILINE)
            lines = args[1] if args else ""
            described = re.findall(r"^    \**(\w+):", lines, re.MULTILINE)
            missing += [
                f"{name}({parameter})"
                for parameter in inspect.signature(item).parameters
                if parameter not in {"self", *described} and parameter[0] != "_"
            ]

    assert not missing
    assert {"canfar.sessions.Session.create", "canfar.server.use"} <= set(REFERENCE)


def test_examples_are_valid_python():
    """Examples of the async client use ``await`` as in a notebook."""
    examples = [
        (name, example.source)
        for name, item in REFERENCE.items()
        for example in doctest.DocTestParser().get_examples(inspect.getdoc(item) or "")
    ]

    for name, source in examples:
        compile(source, name, "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
    assert examples


@pytest.mark.parametrize("method", [name for name in vars(Session) if name[0] != "_"])
def test_session_clients_have_the_same_text(method):
    """Only the keywords of ``asyncio`` differ."""
    text = inspect.getdoc(getattr(AsyncSession, method, None)) or ""
    for old, new in (
        ("AsyncSession", "Session"),
        ("async with", "with"),
        ("await ", ""),
    ):
        text = text.replace(old, new)

    assert text == (inspect.getdoc(getattr(Session, method, None)) or "")
