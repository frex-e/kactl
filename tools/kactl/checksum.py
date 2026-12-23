"""Compute the six-character contest checksum used by hash.sh and :Hash."""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys


def hash_preprocessor() -> str:
    if cpp := os.environ.get("CPP"):
        return cpp
    # Apple's cpp does not support -fpreprocessed.
    if sys.platform == "darwin":
        for version in (16, 15, 14, 13):
            if cpp := shutil.which(f"cpp-{version}"):
                return cpp
    return "cpp"


def hash_source(code: str) -> str:
    # In -fpreprocessed mode GCC interprets pragmas only at column 1. Indent
    # them to avoid host target checks and injected optimization macros.
    # Whitespace is discarded below, preserving the contest checksum.
    code = re.sub(r"^#(?=\s*pragma\s+GCC\b)", " #", code, flags=re.M)
    cpp = hash_preprocessor()
    try:
        result = subprocess.run(
            [cpp, "-dD", "-P", "-fpreprocessed"],
            input=code.encode("utf-8"),
            capture_output=True,
            check=True,
        )
    except OSError as error:
        raise ValueError(f"Cannot run {cpp}: {error}") from error
    except subprocess.CalledProcessError as error:
        message = error.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(f"{cpp} failed to preprocess listing: {message}") from error
    normalized = b"".join(result.stdout.split())
    return hashlib.md5(normalized, usedforsecurity=False).hexdigest()[:6]
