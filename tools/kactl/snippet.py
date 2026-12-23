"""Strip contest annotations, parse snippet headers, hash listings."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import textwrap
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from . import REPO_ROOT

KNOWN_COMMANDS = [
    "Author",
    "Date",
    "Description",
    "Source",
    "Time",
    "Memory",
    "License",
    "Status",
    "Usage",
    "Details",
]
REQUIRED_COMMANDS = ["Author", "Description"]
COMMENT_TYPES = [
    ("/**", "*/"),
    ("'''", "'''"),
    ('"""', '"""'),
]

# Former \kactlimport[-l ...] flags, keyed by basename.
LISTINGS_BY_NAME: dict[str, tuple[str, str]] = {
    "template.cpp": ("raw", "C++"),
    ".bashrc": ("raw", "bash"),
    ".vimrc": ("raw", "raw"),
    "hash.sh": ("raw", "raw"),
    "troubleshoot.txt": ("raw", "raw"),
    "techniques.txt": ("raw", "raw"),
}

LISTINGS_BY_EXT: dict[str, tuple[str, str]] = {
    "cpp": ("comments", "C++"),
    "cc": ("comments", "C++"),
    "c": ("comments", "C++"),
    "h": ("comments", "C++"),
    "hpp": ("comments", "C++"),
    "java": ("comments", "Java"),
    "kt": ("comments", "Java"),
    "py": ("comments", "Python"),
    "ps": ("raw", "raw"),
    "sh": ("raw", "bash"),
    "txt": ("raw", "raw"),
}

CLI_LANG: dict[str, tuple[str, str]] = {
    "cpp": ("comments", "C++"),
    "cc": ("comments", "C++"),
    "c": ("comments", "C++"),
    "h": ("comments", "C++"),
    "hpp": ("comments", "C++"),
    "java": ("comments", "Java"),
    "kt": ("comments", "Java"),
    "py": ("comments", "Python"),
    "ps": ("raw", "raw"),
    "raw": ("raw", "raw"),
    "rawcpp": ("raw", "C++"),
    "sh": ("raw", "bash"),
    "rawpy": ("raw", "Python"),
}

SYNTAX_BY_NAME: dict[str, str] = {
    "template.cpp": "cpp",
    ".bashrc": "bash",
    ".vimrc": "plaintext",
    "hash.sh": "bash",
    "troubleshoot.txt": "plaintext",
    "techniques.txt": "plaintext",
}

SYNTAX_BY_EXT: dict[str, str] = {
    "cpp": "cpp",
    "cc": "cpp",
    "c": "cpp",
    "h": "cpp",
    "hpp": "cpp",
    "java": "java",
    "kt": "java",
    "py": "python",
    "sh": "bash",
}

SYNTAX_BY_FLAG: dict[str, str] = {
    "cpp": "cpp",
    "cc": "cpp",
    "c": "cpp",
    "h": "cpp",
    "hpp": "cpp",
    "java": "java",
    "kt": "java",
    "py": "python",
    "sh": "bash",
    "rawcpp": "cpp",
    "rawpy": "python",
    "ps": "plaintext",
    "raw": "plaintext",
}


@dataclass
class ProcessedSnippet:
    path: Path
    caption: str
    mode: str
    listings_lang: str
    syntax_lang: str
    commands: dict[str, str] = field(default_factory=dict)
    includes: list[str] = field(default_factory=list)
    code: str = ""
    hash_prefix: str = ""
    line_count: int = 0
    error: str = ""


def parse_include(line: str) -> str | None:
    line = line.strip()
    if line.startswith("#include"):
        return line[8:].strip()
    return None


def find_start_comment(source: str, start: int | None = None):
    first = (-1, -1, None)
    for s, e in COMMENT_TYPES:
        i = source.find(s, start)
        if i != -1 and (i < first[0] or first[0] == -1):
            first = (i, i + len(s), e)
    return first


def ext_of(name: str) -> str:
    if "." not in name:
        return ""
    return name.rsplit(".", 1)[-1]


def resolve_language(filename: str, lang_flag: str | None = None) -> tuple[str, str]:
    """Return (mode, listings_lang). mode is 'comments' or 'raw'."""
    if lang_flag:
        key = lang_flag.lower()
        if key not in CLI_LANG:
            raise ValueError("Unknown language: " + str(lang_flag))
        return CLI_LANG[key]
    if filename in LISTINGS_BY_NAME:
        return LISTINGS_BY_NAME[filename]
    ext = ext_of(filename).lower()
    if ext in LISTINGS_BY_EXT:
        return LISTINGS_BY_EXT[ext]
    if ext in CLI_LANG:
        return CLI_LANG[ext]
    raise ValueError("Unknown language: " + str(ext or filename))


def resolve_syntax_language(filename: str, lang_flag: str | None = None) -> str:
    """Return a target-neutral syntax id without inferring it in the web app."""
    if lang_flag:
        return SYNTAX_BY_FLAG.get(lang_flag.lower(), "plaintext")
    if filename in SYNTAX_BY_NAME:
        return SYNTAX_BY_NAME[filename]
    return SYNTAX_BY_EXT.get(ext_of(filename).lower(), "plaintext")


@lru_cache(maxsize=1)
def hash_preprocessor() -> str:
    # Apple's cpp rejects -fpreprocessed, making every listing hash empty input.
    if sys.platform == "darwin":
        for version in (15, 14, 13):
            cpp = shutil.which(f"cpp-{version}")
            if cpp:
                return cpp
    return "cpp"


def hash_source(code: str) -> str:
    script = REPO_ROOT / "content" / "contest" / "hash.sh"
    p = subprocess.Popen(
        ["sh", str(script)],
        env={"CPP": hash_preprocessor(), **os.environ},
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        encoding="utf-8",
        cwd=str(REPO_ROOT),
    )
    hsh, _ = p.communicate(code)
    return hsh.split(None, 1)[0]


def command_value(command: str, value: str) -> str:
    if command != "Usage":
        return value.lstrip()
    # The first line may follow "Usage:" directly. Remove the comment margin
    # from continuation lines while retaining indentation inside code examples.
    first, _, rest = value.partition("\n")
    return "\n".join(filter(None, (first, textwrap.dedent(rest).expandtabs(2)))).strip()


def process_with_comments(
    path: Path,
    caption: str,
    listings_lang: str,
    syntax_lang: str,
    text: str,
) -> ProcessedSnippet:
    error = ""
    includelist: list[str] = []
    nlines: list[str] = []
    for line in text.splitlines():
        if "exclude-line" in line:
            continue
        if "include-line" in line:
            line = line.replace("// ", "", 1)
        had_comment = "///" in line
        keep_include = "keep-include" in line
        line = line.split("///")[0].rstrip()
        if line == "#pragma once":
            continue
        if had_comment and not line:
            continue
        include = parse_include(line)
        if include is not None and not keep_include:
            includelist.append(include)
            continue
        nlines.append(line)

    source = "\n".join(nlines)
    nsource = ""
    start, start2, end_str = find_start_comment(source)
    end = 0
    commands: dict[str, str] = {}
    while start >= 0 and not error:
        nsource = nsource.rstrip() + source[end:start]
        end = source.find(end_str, start2)
        if end < start:
            error = "Invalid %s %s comments." % (source[start:start2], end_str)
            break
        comment = source[start2:end].strip()
        end += len(end_str)
        start, start2, end_str = find_start_comment(source, end)

        command = None
        value = ""
        for raw_line in comment.split("\n"):
            allow_command = False
            cline = raw_line.strip()
            if cline.startswith("*"):
                cline = cline[1:].strip()
                allow_command = True
            ind = cline.find(":")
            if (
                allow_command
                and ind != -1
                and " " not in cline[:ind]
                and cline
                and cline[0].isalpha()
                and cline[0].isupper()
            ):
                if command:
                    if command not in KNOWN_COMMANDS:
                        error = error + "Unknown command: " + command + ". "
                    commands[command] = command_value(command, value)
                command = cline[:ind]
                value = cline[ind + 1 :].strip()
            else:
                if command == "Usage":
                    cline = raw_line.lstrip()[1:] if allow_command else raw_line
                value = value + "\n" + cline
        if command:
            if command not in KNOWN_COMMANDS:
                error = error + "Unknown command: " + command + ". "
            commands[command] = command_value(command, value)
    for rcommand in sorted(set(REQUIRED_COMMANDS) - set(commands)):
        error = error + "Missing command: " + rcommand + ". "
    if end >= 0:
        nsource = nsource.rstrip() + source[end:]
    nsource = nsource.strip()

    hash_prefix = ""
    if not error and listings_lang in ("C++", "Java"):
        hash_prefix = hash_source(nsource) + ", "

    line_count = len(nsource.split("\n")) if nsource else 0
    return ProcessedSnippet(
        path=path,
        caption=caption,
        mode="comments",
        listings_lang=listings_lang,
        syntax_lang=syntax_lang,
        commands=commands,
        includes=includelist,
        code=nsource,
        hash_prefix=hash_prefix,
        line_count=line_count,
        error=error,
    )


def process_raw(
    path: Path,
    caption: str,
    listings_lang: str,
    syntax_lang: str,
    text: str,
) -> ProcessedSnippet:
    code = text.strip()
    return ProcessedSnippet(
        path=path,
        caption=caption,
        mode="raw",
        listings_lang=listings_lang,
        syntax_lang=syntax_lang,
        code=code,
        line_count=len(code.split("\n")) if code else 0,
    )


def process_path(path: Path, lang_flag: str | None = None) -> ProcessedSnippet:
    caption = path.name
    try:
        mode, listings_lang = resolve_language(path.name, lang_flag)
    except ValueError as err:
        return ProcessedSnippet(
            path=path,
            caption=caption,
            mode="raw",
            listings_lang="raw",
            syntax_lang="plaintext",
            error=str(err),
        )
    syntax_lang = resolve_syntax_language(path.name, lang_flag)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return ProcessedSnippet(
            path=path,
            caption=caption,
            mode=mode,
            listings_lang=listings_lang,
            syntax_lang=syntax_lang,
            error="Could not read source.",
        )
    if mode == "raw":
        return process_raw(path, caption, listings_lang, syntax_lang, text)
    return process_with_comments(path, caption, listings_lang, syntax_lang, text)
