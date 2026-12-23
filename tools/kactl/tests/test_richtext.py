"""Shared markup must have the same meaning in print, on screen and in search."""

from __future__ import annotations

import unittest
from pathlib import Path

from tools.kactl.emit_json import rich_json
from tools.kactl.emit_tex import code_tex, rich_tex
from tools.kactl.richtext import Break, Items, Span, Style, Table, parse, plain_text


class TestRichText(unittest.TestCase):
    def test_code_is_literal_even_inside_emphasis(self):
        text = r"**Use `~x & v[i]--` with $a_i$.**"
        nodes = parse(text)
        self.assertEqual(nodes, [Style("strong", [
            "Use ", Span("code", "~x & v[i]--"), " with ", Span("math", "a_i"), ".",
        ])])
        self.assertEqual(rich_json(nodes)[0]["children"][1], {"kind": "code", "text": "~x & v[i]--"})
        self.assertEqual(rich_tex(nodes), r"\textbf{Use \texttt{\codetilde{}x \& v[i]-{}-} with $a_i$.}")
        self.assertEqual(plain_text(nodes), "Use ~x & v[i]-- with a_i.")

    def test_legacy_inline_code_and_readable_text(self):
        nodes = parse(r"\emph{Run \texttt{a\_b()} or \verb|x & y|} -- 10\%")
        self.assertEqual(plain_text(nodes), "Run a_b() or x & y – 10%")
        self.assertEqual(parse(r"\texttt{int x{};}"), [Span("code", "int x{};")])
        self.assertEqual(rich_tex(parse(r"\scriptsize{value} next")), r"{\scriptsize value} next")

    def test_code_punctuation_and_indentation(self):
        self.assertEqual(
            code_tex("if (x < y && a_b) {\n  [x] ~^#$%\\--\n}"),
            r"""\texttt{if (x < y \&\& a\_b) \char123{}\\{}
\ \ [x] \codetilde{}\caret{}\#\$\%\char92{}-{}-\\{}
\char125{}}""",
        )

    def test_explicit_formulas_remain_intact(self):
        for source in [r"$O(n)+O(k)$", r"$f(\$x)$", r"$A_{i,j} = \texttt{a\_b}$"]:
            with self.subTest(source=source):
                self.assertEqual(rich_tex(parse(source, complexity=True)), source)
        self.assertEqual(parse("$$O(n)$$", complexity=True), [Span("display", "O(n)")])
        self.assertEqual(parse(r"$x\\$"), [Span("math", "x\\\\")])
        self.assertEqual(parse("O(n)"), ["O(n)"])

    def test_single_complexities_with_nested_parentheses(self):
        nodes = parse(r"O(\log(n+1)) or $O(f(k))$", complexity=True)
        self.assertEqual(nodes, [Span("complexity", r"\log(n+1)"), " or ", Span("complexity", "f(k)")])
        self.assertEqual(rich_tex(nodes), r"\bigo{\log(n+1)} or \bigo{f(k)}")
        self.assertEqual(rich_json(nodes)[2], {"kind": "math", "text": "O(f(k))"})

    def test_blocks_keep_internal_delimiters(self):
        formula = r"\begin{align*}x &= 2 \\ y &= 3\end{align*}"
        source = ("Start.\n\n" + formula + r"""
            \begin{tabular}{l|c}
            `A & B` & \textbf{Value} \\ \hline
            \verb|c & d| & $\begin{matrix}a & b \\ c & d\end{matrix}$ \\
            \end{tabular}
            \begin{itemize}[noitemsep]
            \item First \item Second \end{itemize}""")
        nodes = parse(source, chapter=True)
        self.assertIn(Span("display", formula), nodes)
        self.assertIn(Items([["First"], ["Second"]], True), nodes)
        table = next(n for n in nodes if isinstance(n, Table))
        self.assertEqual([len(row) for row in table.rows], [2, 2])
        self.assertEqual(table.rows[0][0], [Span("code", "A & B")])
        self.assertIn(r"\begin{matrix}a & b", rich_tex(nodes))
        self.assertEqual([n if isinstance(n, str) else n["kind"] for n in rich_json(nodes)],
                         ["Start.", "display", "table", "list"])

    def test_paragraphs_and_line_breaks(self):
        nodes = parse("First\nline.\n\nNext" + r"\\line.")
        self.assertEqual(nodes, ["First line.", Break("paragraph"), "Next", Break("break"), "line."])
        self.assertEqual(plain_text(nodes), "First line. Next line.")
        self.assertEqual(rich_json(nodes)[1], {"kind": "paragraph"})

    def test_source_locations_and_unbalanced_markup(self):
        for source, message in [
            ("$x", "expected closing"),
            (r"\textbf{value", "expected"),
            (r"\unknown{thing}", "unsupported markup"),
            (r"O(2 * (n+1)", "expected closing"),
            (r"\begin{tabular}{lr}x\end{tabular}", "table row 1: expected 2 cells, got 1"),
            (r"\begin{tabular}{c}x \\ y & z\end{tabular}", "table row 2: expected 1 cells, got 2"),
            (r"\begin{tabular}{p{1cm}}x\end{tabular}", "unsupported table columns"),
            (r"\begin{itemize}foo\end{itemize}", "expected an item"),
        ]:
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, r"chapter.tex:7: " + message):
                parse("\n  Good.\n" + source, chapter=True, complexity=True, path=Path("chapter.tex"), start_line=5)
