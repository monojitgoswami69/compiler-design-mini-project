"""
test_lexer.py - Highly Competitive, Pressure-Testing Test Suite
Covers 20 edge cases, adversarial inputs, maximal munch ambiguities,
error diagnostics, and high-volume performance stress testing.
"""

import unittest
import time
from lexer import Lexer, TokenType


class TestLexerCompetitive(unittest.TestCase):

    def test_01_empty_and_whitespace_only(self):
        """Survives empty source code and whitespace-only files."""
        for code in ["", "   ", "\t\t\n\r\n   \n"]:
            lexer = Lexer(code)
            tokens, errors = lexer.tokenize()
            self.assertEqual(len(tokens), 0)
            self.assertEqual(len(errors), 0)

    def test_02_crlf_and_lf_position_tracking(self):
        """Ensures accurate (line, column) tracking across CRLF (Windows) and LF (Unix)."""
        code = "int a = 1;\r\nfloat b = 2.0;\nchar c = 'x';"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self.assertEqual(len(errors), 0)

        # 'int' is line 1, col 1
        self.assertEqual(tokens[0].line, 1)
        self.assertEqual(tokens[0].column, 1)

        # 'float' is line 2, col 1
        float_tok = next(t for t in tokens if t.lexeme == "float")
        self.assertEqual(float_tok.line, 2)
        self.assertEqual(float_tok.column, 1)

        # 'char' is line 3, col 1
        char_tok = next(t for t in tokens if t.lexeme == "char")
        self.assertEqual(char_tok.line, 3)
        self.assertEqual(char_tok.column, 1)

    def test_03_maximal_munch_ambiguous_operators(self):
        """Maximal Munch: a+++b must be [a, ++, +, b], not a + ++ b or error."""
        code = "a+++b; a---b;"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self.assertEqual(len(errors), 0)

        lexemes = [t.lexeme for t in tokens]
        expected = ["a", "++", "+", "b", ";", "a", "--", "-", "b", ";"]
        self.assertEqual(lexemes, expected)

    def test_04_compound_assignment_and_shifts(self):
        """Correctly classifies multi-char bitwise and compound assignment operators."""
        code = "<<= >>= &= ^= |= += -= *= /= %= << >> == != <= >= ->"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self.assertEqual(len(errors), 0)
        self.assertEqual(len(tokens), 17)
        for t in tokens:
            self.assertEqual(t.token_type, TokenType.OPERATOR)

    def test_05_floating_point_varieties(self):
        """Scans standard, leading dot (.5), trailing dot (10.), and scientific notation."""
        code = "3.14159 .5 10. 1.25e-4 2.0E+3 1e6 0.0"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self.assertEqual(len(errors), 0)
        self.assertEqual(len(tokens), 7)
        for t in tokens:
            self.assertEqual(t.token_type, TokenType.CONSTANT)
            self.assertEqual(t.sub_type, "FLOAT")

    def test_06_member_access_disambiguation(self):
        """Distinguishes dot member access (obj.field) from float literals (.5)."""
        code = "user.id = ptr->value + obj.5;"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self.assertEqual(len(errors), 0)

        lexemes = [t.lexeme for t in tokens]
        self.assertIn(".", lexemes)
        self.assertIn("->", lexemes)
        self.assertIn(".5", lexemes)

        dot_token = next(t for t in tokens if t.lexeme == ".")
        self.assertEqual(dot_token.token_type, TokenType.OPERATOR)
        float_token = next(t for t in tokens if t.lexeme == ".5")
        self.assertEqual(float_token.token_type, TokenType.CONSTANT)

    def test_07_hexadecimal_and_octal_constants(self):
        """Scans hex (0x/0X) and octal constants correctly."""
        code = "0x0 0xFF 0X1A2B 0755 010"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self.assertEqual(len(errors), 0)
        self.assertEqual(len(tokens), 5)

        self.assertEqual(tokens[0].sub_type, "INTEGER (HEX)")
        self.assertEqual(tokens[1].sub_type, "INTEGER (HEX)")
        self.assertEqual(tokens[2].sub_type, "INTEGER (HEX)")
        self.assertEqual(tokens[3].sub_type, "INTEGER (OCTAL)")
        self.assertEqual(tokens[4].sub_type, "INTEGER (OCTAL)")

    def test_08_integer_and_float_suffixes(self):
        """Recognizes valid C integer/float suffixes (u, l, ll, ull, f, etc.)."""
        code = "100u 200L 300ULL 400ull 3.14f 2.718L"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self.assertEqual(len(errors), 0)
        self.assertEqual(len(tokens), 6)

        for i in range(4):
            self.assertEqual(tokens[i].sub_type, "INTEGER")
        for i in range(4, 6):
            self.assertEqual(tokens[i].sub_type, "FLOAT")

    def test_09_string_literals_with_complex_escapes(self):
        """Handles empty strings, quotes inside quotes, and escaped backslashes."""
        code = '"" "Hello" "Escape \\"quote\\" and \\\\backslash" "Line1\\nLine2\\tTab"'
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self.assertEqual(len(errors), 0)
        self.assertEqual(len(tokens), 4)
        for t in tokens:
            self.assertEqual(t.token_type, TokenType.CONSTANT)
            self.assertEqual(t.sub_type, "STRING")

    def test_10_character_literals_and_escapes(self):
        """Handles standard and escaped character constants."""
        code = "'a' 'Z' '\\n' '\\t' '\\\\' '\\'' '\\0'"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self.assertEqual(len(errors), 0)
        self.assertEqual(len(tokens), 7)
        for t in tokens:
            self.assertEqual(t.token_type, TokenType.CONSTANT)
            self.assertEqual(t.sub_type, "CHAR")

    def test_11_inline_and_multiline_comments(self):
        """Comments embedded directly inside expressions without spaces."""
        code = "int result = a/*first comment*/+/*second comment*/b;"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self.assertEqual(len(errors), 0)

        lexemes = [t.lexeme for t in tokens]
        self.assertEqual(lexemes, ["int", "result", "=", "a", "+", "b", ";"])

    def test_12_preprocessor_formatting(self):
        """Handles preprocessor directives with arbitrary spacing."""
        code = "#   include   <stdio.h>\n#  define   MAX   1024\n#pragma once"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self.assertEqual(len(errors), 0)

        lexemes = [t.lexeme for t in tokens]
        self.assertIn("#include", lexemes)
        self.assertIn("<stdio.h>", lexemes)
        self.assertIn("#define", lexemes)
        self.assertIn("#pragma", lexemes)

    def test_13_variadic_ellipsis_and_ternary(self):
        """Recognizes ellipsis operator (...) and ternary operators."""
        code = "void log_msg(const char *fmt, ...); int val = x ? y : z;"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        self.assertEqual(len(errors), 0)

        ellipsis_tok = next(t for t in tokens if t.lexeme == "...")
        self.assertEqual(ellipsis_tok.token_type, TokenType.OPERATOR)
        self.assertEqual(ellipsis_tok.sub_type, "ELLIPSIS")

        self.assertIn("?", [t.lexeme for t in tokens])
        self.assertIn(":", [t.lexeme for t in tokens])

    def test_14_error_malformed_identifier_starting_with_digit(self):
        """Detects invalid tokens where identifiers begin with digits."""
        code = "int 123total = 50; int 99bottles; int 0xZZ;"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()

        self.assertEqual(len(errors), 3)
        self.assertIn("123total", [e.lexeme for e in errors])
        self.assertIn("99bottles", [e.lexeme for e in errors])

    def test_15_error_multiple_decimal_points(self):
        """Detects numbers with multiple decimal points (e.g. 3.14.15)."""
        code = "float f = 3.14.15.9;"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0].lexeme, "3.14.15.9")
        self.assertIn("multiple decimal points", errors[0].message)

    def test_16_error_incomplete_exponents(self):
        """Detects floating point constants missing exponent digits."""
        code = "double a = 1.5e; double b = 2.0e+;"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()

        self.assertEqual(len(errors), 2)
        for err in errors:
            self.assertIn("missing exponent digits", err.message)

    def test_17_error_unclosed_string_at_newline_and_eof(self):
        """Catches unterminated strings at newline boundaries and at EOF."""
        code = 'char *s1 = "Line unclosed\nchar *s2 = "EOF unclosed'
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()

        self.assertEqual(len(errors), 2)
        for err in errors:
            self.assertIn("Unterminated string literal", err.message)

    def test_18_error_empty_and_multichar_char_constants(self):
        """Catches empty character constant '' and non-portable multichar 'abcd'."""
        code = "char c1 = ''; char c2 = 'abcd';"
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()

        self.assertEqual(len(errors), 2)
        messages = [e.message for e in errors]
        self.assertTrue(any("Empty character constant" in m for m in messages))
        self.assertTrue(any("Multi-character constant" in m for m in messages))

    def test_19_error_unterminated_multiline_comment(self):
        """Catches multi-line comments that do not close before EOF."""
        code = "int x = 10; /* Unclosed comment reaching end of file..."
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()

        self.assertEqual(len(errors), 1)
        self.assertIn("Unterminated multi-line comment", errors[0].message)
        self.assertEqual(errors[0].line, 1)

    def test_20_high_volume_stress_test(self):
        """High-volume pressure test: scans 10,000+ tokens in milliseconds without recursion errors."""
        statement = "for (int i = 0; i < 100; ++i) { sum += i * 2; }\n"
        repetitions = 500  # 500 repetitions * 21 tokens = 10,500 tokens
        code = statement * repetitions

        start_time = time.time()
        lexer = Lexer(code)
        tokens, errors = lexer.tokenize()
        elapsed_time = time.time() - start_time

        self.assertEqual(len(errors), 0)
        self.assertEqual(len(tokens), 22 * repetitions)
        self.assertLess(elapsed_time, 1.5, f"Lexer was too slow: took {elapsed_time:.3f}s")


if __name__ == "__main__":
    unittest.main()
