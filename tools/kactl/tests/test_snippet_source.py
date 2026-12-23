"""Boundary cases for author-facing snippet syntax and PDF checksums."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.kactl import CONTENT
from tools.kactl.checksum import hash_preprocessor, hash_source
from tools.kactl.richtext import Span
from tools.kactl.snippet import Metadata, process_path, resolve_language

HEADER = "/**\n * Author: Me\n * Description: Example\n */\n"


class TestSource(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name) / "Example.h"

    def read(self, text: str, lang: str | None = None):
        self.path.write_text(text, encoding="utf-8")
        return process_path(self.path, lang)

    def test_markup_and_literal_usage_have_distinct_syntax(self):
        snippet = self.read(r"""/**
 * Author: Me
 * Description: Parse `///` and $x_i$.
 * Figure: Example
 * Time: O(n + f(k)) or O(1)
 * Memory: O(n)
 * Usage:
 *  if (~x & y) {
 *    T::print("%d\n", x);
 *  }
 *  Done: return;
 */
int x;
""")
        meta = snippet.metadata
        self.assertEqual(meta.figure, "Example")
        self.assertEqual(
            meta.description,
            ["Parse ", Span("code", "///"), " and ", Span("math", "x_i"), "."],
        )
        self.assertEqual(
            meta.time, [Span("complexity", "n + f(k)"), " or ", Span("complexity", "1")]
        )
        self.assertEqual(meta.memory, [Span("complexity", "n")])
        self.assertEqual(
            meta.usage, 'if (~x & y) {\n  T::print("%d\\n", x);\n}\nDone: return;'
        )

    def test_annotations_are_comments_and_include_paths_are_isolated(self):
        snippet = self.read(HEADER + """ #pragma once // comment
 # include "lib/Point.h" // needed
#include <vector>
#include <format> /** keep-include */
// #include <map> /// include-line, keep-include
int x; /** exclude-line */
int y; /// exclude-line
auto url = "file:///exclude-line"; /// note
/** An ordinary comment. */
""")
        self.assertEqual(snippet.includes, ['"lib/Point.h"', "<vector>"])
        self.assertEqual(snippet.code.splitlines(), [
            "#include <format>",
            "#include <map>",
            'auto url = "file:///exclude-line";',
            "/** An ordinary comment. */",
        ])
        self.assertEqual(snippet.line_count, 4)

    def test_only_the_leading_python_docstring_is_metadata(self):
        code = 'def f():\n    """Docstring."""\n    return 1'
        snippet = self.read('"""\nAuthor: me\nDescription: F\n"""\n' + code, "py")
        self.assertEqual(snippet.metadata.description, ["F"])
        self.assertEqual(snippet.code, code)

    def test_raw_mode_skips_metadata_and_directives(self):
        code = "#include <iostream>\n/// Example"
        snippet = self.read(code, "rawcpp")
        self.assertEqual(snippet.language, resolve_language("template.cpp"))
        self.assertEqual(snippet.metadata, Metadata())
        self.assertEqual(snippet.includes, [])
        self.assertEqual(snippet.code, code)

    def test_known_fields_allow_extra_indent(self):
        text = HEADER.replace("Example", "Example\n *  Time: O(n)")
        snippet = self.read(text + "int x;")
        self.assertEqual(snippet.metadata.description, ["Example"])
        self.assertEqual(snippet.metadata.time, [Span("complexity", "n")])

    def test_errors_report_file_and_line(self):
        for text, error in [
            ("int x;", "1: Expected a metadata comment"),
            ("\n/**", "2: Unterminated"),
            ("/**\n * Author: me\n */", "1: Missing Description"),
            (HEADER.replace("Description:", "Descrption:"), "3: Unknown metadata field Descrption"),
            (HEADER.replace("Description:", "Author:"), "3: Duplicate metadata field Author"),
            (HEADER.replace("Example", "\n *  an unmatched $"), "4: .*closing"),
            (HEADER + "int x; /// include-line", "5: include-line"),
            (HEADER + "#include bad", "5: Expected a quoted or system include"),
        ]:
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, r"Example\.h:" + error):
                self.read(text)


class TestChecksums(unittest.TestCase):
    def test_matches_contest_script(self):
        code = '#define M(a) a + \\\n  1\nint x = M(3); /* note */\n'
        expected = subprocess.check_output(
            ["sh", CONTENT / "contest/hash.sh"],
            input=code,
            text=True,
            env={**os.environ, "CPP": hash_preprocessor()},
        ).strip()
        self.assertEqual(hash_source(code), expected)
        self.assertEqual(hash_source(code + "// more text\n"), expected)

    def test_pragma_checksum_is_host_independent(self):
        code = (
            '#pragma GCC optimize("Ofast,unroll-loops")\n'
            '#pragma GCC target("avx2,bmi,bmi2,lzcnt,popcnt")'
        )
        self.assertEqual(hash_source(code), "a6c7b1")

    def test_failed_preprocessing_is_not_a_checksum(self):
        with patch.dict(os.environ, CPP="false"):
            with self.assertRaisesRegex(ValueError, "failed to preprocess"):
                hash_source("int x;")
