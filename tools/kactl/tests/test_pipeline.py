"""Compare both renderers on the actual notebook and validate bad inputs in isolation."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.kactl.emit_json import document_payload
from tools.kactl.emit_tex import chapter_tex, listing_tex
from tools.kactl.pipeline import build_document


class TestSharedDocument(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = build_document()
        cls.payload = document_payload(cls.document)
        cls.records = {s.id: s for s in cls.document.snippets()}
        cls.web = {s["id"]: s for s in cls.payload["snippets"]}

    def test_one_record_per_destination_in_order(self):
        document = self.payload["document"]
        ids = [b["id"] for b in document]
        self.assertEqual(len(set(ids)), len(ids))
        self.assertIn("graph/h/erdos-gallai-theorem", ids)
        self.assertIn("graph/h/konig-path-cover-dilworth", ids)
        blocks = [b for b in document if b["type"] == "snippet"]
        self.assertEqual([b["id"] for b in blocks], list(self.records))
        self.assertEqual(len(self.payload["snippets"]), len(self.records))
        for b in blocks:
            sid = b["id"]
            with self.subTest(sid=sid):
                record = self.records[sid]
                self.assertEqual(self.web[sid]["includedInPdf"], record.included_in_pdf)
                self.assertEqual(b["includedInPdf"], record.included_in_pdf)
                self.assertEqual(self.web[sid]["code"], record.source.code)
                self.assertEqual(self.web[sid]["language"], record.source.language.syntax_lang)
                self.assertTrue(set(self.web[sid]["dependencies"]) <= self.web.keys())

    def test_tex_and_web_use_identical_order_and_code(self):
        # Hash correctness is checked separately against the contest script.
        with patch("tools.kactl.emit_tex.hash_source", return_value="012345"):
            for chapter in self.document.chapters:
                tex = chapter_tex(chapter)
                bodies = re.findall(r"\\begin\{lstlisting\}[^\n]*\n(.*?)\n\\end\{lstlisting\}", tex, re.S)
                expected = [
                    self.web[b["id"]]["code"] for b in self.payload["document"]
                    if b["type"] == "snippet" and b["chapter"] == chapter.id and b["includedInPdf"]
                ]
                self.assertEqual(bodies, expected, chapter.id)

    def test_excluded_and_unlisted_sources_stay_available(self):
        for name in ("graph/GeneralMatching.h", "number-theory/Euclid.java", "data-structures/UnionFind.h"):
            self.assertFalse(self.web[name]["includedInPdf"])
        self.assertEqual(self.web["contest/template.cpp"]["language"], "cpp")
        self.assertEqual(self.web["contest/.bashrc"]["language"], "bash")
        self.assertEqual(self.web["contest/.vimrc"]["language"], "plaintext")
        self.assertEqual(self.web["contest/hash.sh"]["language"], "bash")

    def test_figures_have_no_embedded_layout_commands(self):
        self.assertEqual(self.web["geometry/ConvexHull.h"]["figure"], "ConvexHull")
        self.assertEqual(self.web["geometry/lineDistance.h"]["figure"], "lineDistance")
        self.assertIn("signed distance", self.web["geometry/lineDistance.h"]["searchText"])
        prose = [b for b in self.payload["document"] if b["type"] == "prose"]
        self.assertIn("sphericalCoordinates", [b.get("figure") for b in prose])
        for command in ("myneedspace", "includegraphics", "minipage", "vspace", "kactlfigdesc"):
            self.assertNotIn(command, json.dumps(self.payload))
        tex = listing_tex(self.records["geometry/ConvexHull.h"].source)
        self.assertIn(r"\kactllisting[content/geometry/ConvexHull]{", tex)

    def test_usage_preserves_relative_indentation(self):
        for name in ("geometry/SegmentIntersection.h", "geometry/lineIntersection.h"):
            self.assertIn("\n  cout", self.web[name]["usage"])
            self.assertIn(r"\ \ cout", listing_tex(self.records[name].source))
        self.assertIn("~3", self.web["graph/2sat.h"]["usage"])
        self.assertIn("[&]", self.web["graph/SCC.h"]["usage"])

    def test_only_pdf_uses_the_checksum_tool(self):
        with patch("tools.kactl.emit_tex.hash_source", return_value="abcdef") as checksum:
            document_payload(build_document())
            listing_tex(self.records["contest/template.cpp"].source)
            checksum.assert_not_called()
            tex = listing_tex(self.records["contest/Random.h"].source)
            self.assertIn("abcdef, ", tex)
            checksum.assert_called_once_with(self.web["contest/Random.h"]["code"])


class TestValidation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "content"
        self.root.mkdir()
        self.chapter = self.root / "test"
        self.chapter.mkdir()
        (self.root / "kactl.tex").write_text("% \\kactlchapter{ignored}\n\\kactlchapter{test}")
        (self.chapter / "chapter.tex").write_text("\\chapter{Example}\n\\kactlimport{My_file.h}")
        self.write("My_file.h", "int x;")

    def write(self, name, body):
        (self.chapter / name).write_text("/**\n * Author: me\n * Description: Example\n */\n" + body)

    def test_missing_file_and_invalid_metadata_are_reported_together(self):
        (self.chapter / "chapter.tex").write_text("\\chapter{Test}\n\\kactlimport{Missing.h}")
        (self.chapter / "My_file.h").write_text("/**\n * Mistake: x\n */")
        with self.assertRaises(ValueError) as ctx:
            build_document(self.root)
        self.assertIn("chapter.tex:2: missing snippet Missing.h", str(ctx.exception))
        self.assertIn("My_file.h:2: Unknown metadata field Mistake", str(ctx.exception))

    def test_missing_and_cyclic_dependencies_fail_validation(self):
        self.write("My_file.h", '#include "Other.h"\nint x;')
        with self.assertRaisesRegex(ValueError, "unresolved snippet dependency test/Other.h"):
            build_document(self.root)
        self.write("Other.h", '#include "My_file.h"\nint y;')
        with self.assertRaisesRegex(ValueError, "circular snippet dependency"):
            build_document(self.root)

    def test_missing_imported_prose_is_reported(self):
        (self.chapter / "chapter.tex").write_text("\\chapter{Test}\n\\import{missing.tex}")
        with self.assertRaisesRegex(ValueError, "missing.tex"):
            build_document(self.root)

    def test_comments_do_not_shift_error_lines(self):
        chapter = self.chapter / "chapter.tex"
        text = "First line.\n% A comment\n\\badmarkup"
        chapter.write_text("\\chapter{Test}\n" + text)
        with self.assertRaisesRegex(ValueError, "chapter.tex:4: unsupported markup"):
            build_document(self.root)
        chapter.write_text("\\chapter{Test}\n\\import{more.tex}")
        (self.chapter / "more.tex").write_text("% Comment\n\n" + text)
        with self.assertRaisesRegex(ValueError, "more.tex:5: unsupported markup"):
            build_document(self.root)

    def test_underscore_is_escaped_in_both_names(self):
        doc = build_document(self.root)
        self.assertIn(r"caption={[My\_file]My\_file.h}", chapter_tex(doc.chapters[0]))

    def test_duplicate_heading_slugs_and_escaped_titles(self):
        (self.chapter / "chapter.tex").write_text(r"""\chapter{One \& Two}
\section{Title}
\subsection{Title}
\subsection{Title 2}
\section{Café!}
""")
        doc = build_document(self.root)
        blocks = document_payload(doc)["document"]
        self.assertEqual(blocks[0]["title"], "One & Two")
        self.assertEqual([b["id"].split("/")[-1] for b in blocks[:5]],
                         ["one-two", "title", "title-2", "title-2-2", "cafe"])
        tex = chapter_tex(doc.chapters[0])
        self.assertIn(r"\chapter{One \& Two}", tex)
        self.assertIn(r'\index{Cafe"!@Café"!}', tex)

    def test_comments_leave_code_and_nonbreaking_spaces_intact(self):
        (self.chapter / "chapter.tex").write_text(r"""\chapter{Test}
Use `\kactlimport{My_file.h}` to print `x % y` % comment
and \verb@100%@ with 10\%~more. % another comment
""")
        doc = build_document(self.root)
        prose = document_payload(doc)["document"][1]
        self.assertEqual(prose["searchText"], r"Use \kactlimport{My_file.h} to print x % y and 100% with 10% more.")
        self.assertIn(" more.", prose["content"][-1])

    def test_both_figure_formats_must_exist_with_exact_case(self):
        (self.chapter / "chapter.tex").write_text("\\chapter{Test}\n\\kactlfigure{Drawing}\nFigure.")
        images = self.root.parent / "web/src/figures"
        images.mkdir(parents=True)
        (images / "drawing.png").touch()
        with self.assertRaisesRegex(ValueError, "missing figure .*Drawing.pdf"):
            build_document(self.root)
        (self.chapter / "Drawing.pdf").touch()
        with self.assertRaisesRegex(ValueError, "missing figure .*Drawing.png"):
            build_document(self.root)
        (images / "drawing.png").rename(images / "Drawing.png")
        doc = build_document(self.root)
        self.assertEqual(document_payload(doc)["document"][1]["figure"], "Drawing")
