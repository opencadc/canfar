"""Rules for the documentation that Zensical does not check."""

from __future__ import annotations

import re
import tomllib
from collections import Counter
from fnmatch import fnmatch
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

ROOT = Path(__file__).parents[1]
PROJECT = tomllib.loads((ROOT / "zensical.toml").read_text(encoding="utf-8"))["project"]


def _matches(page: str, patterns: Iterable[str]) -> bool:
    return any(fnmatch(page, pattern) for pattern in patterns)


def _targets(entries: list[dict[str, Any]]) -> Iterator[str]:
    """Yield the pages of the navigation, without the links to other sites."""
    for entry in entries:
        for target in entry.values():
            if isinstance(target, list):
                yield from _targets(target)
            elif "://" not in target:
                yield target


FILES = [path.relative_to(ROOT / "docs") for path in (ROOT / "docs").rglob("*.md")]
# Published release notes link to this page, which shows client/get-started.md.
SECOND_ADDRESS = "client/home.md"
PAGES = [
    page
    for page in sorted(path.as_posix() for path in FILES)
    if not _matches(page, [*PROJECT["exclude_docs"].split(), SECOND_ADDRESS])
]
TEXT = {page: (ROOT / "docs" / page).read_text(encoding="utf-8") for page in PAGES}
WRITTEN = [page for page in PAGES if not _matches(page, ["releases/*", "changelog.md"])]

# Each box has one meaning, and tabs with the same label switch together.
BOXES = {"danger", "warning", "note", "tip", "success", "info", "quote"}
TABS = {"Portal", "CLI", "Python", "Async Python", "macOS", "Linux", "Windows"}
AGENTS = {"Claude Code", "Codex", "Cursor", "GitHub Copilot"}


def test_navigation_names_every_page_once() -> None:
    # The ALMA page links to its guides, which the sidebar leaves out.
    guides = "platform/community/alma/*/*"
    expected = [page for page in PAGES if not fnmatch(page, guides)]
    assert Counter(_targets(PROJECT["nav"])) == Counter(expected)


def test_llms_txt_names_every_page_once() -> None:
    sections = PROJECT["plugins"]["llmstxt"]["sections"].values()
    listed = {page: sum(_matches(page, each) for each in sections) for page in PAGES}
    assert {page: times for page, times in listed.items() if times != 1} == {}


def test_icons_stand_before_links() -> None:
    """The Markdown copy of a page loses a link that has an icon inside it."""
    assert [page for page in PAGES if re.search(r"\[:[\w-]+:", TEXT[page])] == []


def test_no_empty_paragraph_above_a_title() -> None:
    """The first paragraph of a page is its description in search results."""
    above = {page: f"\n{text}".partition("\n# ")[0] for page, text in TEXT.items()}
    assert [page for page in PAGES if "\n<span id=" in above[page]] == []


def test_boxes_and_tabs_have_the_agreed_names() -> None:
    """See the documentation section of the contributing page."""
    text = "\n".join(TEXT[page] for page in WRITTEN)
    assert set(re.findall(r"^ *(?:!!!|\?\?\?\+?) *(\w+)", text, re.MULTILINE)) <= BOXES
    assert set(re.findall(r'^ *===[!+]? "(.*)"', text, re.MULTILINE)) <= TABS | AGENTS
