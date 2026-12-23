"""The notebook's small text vocabulary. Math is opaque to both parsers.

Only the delimiters belong to us. TeX and KaTeX interpret the formula itself.
Code, including punctuation that has a meaning in TeX, is always literal.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Union


@dataclass(frozen=True)
class Span:
    kind: Literal["code", "math", "display", "complexity"]
    text: str


@dataclass(frozen=True)
class Style:
    kind: Literal["strong", "em", "small"]
    children: RichText


@dataclass(frozen=True)
class Break:
    kind: Literal["break", "paragraph"]


@dataclass(frozen=True)
class Items:
    items: list[RichText]
    compact: bool


@dataclass(frozen=True)
class Table:
    rows: list[list[RichText]]
    columns: str


RichText = list[Union[str, Span, Style, Break, Items, Table]]


def plain_text(nodes: RichText) -> str:
    """Searchable words and punctuation without typesetting commands."""
    parts = []
    for node in nodes:
        if isinstance(node, str):
            parts.append(node)
        elif isinstance(node, Span):
            if node.kind == "code":
                parts.append(node.text)
            else:
                text = f"O({node.text})" if node.kind == "complexity" else node.text
                text = re.sub(r"\\(?:begin|end)\{[^}]*\}", " ", text)
                text = re.sub(r"\\(?:texttt|mathrm|text|left|right)\b", "", text)
                text = re.sub(r"\\([a-zA-Z]+)", r" \1 ", text)
                parts.append(re.sub(r"[{}\\&]", " ", text))
        elif isinstance(node, Style):
            parts.append(plain_text(node.children))
        elif isinstance(node, Break):
            parts.append(" ")
        elif isinstance(node, Items):
            parts.append(" " + " ".join(map(plain_text, node.items)) + " ")
        elif isinstance(node, Table):
            parts.append(" " + " ".join(plain_text(c) for row in node.rows for c in row) + " ")
    return " ".join("".join(parts).split())


# Scan only where a token can start. A delimiter inside math or code is
# consumed by that span, so e.g. array cells never split a surrounding table.
TOKEN = re.compile(
    r"\$\$?|\\(?:begin\{[^}]+\}|end\{[^}]+\}|[a-zA-Z]+|.)"
    r"|\n[ \t]*\n+|``|`|''|---?|~|\*\*|[{}&]|\bO\("
)
MATH = {"$": "$", "$$": "$$", r"\[": r"\]", r"\begin{align*}": r"\end{align*}"}
STYLES = {r"\textbf": "strong", r"\emph": "em", r"\scriptsize": "small"}
SYMBOLS = {
    "~": "\u00a0", "--": "–", "---": "—", "``": "“", "''": "”",
    r"\,": "\u2009", **{"\\" + c: c for c in "_$%#&{} "},
}


def _group_end(src: str, start: int, left: str, right: str) -> int:
    """Find the closing token of a group, skipping escaped characters."""
    depth = 1
    pos = start
    while pos < len(src):
        if src[pos] == "\\":
            pos += 2
            continue
        if src[pos] == left:
            depth += 1
        elif src[pos] == right:
            depth -= 1
            if not depth:
                return pos
        pos += 1
    return -1


class _Parser:
    def __init__(self, src: str, *, complexity: bool, chapter: bool):
        self.src = src
        self.pos = 0
        self.complexity = complexity
        self.chapter = chapter

    def through(self, delimiter: str) -> str:
        end = self.src.find(delimiter, self.pos)
        while delimiter.startswith("$") and end > 0:
            i = end
            while i and self.src[i - 1] == "\\":
                i -= 1
            if (end - i) % 2 == 0:
                break
            end = self.src.find(delimiter, end + 1)
        if end == -1:
            raise ValueError(f"expected closing {delimiter!r}")
        value = self.src[self.pos:end]
        self.pos = end + len(delimiter)
        return value

    def take(self, text: str) -> bool:
        if not self.src.startswith(text, self.pos):
            return False
        self.pos += len(text)
        return True

    def group(self, left: str, right: str) -> str:
        """Read a balanced group, having already consumed its opening token."""
        start = self.pos
        end = _group_end(self.src, start, left, right)
        if end < 0:
            raise ValueError(f"expected closing {right!r}")
        self.pos = end + 1
        return self.src[start:end]

    def skip_space(self) -> None:
        while self.pos < len(self.src) and self.src[self.pos].isspace():
            self.pos += 1

    def table(self) -> Table:
        if not self.take("{"):
            raise ValueError("missing table column specification")
        columns = self.group("{", "}")
        if not re.fullmatch(r"[lcr]+(?:\|[lcr]+)*", columns):
            raise ValueError(f"unsupported table columns {columns!r}")
        width = len(columns.replace("|", ""))
        rows = []
        self.skip_space()
        while not self.take(r"\end{tabular}"):
            row = []
            while True:
                cell, end = self.read({"&", r"\\", r"\end{tabular}"})
                row.append(cell)
                if end != "&":
                    break
            if len(row) != width:
                raise ValueError(f"table row {len(rows) + 1}: expected {width} cells, got {len(row)}")
            rows.append(row)
            if end == r"\end{tabular}":
                break
            self.skip_space()
            if self.take(r"\hline"):
                if len(rows) != 1:
                    raise ValueError("table rule must follow the header row")
                self.skip_space()
        if not rows:
            raise ValueError("empty table")
        return Table(rows, columns)

    def items(self) -> Items:
        compact = self.take("[noitemsep]")
        self.skip_space()
        if not self.take(r"\item"):
            raise ValueError("expected an item")
        items = []
        while True:
            item, end = self.read({r"\item", r"\end{itemize}"})
            items.append(item)
            if end != r"\item":
                return Items(items, compact)

    def read(self, stops: set[str]) -> tuple[RichText, str]:
        nodes: RichText = []

        def text(value: str):
            if not value:
                return
            value = re.sub(r"[ \n\t]+", " ", value)
            if nodes and isinstance(nodes[-1], str):
                nodes[-1] += value
            else:
                nodes.append(value)

        while match := TOKEN.search(self.src, self.pos):
            text(self.src[self.pos:match.start()])
            token = match[0]
            self.pos = match.end()
            if token in stops:
                break
            if token in SYMBOLS:
                text(SYMBOLS[token])
            elif token in MATH:
                formula = self.through(MATH[token]).strip()
                if token == r"\begin{align*}":
                    formula = token + formula + MATH[token]
                if (self.complexity and token == "$" and formula.startswith("O(")
                        and _group_end(formula, 2, "(", ")") == len(formula) - 1):
                    nodes.append(Span("complexity", formula[2:-1]))
                else:
                    nodes.append(Span("math" if token == "$" else "display", formula))
            elif token == "O(" and self.complexity:
                nodes.append(Span("complexity", self.group("(", ")")))
            elif token == "`":
                nodes.append(Span("code", self.through("`")))
            elif token == r"\verb" and self.pos < len(self.src):
                self.pos += 1
                nodes.append(Span("code", self.through(self.src[self.pos - 1])))
            elif token == r"\texttt" and self.take("{"):
                code = self.group("{", "}")
                code = re.sub(r"\\([_#$%&{}])", r"\1", code)
                nodes.append(Span("code", code))
            elif token == "**":
                children, _ = self.read({"**"})
                nodes.append(Style("strong", children))
            elif token in STYLES and self.take("{"):
                children, _ = self.read({"}"})
                nodes.append(Style(STYLES[token], children))
            elif token == r"\\":
                nodes.append(Break("break"))
            elif token.startswith("\n"):
                nodes.append(Break("paragraph"))
            elif self.chapter and token == r"\begin{tabular}":
                nodes.append(self.table())
            elif self.chapter and token == r"\begin{itemize}":
                nodes.append(self.items())
            elif token.startswith("\\"):
                raise ValueError(f"unsupported markup {token!r}")
            else:
                text(token)
        else:
            if stops:
                raise ValueError("expected " + " or ".join(sorted(stops)))
            text(self.src[self.pos:])
            self.pos = len(self.src)
            token = ""

        if nodes and isinstance(nodes[0], str):
            nodes[0] = nodes[0].lstrip(" ")
        if nodes and isinstance(nodes[-1], str):
            nodes[-1] = nodes[-1].rstrip(" ")
        return [n for n in nodes if n != ""], token


def parse(
    text: str,
    *,
    complexity: bool = False,
    chapter: bool = False,
    path: Path | None = None,
    start_line: int = 1,
    source_lines: list[int] | None = None,
) -> RichText:
    parser = _Parser(text.strip(), complexity=complexity, chapter=chapter)
    try:
        return parser.read(set())[0]
    except ValueError as err:
        offset = len(text) - len(text.lstrip()) + parser.pos
        index = text.count("\n", 0, offset)
        line = source_lines[index] if source_lines else start_line + index
        location = f"{path}:{line}" if path else f"line {line}"
        raise ValueError(f"{location}: {err}") from err
