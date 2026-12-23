"""A notebook is an ordered sequence of chapters. Each snippet occurs once."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator

from .richtext import RichText
from .snippet import ProcessedSnippet


@dataclass(frozen=True)
class Heading:
    id: str
    title: str
    level: int
    starred: bool = False


@dataclass(frozen=True)
class Prose:
    id: str
    content: RichText
    figure: str = ""


@dataclass(frozen=True)
class Snippet:
    id: str
    source: ProcessedSnippet
    included_in_pdf: bool
    dependencies: tuple[str, ...]


@dataclass(frozen=True)
class Chapter:
    id: str
    blocks: list[Heading | Prose | Snippet]

    @property
    def title(self) -> str:
        return next(b.title for b in self.blocks if isinstance(b, Heading) and b.level == 1)


@dataclass(frozen=True)
class Document:
    chapters: list[Chapter]

    def snippets(self) -> Iterator[Snippet]:
        for chapter in self.chapters:
            for block in chapter.blocks:
                if isinstance(block, Snippet):
                    yield block
