"""Typeset the same ordered chapter blocks, including literal code examples."""

from __future__ import annotations

from pathlib import Path

from . import BUILD
from .chapter import HEADINGS, unaccented
from .checksum import hash_source
from .model import Chapter, Document, Heading, Prose, Snippet
from .richtext import Break, Items, RichText, Span, Style, Table
from .snippet import ProcessedSnippet

# Escape once, character by character. Inserted TeX must not be escaped again.
TEXT = str.maketrans({
    **{c: "\\" + c for c in "{}_#$%&"},
    "\\": r"\textbackslash{}", "^": r"\caret{}", "~": r"\codetilde{}",
    "<": r"\ensuremath{<}", ">": r"\ensuremath{>}",
    "\u00a0": "~", "\u2009": r"\,",
})
STYLE = {"em": "emph", "strong": "textbf"}
INDEX_QUOTES = str.maketrans({c: '"' + c for c in '!@"|'})
CODE = TEXT | str.maketrans({
    "<": "<", ">": ">", "{": r"\char123{}", "}": r"\char125{}", "\\": r"\char92{}",
})


def code_tex(code: str) -> str:
    lines = []
    for line in code.split("\n"):
        indent = len(line) - len(line.lstrip(" "))
        literal = line[indent:].translate(CODE).replace("--", "-{}-")
        lines.append(r"\ " * indent + literal)
    return r"\texttt{" + "\\\\{}\n".join(lines) + "}"


def rich_tex(content: RichText) -> str:
    out = []
    for node in content:
        if isinstance(node, str):
            out.append(node.translate(TEXT))
        elif isinstance(node, Span):
            if node.kind == "code":
                out.append(code_tex(node.text))
            elif node.kind == "complexity":
                out.append(r"\bigo{" + node.text + "}")
            elif node.kind == "math":
                out.append("$" + node.text + "$")
            elif node.text.startswith(r"\begin{align*}"):
                out.append(node.text)
            else:
                out.append(r"\[" + node.text + r"\]")
        elif isinstance(node, Style):
            body = rich_tex(node.children)
            if node.kind == "small":
                out.append(r"{\scriptsize " + body + "}")
            else:
                out.append("\\" + STYLE[node.kind] + "{" + body + "}")
        elif isinstance(node, Break):
            out.append(r"\\" if node.kind == "break" else "\n\n")
        elif isinstance(node, Items):
            out.append(r"\begin{itemize}" + ("[noitemsep]" if node.compact else ""))
            out.extend(r"\item " + rich_tex(item) + "\n" for item in node.items)
            out.append(r"\end{itemize}")
        elif isinstance(node, Table):
            # Share space between columns, even for compact numeric tables.
            out.append(r"\begin{center}\setlength{\tabcolsep}{1.5pt}")
            out.append(r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}" + node.columns + "@{}}\n")
            for i, row in enumerate(node.rows):
                out.append(" & ".join(map(rich_tex, row)) + r"\\")
                if i == 0:
                    out.append(r"\hline")
                out.append("\n")
            out.append(r"\end{tabular*}\end{center}")
    return "".join(out)


def listing_tex(source: ProcessedSnippet) -> str:
    name = source.path.name.translate(TEXT)
    stem = source.path.stem.translate(TEXT)
    meta = source.metadata
    figure = f"[content/{source.path.parent.name}/{meta.figure}]" if meta.figure else ""
    fields = [
        ("Description", rich_tex(meta.description)),
        ("Usage", code_tex(meta.usage) if meta.usage else ""),
        ("Memory", rich_tex(meta.memory)),
        ("Time", rich_tex(meta.time)),
    ]
    left = ", ".join(source.includes).translate(CODE)
    count = source.line_count
    right = f"{count} {'line' if count == 1 else 'lines'}" if count else ""
    lang = source.language
    if source.code and lang.mode == "comments" and lang.listings_lang in {"C++", "Java"}:
        try:
            right = hash_source(source.code) + ", " + right
        except ValueError as exc:
            raise ValueError(f"{source.path}: {exc}") from exc

    lines = [rf"\kactllisting{figure}{{%"]
    for label, body in fields:
        if body:
            lines.append(rf"\codeheader{{{label}}}{{{body}}}%")
    lines.extend([
        rf"}}{{{left}}}{{{right}}}",
        rf"\begin{{lstlisting}}[caption={{[{stem}]{name}}},language={lang.listings_lang}]",
        source.code,
        r"\end{lstlisting}",
    ])
    return "\n".join(lines)


def chapter_tex(chapter: Chapter) -> str:
    lines = []
    previous = None
    for block in chapter.blocks:
        if isinstance(block, Snippet) and not block.included_in_pdf:
            continue
        if isinstance(block, Heading):
            title = block.title.translate(TEXT)
            cmd = HEADINGS[block.level - 1] + ("*" if block.starred else "")
            lines.append(rf"\{cmd}{{{title}}}")
            if block.level > 1 and not block.starred:
                key = unaccented(block.title).replace("–", "-").translate(TEXT)
                lines.append(rf"\index{{{key.translate(INDEX_QUOTES)}@{title.translate(INDEX_QUOTES)}}}")
        elif isinstance(block, Prose):
            if block.figure:
                path = f"content/{chapter.id}/{block.figure}"
                lines.append(rf"\begin{{center}}\includegraphics[width=25mm]{{{path}}}\end{{center}}")
            lines.append(rich_tex(block.content))
        else:
            if isinstance(previous, Prose):
                lines.append(r"\par\smallskip")
            lines.append(listing_tex(block.source))
        previous = block
    return "\n".join(lines) + "\n"


def write_pdf_artifacts(document: Document, dest: Path = BUILD / "chapters") -> None:
    # Finish all checksums before replacing any files from a working build.
    chapters = {c.id: chapter_tex(c) for c in document.chapters}
    dest.mkdir(parents=True, exist_ok=True)
    for name, text in chapters.items():
        (dest / f"{name}.tex").write_text(text, encoding="utf-8")
