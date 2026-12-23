"""Read structural commands in kactl.tex and chapter.tex, one per line."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from . import CONTENT, source_exists
from .model import Heading, Prose
from .richtext import RichText, parse
from .snippet import UNLISTED_SUFFIXES

HEADINGS = ("chapter", "section", "subsection", "subsubsection")
HEADING = re.compile(r"\\(" + "|".join(HEADINGS) + r")(\*?)\s*\{(.+)\}")
CHAPTER = re.compile(r"\\kactlchapter\{([\w-]+)\}")
IMPORT = re.compile(
    r"(%\s*)?\\kactlimport(?:\[-l\s*(\w+)\])?\{([\w.+-]+)\}\s*(?:%.*)?"
)


@dataclass(frozen=True)
class Import:
    name: str
    line: int
    included_in_pdf: bool
    lang_flag: str | None = None


def _uncomment(line: str) -> str:
    # Escaped % is text. A comment on its own line does not start a paragraph.
    for match in re.finditer(r"\\verb(.).*?\1|\\.|`[^`]*`|%", line):
        if match[0] == "%":
            return line[:match.start()].strip()
    return line.strip()


def chapter_order(kactl_tex: Path = CONTENT / "kactl.tex") -> list[str]:
    order = []
    for n, raw in enumerate(kactl_tex.read_text(encoding="utf-8").splitlines(), 1):
        line = _uncomment(raw)
        if not line.startswith(r"\kactlchapter"):
            continue
        match = CHAPTER.fullmatch(line)
        if not match:
            raise ValueError(f"{kactl_tex}:{n}: malformed chapter reference")
        if match[1] in order:
            raise ValueError(f"{kactl_tex}:{n}: duplicate chapter {match[1]}")
        order.append(match[1])
    if not order:
        raise ValueError(f"{kactl_tex}: no chapters")
    return order


def parse_import_lines(lines: list[str]) -> dict[str, Import]:
    """An active import takes precedence over commented copies."""
    imports: dict[str, Import] = {}
    for n, raw in enumerate(lines, 1):
        match = IMPORT.fullmatch(raw.strip())
        if not match:
            if raw.lstrip().startswith(r"\kactlimport"):
                raise ValueError(f"{n}: malformed snippet import")
            continue
        comment, lang, name = match.groups()
        if name in imports:
            if comment:
                continue
            if imports[name].included_in_pdf:
                raise ValueError(f"{n}: duplicate active import of {name} (first on line {imports[name].line})")
        imports[name] = Import(name, n, not comment, lang)
    return imports


def unaccented(title: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", title) if not unicodedata.combining(c))


def _prose(lines: list[tuple[int, str]], path: Path) -> RichText:
    # Preserve physical line numbers across skipped comments.
    return parse("\n".join(text for _, text in lines), chapter=True, path=path,
                 source_lines=[number for number, _ in lines])


def parse_chapter(path: Path) -> list[Heading | Prose | Import]:
    chapter = path.parent.name
    lines = path.read_text(encoding="utf-8").splitlines()
    try:
        imports = parse_import_lines(lines)
    except ValueError as err:
        raise ValueError(f"{path}:{err}") from err
    by_line = {spec.line: spec for spec in imports.values()}
    blocks: list[Heading | Prose | Import] = []
    slugs: set[str] = set()
    prose: list[tuple[int, str]] = []
    figure = ""
    paragraph = 0

    def flush():
        nonlocal paragraph, figure
        if not prose and not figure:
            return
        paragraph += 1
        blocks.append(Prose(f"{chapter}/p/{paragraph}", _prose(prose, path), figure))
        prose.clear()
        figure = ""

    for n, raw in enumerate(lines, 1):
        if n in by_line:
            flush()
            blocks.append(by_line[n])
            continue
        if raw.lstrip().startswith("%"):
            continue
        line = _uncomment(raw)
        if match := HEADING.fullmatch(line):
            flush()
            command, star, raw_title = match.groups()
            parts = parse(raw_title, path=path, start_line=n)
            if len(parts) != 1 or not isinstance(parts[0], str):
                raise ValueError(f"{path}:{n}: headings require plain text")
            title = parts[0]
            base = re.sub("[^a-z0-9]+", "-", unaccented(title).lower()).strip("-") or "section"
            slug = base
            suffix = 2
            while slug in slugs:
                slug = f"{base}-{suffix}"
                suffix += 1
            slugs.add(slug)
            blocks.append(Heading(f"{chapter}/h/{slug}", title, HEADINGS.index(command) + 1, bool(star)))
        elif match := re.fullmatch(r"\\kactlfigure\{([\w-]+)\}", line):
            if figure or prose:
                raise ValueError(f"{path}:{n}: put the figure before its paragraph")
            figure = match[1]
        elif match := re.fullmatch(r"\\import\{([\w.-]+\.tex)\}", line):
            flush()
            file = path.with_name(match[1])
            if not source_exists(file):
                raise ValueError(f"{path}:{n}: missing prose {match[1]}")
            rows = enumerate(file.read_text(encoding="utf-8").splitlines(), 1)
            text = [(i, _uncomment(row)) for i, row in rows if not row.lstrip().startswith("%")]
            paragraph += 1
            blocks.append(Prose(f"{chapter}/p/{paragraph}", _prose(text, file)))
        elif line or prose:
            prose.append((n, line))
    flush()

    if sum(isinstance(b, Heading) and b.level == 1 for b in blocks) != 1:
        raise ValueError(f"{path}: expected one chapter heading")
    # Keep unlisted source files accessible after the chapter's last block.
    for file in sorted(path.parent.iterdir()):
        if (file.name not in imports and not file.name.startswith(".")
                and file.suffix.lower() in UNLISTED_SUFFIXES and file.is_file()):
            blocks.append(Import(file.name, 0, False))
    return blocks
