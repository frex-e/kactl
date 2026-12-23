"""Read snippet sources. Metadata and annotations live only in their own comments."""

from __future__ import annotations

import re
import textwrap
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Literal

from .richtext import RichText, parse


@dataclass(frozen=True)
class Language:
    mode: Literal["comments", "raw"]
    listings_lang: str
    syntax_lang: str


_CPP = Language("comments", "C++", "cpp")
_JAVA = Language("comments", "Java", "java")
_SHELL = Language("raw", "bash", "bash")
_RAW = Language("raw", "raw", "plaintext")
_RAW_CPP = Language("raw", "C++", "cpp")

# File extensions and explicit -l flags share the same rules. A few filenames
# have a specific presentation, e.g. template.cpp has no metadata comment.
_LANGUAGES = {
    "cpp": _CPP,
    "cc": _CPP,
    "c": _CPP,
    "h": _CPP,
    "hpp": _CPP,
    "java": _JAVA,
    "kt": _JAVA,
    "py": Language("comments", "Python", "python"),
    "sh": _SHELL,
    "txt": _RAW,
    "ps": _RAW,
    "raw": _RAW,
    "rawcpp": _RAW_CPP,
    "rawpy": Language("raw", "Python", "python"),
    "template.cpp": _RAW_CPP,
    ".bashrc": _SHELL,
    ".vimrc": _RAW,
    "hash.sh": Language("raw", "raw", "bash"),
}
UNLISTED_SUFFIXES = {
    f".{key}" for key, language in _LANGUAGES.items() if language.mode == "comments"
}


def resolve_language(filename: str, lang_flag: str | None = None) -> Language:
    key = lang_flag or (filename if filename in _LANGUAGES else Path(filename).suffix[1:])
    try:
        return _LANGUAGES[key.lower()]
    except KeyError:
        raise ValueError(f"Unknown language {key or filename!r}") from None


@dataclass(frozen=True)
class Metadata:
    author: str = ""
    description: RichText = field(default_factory=list)
    figure: str = ""
    usage: str = ""
    time: RichText = field(default_factory=list)
    memory: RichText = field(default_factory=list)
    status: str = ""
    source: str = ""
    license: str = ""
    date: str = ""
    details: str = ""


@dataclass(frozen=True)
class ProcessedSnippet:
    path: Path
    language: Language
    metadata: Metadata
    code: str
    includes: list[str]

    @property
    def line_count(self) -> int:
        return len(self.code.splitlines())


_FIELD_NAMES = {f.name.capitalize(): f.name for f in fields(Metadata)}
_FIELD = re.compile(r"([A-Z][\w-]*):(?!:)\s*(.*)")


def _field_value(path: Path, name: str, start: int, lines: list[str]) -> str | RichText:
    if name == "usage":
        # The first line can follow Usage: directly. Dedent only continuation
        # lines so that the relative indentation of literal code survives.
        rest = textwrap.dedent("\n".join(lines[1:])).expandtabs(2)
        return f"{lines[0]}\n{rest}".strip()
    value = "\n".join(line.strip() for line in lines)
    if name in {"description", "time", "memory"}:
        return parse(value, complexity=name != "description", path=path, start_line=start)
    return value.strip()


def _parse_metadata(path: Path, header: str, first_line: int) -> Metadata:
    values: dict[str, tuple[int, list[str]]] = {}
    current: list[str] | None = None
    for n, raw in enumerate(header.splitlines(), first_line):
        stripped = raw.lstrip()
        # A field starts at the comment margin. Indented code can contain
        # labels such as "Done:" and qualified names such as "T::f()".
        line = stripped[1:].removeprefix(" ") if stripped.startswith("*") else raw
        match = _FIELD.match(line.lstrip())
        if match and (match[1] in _FIELD_NAMES or not line[0].isspace()):
            key, value = match.groups()
            name = _FIELD_NAMES.get(key)
            if not name:
                raise ValueError(f"{path}:{n}: Unknown metadata field {key}")
            if name in values:
                raise ValueError(f"{path}:{n}: Duplicate metadata field {key}")
            current = [value]
            values[name] = n, current
        elif current is not None:
            current.append(line.rstrip())
        elif line.strip():
            raise ValueError(f"{path}:{n}: Expected a metadata field")

    missing = [k for k in ("Author", "Description") if k.lower() not in values]
    if missing:
        raise ValueError(f"{path}:{first_line}: Missing {', '.join(missing)}")
    return Metadata(**{
        name: _field_value(path, name, line, lines)
        for name, (line, lines) in values.items()
    })


# A marker is either a /// comment or a standalone trailing block annotation.
# Skip quoted literals so URLs, marker names and slashes in examples survive.
_ANNOTATION = re.compile(
    r'"(?:\\.|[^"\\])*"'
    r"|'(?:\\.|[^'\\])*'"
    r"|///(.*)"
    r"|/\*\*\s*(exclude-line|include-line|keep-include)\s*\*/\s*$"
)
_INCLUDE = re.compile(r'#\s*include\s*("[^"]+"|<[^>]+>)')


def _split_annotation(line: str) -> tuple[str, set[str]]:
    for match in _ANNOTATION.finditer(line):
        if match.lastindex:
            note = match[match.lastindex]
            return line[:match.start()].rstrip(), {s.strip() for s in note.split(",")}
    return line.rstrip(), set()


def _listing(path: Path, source: str, first_line: int) -> tuple[str, list[str]]:
    code: list[str] = []
    includes: list[str] = []
    for n, raw in enumerate(source.splitlines(), first_line):
        line, flags = _split_annotation(raw)
        if "exclude-line" in flags or (not line and raw.strip()):
            continue
        if "include-line" in flags:
            line, count = re.subn(r"^(\s*)// ?", r"\1", line)
            if not count:
                raise ValueError(f"{path}:{n}: include-line requires a // prefix")

        stripped = line.lstrip()
        if re.fullmatch(r"#\s*pragma\s+once\s*(?://.*)?", stripped):
            continue
        if re.match(r"#\s*include\b", stripped):
            if "keep-include" not in flags:
                match = _INCLUDE.match(stripped)
                if not match:
                    raise ValueError(f"{path}:{n}: Expected a quoted or system include")
                includes.append(match[1])
                continue
        elif "keep-include" in flags:
            raise ValueError(f"{path}:{n}: keep-include requires #include")
        code.append(line)
    return "\n".join(code).strip(), includes


def process_path(path: Path, lang_flag: str | None = None) -> ProcessedSnippet:
    try:
        language = resolve_language(path.name, lang_flag)
        text = path.read_text(encoding="utf-8")
    except (OSError, ValueError) as error:
        raise ValueError(f"{path}:1: {error}") from error

    if language.mode == "raw":
        return ProcessedSnippet(path, language, Metadata(), text.strip(), [])

    # Only the initial documentation comment contains metadata. Later
    # docstrings, examples and ordinary comments are part of the listing.
    source = text.lstrip()
    first_line = text.count("\n", 0, len(text) - len(source)) + 1
    opener = source[:3]
    if opener not in ("/**", "'''", '"""'):
        raise ValueError(f"{path}:{first_line}: Expected a metadata comment")
    closer = "*/" if opener == "/**" else opener
    header, end, body = source[3:].partition(closer)
    if not end:
        raise ValueError(f"{path}:{first_line}: Unterminated metadata comment")
    metadata = _parse_metadata(path, header, first_line)
    code, includes = _listing(path, body, first_line + header.count("\n"))
    return ProcessedSnippet(path, language, metadata, code, includes)
