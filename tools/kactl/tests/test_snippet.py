"""Real examples of contest source annotations and chapter structure."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.kactl import CONTENT
from tools.kactl.chapter import Import, chapter_order, parse_chapter, parse_import_lines
from tools.kactl.model import Heading
from tools.kactl.snippet import process_path, resolve_language


class TestLanguageMap(unittest.TestCase):
    def language(self, name):
        spec = resolve_language(name)
        return spec.mode, spec.listings_lang

    def test_contest_overrides_without_dash_l(self):
        self.assertEqual(self.language("template.cpp"), ("raw", "C++"))
        self.assertEqual(self.language(".bashrc"), ("raw", "bash"))
        self.assertEqual(self.language(".vimrc"), ("raw", "raw"))
        self.assertEqual(self.language("hash.sh"), ("raw", "raw"))
        self.assertEqual(self.language("techniques.txt"), ("raw", "raw"))

    def test_header_extension(self):
        self.assertEqual(self.language("Dinic.h"), ("comments", "C++"))


class TestStripAnnotations(unittest.TestCase):
    def test_include_line_and_exclude_line(self):
        path = CONTENT / "numerical" / "FastFourierTransform.h"
        processed = process_path(path)
        self.assertIn("C z = rt[j+k] * a[i+j+k];", processed.code)
        self.assertNotIn("exclude-line", processed.code)
        self.assertNotIn("include-line", processed.code)
        self.assertNotIn("(double *)&rt", processed.code)

    def test_output_format_is_included_as_code(self):
        path = CONTENT / "contest" / "Output.h"
        processed = process_path(path)
        self.assertIn('cout << format("{:08b}", 5);', processed.code)
        self.assertIn('cout << format("{:b}", 5);', processed.code)
        self.assertIn("setprecision(2)", processed.code)
        self.assertNotIn("include-line", processed.code)
        self.assertIn("cout << bitset<8>(5);", processed.code)

    def test_keep_include_stays_in_listing(self):
        path = CONTENT / "data-structures" / "OrderStatisticTree.h"
        processed = process_path(path)
        self.assertIn("#include <bits/extc++.h>", processed.code)
        self.assertNotIn("<bits/extc++.h>", processed.includes)

    def test_exclude_line_drops_mod_constant(self):
        path = CONTENT / "numerical" / "LinearRecurrence.h"
        processed = process_path(path)
        self.assertNotIn("const ll mod = 5", processed.code)


class TestChapterParse(unittest.TestCase):
    def test_order_matches_kactl_tex(self):
        self.assertEqual(
            chapter_order(),
            [
                "contest",
                "math",
                "data-structures",
                "numerical",
                "number-theory",
                "combinatorial",
                "graph",
                "strings",
                "geometry",
                "various",
                "appendix",
            ],
        )

    def test_commented_kactlimport_sets_included_in_pdf(self):
        imports = parse_import_lines(
            [
                r"\kactlimport{Active.h}",
                r"% \kactlimport{Commented.h}",
                r"  %\kactlimport{IndentedComment.h}",
                r"\kactlimport[-l raw]{Raw.txt}",
                r"% \kactlimport{LaterActive.h}",
                r"\kactlimport{LaterActive.h}",
                r"\kactlimport{StayActive.h}",
                r"% \kactlimport{StayActive.h}",
                r"\section{Not an import}",
            ]
        )
        self.assertTrue(imports["Active.h"].included_in_pdf)
        self.assertFalse(imports["Commented.h"].included_in_pdf)
        self.assertFalse(imports["IndentedComment.h"].included_in_pdf)
        self.assertTrue(imports["Raw.txt"].included_in_pdf)
        self.assertEqual(imports["Raw.txt"].lang_flag, "raw")
        self.assertTrue(imports["LaterActive.h"].included_in_pdf)
        self.assertTrue(imports["StayActive.h"].included_in_pdf)
        self.assertEqual(imports["LaterActive.h"].line, 6)
        self.assertEqual(imports["StayActive.h"].line, 7)

    def test_document_uses_the_active_import_position(self):
        with tempfile.TemporaryDirectory() as tmp:
            chapter = Path(tmp) / "chapter.tex"
            chapter.write_text(r"""\chapter{Synthetic}
% \kactlimport{Duplicate.h}
\kactlimport{Between.h}
\section{Before active import}
\kactlimport{Duplicate.h}
""")
            blocks = parse_chapter(chapter)
        self.assertEqual([type(b) for b in blocks], [Heading, Import, Heading, Import])
        self.assertEqual(blocks[1], Import("Between.h", 3, True))
        self.assertEqual(blocks[-1], Import("Duplicate.h", 5, True))

    def test_duplicate_active_import_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate active"):
            parse_import_lines([r"\kactlimport{X.h}", r"\kactlimport{X.h}"])

    def test_raw_template_keeps_include(self):
        template = process_path(CONTENT / "contest" / "template.cpp")
        self.assertEqual(template.language.mode, "raw")
        self.assertIn("#include <bits/stdc++.h>", template.code)
