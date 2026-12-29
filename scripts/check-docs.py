#!/usr/bin/env python3
"""Validate the Corvnox bilingual documentation repository.

Rules enforced (from README.md and docs/en|es/40-standards/03-testing.md):
- every Markdown document is at most 100 lines;
- English and Spanish trees have identical relative paths;
- every relative link points to an existing path inside this repository;
- the main README links only to section subindexes, and every section
  subindex is linked from the main README;
- every document is reachable from its own section subindex (no orphans).

Run from anywhere:
    python3 scripts/check-docs.py
    python3 docs/scripts/check-docs.py
"""

from __future__ import annotations

import re
import sys
import urllib.parse
from collections import deque
from pathlib import Path

MAX_LINES = 100
ROOT = Path(__file__).resolve().parent.parent
IGNORED_DIRS = {".git", "target", "node_modules", ".venv"}
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
SECTION_INDEX_RE = re.compile(r"^(en|es)/[^/]+/00-index\.md$")
LANGUAGES = ("en", "es")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []

    def add(self, message: str) -> None:
        self.errors.append(message)


def is_ignored(path: Path) -> bool:
    return any(part in IGNORED_DIRS for part in path.relative_to(ROOT).parts)


def collect_docs() -> list[Path]:
    docs = []
    for path in sorted(ROOT.rglob("*.md")):
        if path.is_file() and not is_ignored(path):
            docs.append(path)
    return docs


def extract_links(path: Path) -> list[tuple[int, str]]:
    """Return (line_number, raw_target) for inline Markdown links."""
    text = path.read_text(encoding="utf-8")
    links: list[tuple[int, str]] = []
    fence: str | None = None
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        marker = stripped[:3]
        if marker in ("```", "~~~"):
            if fence is None:
                fence = marker
            elif marker == fence:
                fence = None
            continue
        if fence is not None:
            continue
        cleaned = INLINE_CODE_RE.sub("", line)
        for match in LINK_RE.finditer(cleaned):
            raw = match.group(1).strip()
            if raw.startswith("<") and ">" in raw:
                raw = raw[1 : raw.index(">")]
            else:
                raw = raw.split(None, 1)[0] if raw else raw
            links.append((number, raw))
    return links


def relative_target(doc: Path, raw: str) -> Path | None:
    """Resolve a relative link target to an absolute path, or None to skip."""
    if not raw or raw.startswith("#") or raw.startswith("//"):
        return None
    if SCHEME_RE.match(raw):
        return None
    target = raw.split("#", 1)[0].split("?", 1)[0]
    if not target:
        return None
    target = urllib.parse.unquote(target)
    return (doc.parent / target).resolve()


def display(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def check_lines(docs: list[Path], report: Report) -> None:
    for doc in docs:
        lines = len(doc.read_text(encoding="utf-8").splitlines())
        if lines > MAX_LINES:
            report.add(
                f"{display(doc)}: {lines} lines exceeds the {MAX_LINES}-line limit"
            )


def check_links(docs: list[Path], report: Report) -> None:
    root = ROOT.resolve()
    for doc in docs:
        for number, raw in extract_links(doc):
            dest = relative_target(doc, raw)
            if dest is None:
                continue
            if not dest.is_relative_to(root):
                report.add(f"{display(doc)}:{number}: link escapes docs repo: {raw}")
            elif not dest.exists():
                report.add(f"{display(doc)}:{number}: broken relative link: {raw}")


def md_paths_by_language(docs: list[Path]) -> dict[str, set[str]]:
    result: dict[str, set[str]] = {lang: set() for lang in LANGUAGES}
    for doc in docs:
        rel = doc.relative_to(ROOT).as_posix()
        for lang in LANGUAGES:
            prefix = lang + "/"
            if rel.startswith(prefix):
                result[lang].add(rel[len(prefix) :])
    return result


def check_parity(docs: list[Path], report: Report) -> None:
    by_lang = md_paths_by_language(docs)
    en, es = by_lang["en"], by_lang["es"]
    for rel in sorted(en - es):
        report.add(f"en/{rel}: missing Spanish mirror es/{rel}")
    for rel in sorted(es - en):
        report.add(f"es/{rel}: missing English mirror en/{rel}")


def readme_relative_links(readme: Path) -> list[tuple[int, str, Path | None]]:
    result = []
    for number, raw in extract_links(readme):
        dest = relative_target(readme, raw)
        if SCHEME_RE.match(raw) or raw.startswith("//"):
            result.append((number, raw, None))
        else:
            result.append((number, raw, dest))
    return result


def check_main_index(docs: list[Path], report: Report) -> None:
    readme = ROOT / "README.md"
    if not readme.is_file():
        report.add("README.md: main index is missing")
        return
    linked: set[Path] = set()
    for number, raw, dest in readme_relative_links(readme):
        if SCHEME_RE.match(raw) or raw.startswith("//"):
            continue
        if dest is not None:
            linked.add(dest)
        rel = dest.relative_to(ROOT).as_posix() if dest and dest.is_relative_to(ROOT) else raw
        if not SECTION_INDEX_RE.match(rel):
            report.add(
                f"README.md:{number}: main index must link only to section "
                f"00-index.md files (found {raw})"
            )
    section_indexes = sorted(
        (ROOT / lang / area / "00-index.md")
        for lang in LANGUAGES
        for area in sorted(
            {d.name for d in (ROOT / lang).iterdir() if d.is_dir()}
            if (ROOT / lang).is_dir()
            else set()
        )
    )
    for index in section_indexes:
        if index.resolve() not in linked:
            report.add(
                f"README.md: section index {display(index)} is not linked from the main index"
            )


def build_language_graph(lang_docs: list[Path]) -> dict[Path, set[Path]]:
    lang_root = (ROOT / lang_docs[0].relative_to(ROOT).parts[0]).resolve()
    docs_set = {doc.resolve() for doc in lang_docs}
    graph: dict[Path, set[Path]] = {doc.resolve(): set() for doc in lang_docs}
    for doc in lang_docs:
        src = doc.resolve()
        for _, raw in extract_links(doc):
            dest = relative_target(doc, raw)
            if dest is None or not dest.is_relative_to(lang_root):
                continue
            if dest in docs_set:
                graph[src].add(dest)
    return graph


def check_orphans(docs: list[Path], report: Report) -> None:
    for lang in LANGUAGES:
        lang_root = ROOT / lang
        if not lang_root.is_dir():
            report.add(f"{lang}/: language directory is missing")
            continue
        lang_docs = [doc for doc in docs if doc.is_relative_to(lang_root)]
        graph = build_language_graph(lang_docs)
        areas = sorted({d.name for d in lang_root.iterdir() if d.is_dir()})
        for area in areas:
            area_root = (lang_root / area).resolve()
            index = (lang_root / area / "00-index.md").resolve()
            area_docs = [doc for doc in lang_docs if doc.resolve().is_relative_to(area_root)]
            if not index.is_file():
                report.add(f"{lang}/{area}/00-index.md: section subindex is missing")
                continue
            reachable: set[Path] = set()
            queue = deque([index])
            while queue:
                current = queue.popleft()
                if current in reachable:
                    continue
                reachable.add(current)
                for nxt in graph.get(current, ()):
                    if nxt not in reachable and nxt.is_relative_to(area_root):
                        queue.append(nxt)
            for doc in area_docs:
                if doc.resolve() not in reachable:
                    report.add(
                        f"{display(doc)}: orphan document (not reachable from "
                        f"{lang}/{area}/00-index.md)"
                    )
        for doc in lang_docs:
            rel = doc.relative_to(lang_root)
            if len(rel.parts) < 2:
                report.add(
                    f"{display(doc)}: document must live in a section directory "
                    f"({lang}/<section>/...)"
                )


def main() -> int:
    report = Report()
    docs = collect_docs()
    if not docs:
        print("check-docs: no Markdown documents found", file=sys.stderr)
        return 1
    check_lines(docs, report)
    check_links(docs, report)
    check_parity(docs, report)
    check_main_index(docs, report)
    check_orphans(docs, report)
    if report.errors:
        print(f"check-docs: {len(report.errors)} violation(s):", file=sys.stderr)
        for error in report.errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print(
        f"check-docs: OK ({len(docs)} Markdown files; line limits, EN/ES parity, "
        "relative links, main index and orphan checks passed)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
