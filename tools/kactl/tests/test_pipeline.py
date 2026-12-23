"""Consistency tests for the shared document model and output adapters."""

from __future__ import annotations

import unittest

from tools.kactl.emit_json import document_payload
from tools.kactl.emit_tex import listing_tex
from tools.kactl.pipeline import build_document


class TestSharedDocument(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = build_document()
        cls.payload = document_payload(cls.document)

    def test_snippet_blocks_match_processed_records(self):
        records = {
            snippet.id: snippet.included_in_pdf
            for snippet in self.document.snippets
        }
        blocks = {
            block["id"]: block["includedInPdf"]
            for block in self.document.blocks
            if block["type"] == "snippet"
        }
        self.assertEqual(blocks, records)

    def test_web_language_comes_from_shared_processing(self):
        web_snippets = {
            snippet["id"]: snippet for snippet in self.payload["snippets"]
        }
        records = {snippet.id: snippet for snippet in self.document.snippets}
        for snippet_id, record in records.items():
            with self.subTest(snippet_id=snippet_id):
                self.assertEqual(
                    web_snippets[snippet_id]["language"],
                    record.processed.syntax_lang,
                )

        self.assertEqual(web_snippets["contest/template.cpp"]["language"], "cpp")
        self.assertEqual(web_snippets["contest/.bashrc"]["language"], "bash")
        self.assertEqual(web_snippets["contest/.vimrc"]["language"], "plaintext")
        self.assertEqual(web_snippets["contest/hash.sh"]["language"], "bash")

    def test_web_keeps_diagrams_and_omits_layout_commands(self):
        records = {s["id"]: s for s in self.payload["snippets"]}
        self.assertEqual(records["geometry/ConvexHull.h"]["figure"], "ConvexHull")
        prose = [b for b in self.payload["document"] if b["type"] == "prose"]
        self.assertIn("sphericalCoordinates", [b.get("figure") for b in prose])
        for block in prose:
            self.assertNotIn(r"\myneedspace", block["latex"])

    def test_usage_preserves_relative_indentation(self):
        records = {s.id: s.processed for s in self.document.snippets}
        snippets = {s["id"]: s for s in self.payload["snippets"]}
        for name in ("geometry/SegmentIntersection.h", "geometry/lineIntersection.h"):
            self.assertIn("\n  cout", snippets[name]["usage"])
            self.assertIn(r"\ \ cout", listing_tex(records[name]))

    def test_listing_checksums_vary_with_source(self):
        records = {s.id: s.processed for s in self.document.snippets}
        self.assertNotEqual(
            records["contest/Input.h"].hash_prefix,
            records["contest/Output.h"].hash_prefix,
        )

    def test_pdf_adapter_uses_same_processed_snippet(self):
        record = next(
            snippet
            for snippet in self.document.snippets
            if snippet.id == "contest/template.cpp"
        )
        tex = listing_tex(record.processed)
        self.assertIn("language=C++", tex)
        self.assertIn(record.processed.code, tex)


if __name__ == "__main__":
    unittest.main()
