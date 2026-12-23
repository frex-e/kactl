"""Resolve imports and check the whole notebook before writing artifacts."""

from __future__ import annotations

import re
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

from . import CONTENT, source_exists
from .chapter import Import, chapter_order, parse_chapter
from .model import Chapter, Document, Prose, Snippet
from .snippet import ProcessedSnippet, process_path


def dependencies(source: ProcessedSnippet, root: Path) -> tuple[str, ...]:
    """Quoted includes are relative to the source. System headers stay in the caption."""
    ids = []
    for include in source.includes:
        if not include.startswith('"'):
            continue
        target = (source.path.parent / include[1:-1]).resolve()
        try:
            name = target.relative_to(root).as_posix()
        except ValueError:
            raise ValueError(f"{source.path}: include outside content tree: {include}") from None
        if name not in ids:
            ids.append(name)
    return tuple(ids)


def check_figure(source: Path, name: str, web_figures: Path) -> None:
    if not name:
        return
    if not re.fullmatch(r"[\w-]+", name):
        raise ValueError(f"{source}: invalid figure name {name!r}")
    for asset in (source.parent / f"{name}.pdf", web_figures / f"{name}.png"):
        if not source_exists(asset):
            raise ValueError(f"{source}: missing figure {asset}")


def build_document(root: Path = CONTENT) -> Document:
    root = root.resolve()
    figures = root.parent / "web/src/figures"
    chapters = []
    errors = []
    graph = {}
    for chapter in chapter_order(root / "kactl.tex"):
        directory = root / chapter
        path = directory / "chapter.tex"
        try:
            if not source_exists(path) or directory not in root.iterdir():
                raise ValueError(f"{path}: missing chapter")
            entries = parse_chapter(path)
        except (ValueError, OSError) as exc:
            errors.append(str(exc))
            continue
        blocks = []
        for entry in entries:
            try:
                if isinstance(entry, Import):
                    file = directory / entry.name
                    if not source_exists(file):
                        raise ValueError(f"{path}:{entry.line}: missing snippet {entry.name}")
                    source = process_path(file, entry.lang_flag)
                    check_figure(file, source.metadata.figure, figures)
                    sid = f"{chapter}/{entry.name}"
                    graph[sid] = dependencies(source, root)
                    blocks.append(Snippet(sid, source, entry.included_in_pdf, graph[sid]))
                else:
                    if isinstance(entry, Prose):
                        check_figure(path, entry.figure, figures)
                    blocks.append(entry)
            except ValueError as exc:
                errors.append(str(exc))
        chapters.append(Chapter(chapter, blocks))

    for sid, deps in graph.items():
        for dep in deps:
            if dep not in graph:
                errors.append(f"{sid}: unresolved snippet dependency {dep}")
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as exc:
        errors.append("circular snippet dependency: " + " -> ".join(exc.args[1]))
    if errors:
        raise ValueError("\n".join(errors))
    return Document(chapters)
