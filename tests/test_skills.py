"""Check the published skill and the user docs against the code.

The CLI, the library and the docs must accept every ``canfar`` command, Python
example, API name and link in the skill. The commands and Python examples of the user
docs get the same checks.
"""

from __future__ import annotations

import ast
import importlib
import inspect
import re
import shlex
import textwrap
import unicodedata
from itertools import takewhile
from pathlib import Path
from typing import TYPE_CHECKING, Any, NamedTuple

import pytest
import typer
import yaml

from canfar.cli.main import cli
from tests.helpers.cli import run

if TYPE_CHECKING:
    from collections.abc import Callable

ROOT = Path(__file__).parents[1]
SKILLS = ROOT / "skills"
DOCS = ROOT / "docs"

SKILL_FILES = sorted(SKILLS.rglob("*.md"))
# Contributor records, historical release notes, and the migration guide name
# removed interfaces on purpose; other pages describe the current interface.
DOC_FILES = sorted(
    path
    for path in DOCS.rglob("*.md")
    if path.relative_to(DOCS).parts[0] not in {"agents", "releases"}
    and path.relative_to(DOCS).as_posix() not in {"client/migration.md", "changelog.md"}
)
# The current launch notes must describe commands and APIs this client has.
DOC_FILES += [DOCS / "releases/2026-3.md", ROOT / "README.md"]
# Removed commands the user docs name while telling readers what replaced them.
# The skill gets no such allowance: it names only commands that exist.
REMOVED_COMMANDS = {"context", "storage"}

DOCS_SITES = (
    "https://www.opencadc.org/canfar/",
    "https://opencadc.github.io/canfar/",
)
END_OF_COMMAND = {"--", "|", "||", "&&", ";", ">", ">>", "<", "2>", "2>&1", "&"}

_FENCED = re.compile(
    r"^[ \t]*(?P<fence>`{3,}|~{3,})[ \t]*(?P<language>[\w+-]*).*\n"
    r"(?P<source>(?:.*\n)*?)[ \t]*(?P=fence)[`~]*[ \t]*$",
    re.MULTILINE,
)
"""Fenced code blocks, including fences indented inside tabs."""


class Example(NamedTuple):
    """One checkable example and where it came from."""

    path: Path
    text: str


def _each(files: list[Path], extract: Callable[[str], list[str]]) -> Any:
    """Run a test for every distinct example that ``extract`` finds in the files."""
    examples = [
        Example(path, item)
        for path in files
        for item in dict.fromkeys(extract(path.read_text(encoding="utf-8")))
    ]
    ids = [
        f"{path.relative_to(ROOT).as_posix()}::{' '.join(text.split())[:60]}"
        for path, text in examples
    ]
    return pytest.mark.parametrize("example", examples, ids=ids)


def _blocks(text: str, *languages: str) -> list[str]:
    """Return the source of every fenced code block in one of the languages.

    ``%%writefile`` saves a notebook cell as a file and is no Python, so it is left out.
    """
    return [
        re.sub(r"\A%%writefile .*\n", "", textwrap.dedent(block["source"]))
        for block in _FENCED.finditer(text)
        if block["language"].lower() in languages
    ]


def _prose(text: str) -> str:
    """Return the text outside fenced code blocks."""
    return _FENCED.sub("", text)


# Commands


def _commands(text: str) -> list[str]:
    """Return every ``canfar`` command shown in shell blocks or inline code."""
    shell = "\n".join(_blocks(text, "bash", "sh", "shell", "zsh", "console"))
    shell = re.sub(r"\\\n\s*", " ", shell)
    return [
        *re.findall(r"^[ \t]*(?:\$ )?(canfar .*?)[ \t]*$", shell, re.MULTILINE),
        *re.findall(r"`(canfar [^`\n]+)`", _prose(text)),
    ]


def _argv(command: str) -> list[str]:
    """Return the CLI arguments of one shown command, or none for shorthand."""
    try:
        tokens = shlex.split(command, comments=True)[1:]
    except ValueError:
        return []
    shown = list(takewhile(lambda token: token not in END_OF_COMMAND, tokens))
    # `canfar auth …` abbreviates a command family rather than showing a command.
    return [] if {"…", "..."} & set(shown) else shown


def _split_root(argv: list[str]) -> tuple[list[str], list[str]]:
    """Split leading root options, such as ``--log-file PATH``, from the command."""
    takes_value = {
        name: not (getattr(param, "is_flag", False) or getattr(param, "count", False))
        for param in typer.main.get_command(cli).params
        for name in getattr(param, "opts", [])
    }
    index = 0
    while index < len(argv) and argv[index].startswith("-"):
        index += 2 if takes_value.get(argv[index]) else 1
    return argv[:index], argv[index:]


def _usage_error(argv: list[str]) -> str | None:
    """Return the usage error for arguments followed by an eager ``--help``."""
    result = run(*argv, "--help")
    if result.exit_code == 0:
        return None
    lines = [line.strip(" │╭╰─╮╯") for line in result.output.splitlines()]
    return next(
        (line for line in lines if line.startswith(("No such", "Invalid", "Missing"))),
        f"exit code {result.exit_code}",
    )


def _rejection(command: str) -> str | None:
    """Return why the CLI rejects a shown command, or None when it parses.

    With ``--help``, nothing runs, but an unknown command or option still fails. This
    checks the root options on their own. Otherwise the root callback would run before
    the ``--help`` of the command, and set up logging or create a log file.
    """
    root, rest = _split_root(_argv(command))
    return (_usage_error(root) if root else None) or _usage_error(rest)


@_each(SKILL_FILES, _commands)
def test_skill_commands_exist(example: Example) -> None:
    """The skill names only commands and options the CLI accepts."""
    rejection = _rejection(example.text)
    assert rejection is None, "State the command that exists instead."


@_each(DOC_FILES, _commands)
def test_doc_commands_exist(example: Example) -> None:
    """The user docs show only commands and options the CLI accepts."""
    if REMOVED_COMMANDS & set(_argv(example.text)[:1]):
        pytest.skip("named by the docs as a removed command")
    assert _rejection(example.text) is None


def _output_owners(command: Any, *path: str) -> set[str]:
    """Return the command paths that own the ``-o/--output`` option."""
    owned = any("--output" in getattr(p, "opts", []) for p in command.params)
    owners = {" ".join(path)} if owned else set()
    # `data` mounts an upstream application that owns its own stdout.
    if hasattr(command, "list_commands") and path != ("data",):
        context = typer.Context(command)
        for name in command.list_commands(context):
            leaf = command.get_command(context, name)
            owners |= _output_owners(leaf, *path, name)
    return owners


def test_skill_machine_output_list_matches_cli() -> None:
    """The skill's machine-output list is exactly the commands that own ``-o``."""
    text = (SKILLS / "canfar/SKILL.md").read_text(encoding="utf-8")
    listed = dict(re.findall(r"^- \*\*(.+?)\*\*[^:\n]*:(.*)$", text, re.MULTILINE))
    machine, human = (
        set(re.findall(r"`([a-z][a-z ]*)`", listed[label]))
        for label in ("Machine output", "Human text only")
    )
    owners = _output_owners(typer.main.get_command(cli))
    assert machine == owners
    assert not human & owners


# Python examples


def _resolve(dotted: str) -> Any:
    """Import the longest module prefix of a dotted name, then walk attributes."""
    parts = dotted.split(".")
    for cut in range(len(parts), 0, -1):
        try:
            target: Any = importlib.import_module(".".join(parts[:cut]))
        except ImportError:
            continue
        for attribute in parts[cut:]:
            target = getattr(target, attribute)
        return target
    raise ImportError(dotted)


def _imports(tree: ast.AST, problems: list[str]) -> dict[str, Any]:
    """Resolve the names an example imports from canfar."""
    wanted: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            if (module := node.module or "").startswith("canfar"):
                wanted |= {a.asname or a.name: f"{module}.{a.name}" for a in node.names}
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] == "canfar":
                    wanted[alias.asname or "canfar"] = (
                        alias.name if alias.asname else "canfar"
                    )
    names: dict[str, Any] = {}
    for name, dotted in wanted.items():
        try:
            names[name] = _resolve(dotted)
        except (ImportError, AttributeError):
            problems.append(f"cannot import {dotted}")
    return names


def _clients(tree: ast.AST, names: dict[str, Any]) -> dict[str, Any]:
    """Map variables to the imported classes they are instances of."""
    clients: dict[str, Any] = {}
    for node in ast.walk(tree):
        variable = value = None
        if isinstance(node, ast.withitem):
            variable, value = node.optional_vars, node.context_expr
        elif isinstance(node, ast.Assign):
            variable, value = node.targets[0], node.value
        made = names.get(getattr(getattr(value, "func", None), "id", ""))
        if isinstance(variable, ast.Name) and inspect.isclass(made):
            clients[variable.id] = made
    return clients


def _call_error(target: Any, call: ast.Call) -> str | None:
    """Return why a call does not fit the signature of its target, if so."""
    elided = any(
        isinstance(arg, ast.Starred) or getattr(arg, "value", None) is Ellipsis
        for arg in call.args
    )
    if elided or any(keyword.arg is None for keyword in call.keywords):
        return None
    try:
        signature = inspect.signature(target)
    except (TypeError, ValueError):
        return None
    # Example instance names resolve to classes, whose methods still have self.
    method = next(iter(signature.parameters), None) == "self"
    try:
        signature.bind(
            *[None] * (len(call.args) + method),
            **{keyword.arg: None for keyword in call.keywords},
        )
    except TypeError as error:
        return str(error)
    return None


def _python_problems(source: str) -> list[str]:
    """Return the imports and calls of an example that canfar does not support."""
    flags = ast.PyCF_ONLY_AST | ast.PyCF_ALLOW_TOP_LEVEL_AWAIT
    try:
        tree = compile(source, "<example>", "exec", flags=flags)
    except SyntaxError:
        # Pages also show signatures, REPL transcripts, and elided fragments.
        return []
    problems: list[str] = []
    names = _imports(tree, problems)
    owners = names | _clients(tree, names)
    for call in ast.walk(tree):
        func = getattr(call, "func", None)
        if isinstance(func, ast.Name) and func.id in names:
            shown, target = func.id, names[func.id]
        elif getattr(getattr(func, "value", None), "id", None) in owners:
            shown = f"{func.value.id}.{func.attr}"
            target = getattr(owners[func.value.id], func.attr, None)
        else:
            continue
        error = "does not exist" if target is None else _call_error(target, call)
        if error is not None:
            problems.append(f"{shown}: {error}")
    return problems


@_each([*SKILL_FILES, *DOC_FILES], lambda text: _blocks(text, "python", "py"))
def test_python_examples_match_library(example: Example) -> None:
    """Python examples import and call only what the library provides."""
    assert _python_problems(example.text) == []


def _dotted_names(text: str) -> list[str]:
    """Return every ``canfar.*`` name in inline code."""
    return [
        f"canfar{match}"
        for span in re.findall(r"`([^`\n]+)`", _prose(text))
        for match in re.findall(r"(?<![\w.@/-])canfar((?:\.[A-Za-z_]\w*)+)", span)
    ]


@_each(SKILL_FILES, _dotted_names)
def test_skill_api_names_resolve(example: Example) -> None:
    """Dotted API names in the skill exist."""
    _resolve(example.text)


# Links and metadata


def _slug(heading: str) -> str:
    """Return the anchor that the docs build gives a heading."""
    text = re.sub(r"`|\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", text)


def _anchors(page: Path) -> set[str]:
    """Return every anchor of one Markdown page."""
    text = page.read_text(encoding="utf-8")
    explicit = re.findall(r'id="([^"]+)"|\{\s*#([^}\s]+)', text)
    headings = re.findall(r"^#{1,6}\s+(.+?)\s*#*$", _prose(text), flags=re.MULTILINE)
    own = {_slug(heading) for heading in headings if "{" not in heading}
    return own | {name for pair in explicit for name in pair if name}


def _doc_page(url: str) -> tuple[Path | None, str]:
    """Return the source page and the anchor of a published docs link."""
    site = next(base for base in DOCS_SITES if url.startswith(base))
    location, _, anchor = url.removeprefix(site).partition("#")
    parts = [part for part in location.split("/") if part]
    # `mike` publishes each version under an alias such as `latest`.
    if parts and not (DOCS / parts[0]).exists() and parts[0] != "index.md":
        parts = parts[1:]
    stem = DOCS.joinpath(*parts)
    candidates = (stem / "index.md", stem.with_suffix(".md"))
    return next((page for page in candidates if page.is_file()), None), anchor


def _links(text: str) -> list[str]:
    """Return every inline and bare link."""
    inline = re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", text)
    bare = re.findall(r"(?<![(\w])(https?://[^\s)>`\]]+)", text)
    return [link.rstrip(".,;") for link in (*inline, *bare)]


@_each(SKILL_FILES, _links)
def test_skill_links_resolve(example: Example) -> None:
    """Links lead to a docs page or a file of the installed skill."""
    link = example.text
    if link.startswith(DOCS_SITES) and link.endswith("/llms.txt"):
        # The docs build writes it into the site. It is not kept under docs/.
        assert "[project.plugins.llmstxt" in (ROOT / "zensical.toml").read_text()
        return
    if link.startswith(DOCS_SITES):
        page, anchor = _doc_page(link)
        assert page is not None, f"{link} has no page under docs/"
    elif not re.match(r"[a-z][a-z0-9+.-]*:", link):
        location, _, anchor = link.partition("#")
        page = (example.path.parent / location).resolve() if location else example.path
        assert page.is_file(), f"{link} does not exist"
        assert SKILLS in page.parents, f"{link} leaves the installed skill"
    else:
        return
    assert not anchor or anchor in _anchors(page), f"{link}: no such anchor"


@pytest.mark.parametrize(
    "skill", sorted(SKILLS.glob("*/SKILL.md")), ids=lambda path: path.parent.name
)
def test_skill_frontmatter(skill: Path) -> None:
    """The skill's metadata follows the format that installers read."""
    text = skill.read_text(encoding="utf-8")
    assert text.startswith("---\n")
    meta = yaml.safe_load(text.split("\n---\n", 1)[0].removeprefix("---\n"))
    assert meta["name"] == skill.parent.name
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", meta["name"])
    assert 0 < len(meta["description"]) <= 1024
