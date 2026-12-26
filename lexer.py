"""
lexer.py - Highly Optimized, Production-Grade Lexical Analyzer for C-like Languages
Course Outcome: CO2 (Compiler Design)

Architectural Highlights:
1. Two-Pointer Scanning Model:
   - `lexeme_begin`: Marks the start of the current token.
   - `forward`: Scans ahead character-by-character to discover boundaries and transitions.
   - Token extraction: Direct buffer slice `source[lexeme_begin:forward]`.

2. Performance & Robustness Optimizations:
   - O(1) First-character dispatch table for operators and delimiters (Trie/prefix-based).
   - Pre-computed frozensets for fast ASCII and character class membership tests.
   - Normalized handling of CRLF, LF, and CR line breaks for precise (line, col) tracking.
   - Full support for C numeric literals: Decimal, Hexadecimal (0x/0X), Octal (0...),
     Floats with leading/trailing dots (.5, 10.), Scientific notation (1.25e-2),
     and Standard C Integer/Float suffixes (u, l, ll, ull, f, etc.).
   - Robust lexical recovery: Malformed tokens are reported with exact diagnostics
     without corrupting downstream token streams.
"""

from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Tuple, Set, Dict


class TokenType(Enum):
    KEYWORD = "KEYWORD"
    IDENTIFIER = "IDENTIFIER"
    CONSTANT = "CONSTANT"
    OPERATOR = "OPERATOR"
    DELIMITER = "DELIMITER"
    PREPROCESSOR = "PREPROCESSOR"
    INVALID = "INVALID"


@dataclass
class Token:
    index: int
    lexeme: str
    token_type: TokenType
    sub_type: str
    line: int
    column: int
    error_message: Optional[str] = None

    def display_type(self) -> str:
        """Category representation for display (KEYWORD, IDENTIFIER, CONSTANT, OPERATOR, DELIMITER)."""
        if self.token_type == TokenType.INVALID:
            return "INVALID TOKEN"
        return self.token_type.value


@dataclass
class LexicalError:
    line: int
    column: int
    lexeme: str
    message: str


class Lexer:
    # Standard C Keywords (ISO C99 / C11 + boolean primitives)
    KEYWORDS: Set[str] = {
        "auto", "break", "case", "char", "const", "continue", "default", "do",
        "double", "else", "enum", "extern", "float", "for", "goto", "if",
        "int", "long", "register", "return", "short", "signed", "sizeof", "static",
        "struct", "switch", "typedef", "union", "unsigned", "void", "volatile",
        "while", "bool", "true", "false", "inline", "restrict"
    }

    # Delimiters / Punctuators
    DELIMITERS: Dict[str, str] = {
        ";": "SEMICOLON",
        ",": "COMMA",
        "(": "LPAREN",
        ")": "RPAREN",
        "{": "LBRACE",
        "}": "RBRACE",
        "[": "LBRACKET",
        "]": "RBRACKET",
        ":": "COLON",
        "?": "QUESTION",
    }

    # Multi-character and single-character operators
    # Organized by first character for O(1) prefix lookup (longest match first)
    OPERATORS_BY_FIRST_CHAR: Dict[str, List[Tuple[str, str]]] = {
        "+": [("++", "INCREMENT"), ("+=", "ADD_ASSIGN"), ("+", "ADD")],
        "-": [("->", "ARROW_MEMBER_ACCESS"), ("--", "DECREMENT"), ("-=", "SUB_ASSIGN"), ("-", "SUBTRACT")],
        "*": [("*=", "MUL_ASSIGN"), ("*", "MULTIPLY")],
        "/": [("/=", "DIV_ASSIGN"), ("/", "DIVIDE")],
        "%": [("%=", "MOD_ASSIGN"), ("%", "MODULO")],
        "=": [("==", "EQUAL"), ("=", "ASSIGN")],
        "!": [("!=", "NOT_EQUAL"), ("!", "LOGICAL_NOT")],
        "<": [("<<=", "BITWISE_LEFT_SHIFT_ASSIGN"), ("<<", "BITWISE_LEFT_SHIFT"), ("<=", "LESS_EQUAL"), ("<", "LESS_THAN")],
        ">": [(">>=", "BITWISE_RIGHT_SHIFT_ASSIGN"), (">>", "BITWISE_RIGHT_SHIFT"), (">=", "GREATER_EQUAL"), (">", "GREATER_THAN")],
        "&": [("&&", "LOGICAL_AND"), ("&=", "BITWISE_AND_ASSIGN"), ("&", "BITWISE_AND_OR_ADDRESS")],
        "|": [("||", "LOGICAL_OR"), ("|=", "BITWISE_OR_ASSIGN"), ("|", "BITWISE_OR")],
        "^": [("^=", "BITWISE_XOR_ASSIGN"), ("^", "BITWISE_XOR")],
        "~": [("~", "BITWISE_NOT")],
        ".": [("...", "ELLIPSIS"), (".", "DOT_MEMBER_ACCESS")],
    }

    # Pre-computed fast lookup sets (avoiding repeated string method call overheads)
    ASCII_LETTERS_UNDERSCORE = frozenset(
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_"
    )
    ASCII_ALNUM_UNDERSCORE = frozenset(
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"
    )
    DIGITS = frozenset("0123456789")
    HEX_DIGITS = frozenset("0123456789abcdefABCDEF")
    WHITESPACE = frozenset(" \t\r\n")

    FLOAT_SUFFIXES = frozenset({"f", "l", "F", "L"})
    INT_SUFFIXES = frozenset({
        "u", "l", "ul", "lu", "ll", "ull", "llu",
        "U", "L", "UL", "LU", "LL", "ULL", "LLU"
    })

    def __init__(self, source_code: str, source_name: str = "<source>"):
        self.source = source_code
        self.source_name = source_name
        self.length = len(source_code)

        # ----------------- Two-Pointer Model ----------------- #
        # lexeme_begin: marks start index of current lexeme
        # forward: scans ahead to discover token boundaries
        self.lexeme_begin = 0
        self.forward = 0

        # Exact coordinate tracking (1-based)
        self.line = 1
        self.column = 1
        self.token_start_line = 1
        self.token_start_column = 1

        self.tokens: List[Token] = []
        self.errors: List[LexicalError] = []
        self._token_counter = 0

    # ---------------- Pointer Movement & Navigation ---------------- #

    def _is_at_end(self) -> bool:
        return self.forward >= self.length

    def _peek(self, offset: int = 0) -> str:
        idx = self.forward + offset
        if idx >= self.length:
            return ""
        return self.source[idx]

    def _advance(self) -> str:
        """Advances forward pointer by 1 character, tracking CRLF / LF line numbers."""
        if self._is_at_end():
            return ""
        ch = self.source[self.forward]
        self.forward += 1

        if ch == "\r":
            # Handle Windows CRLF: peek ahead and consume \n if present
            if not self._is_at_end() and self.source[self.forward] == "\n":
                self.forward += 1
            self.line += 1
            self.column = 1
        elif ch == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    def _sync_lexeme_begin(self) -> None:
        """Synchronizes lexeme_begin with forward pointer."""
        self.lexeme_begin = self.forward
        self.token_start_line = self.line
        self.token_start_column = self.column

    def _extract_lexeme(self) -> str:
        """Extracts the slice of source code between [lexeme_begin, forward)."""
        return self.source[self.lexeme_begin:self.forward]

    def _add_token(
        self,
        token_type: TokenType,
        sub_type: str,
        lexeme: Optional[str] = None,
        error_message: Optional[str] = None,
    ) -> Token:
        """Records token from source[lexeme_begin:forward], then updates lexeme_begin."""
        if lexeme is None:
            lexeme = self._extract_lexeme()

        self._token_counter += 1
        token = Token(
            index=self._token_counter,
            lexeme=lexeme,
            token_type=token_type,
            sub_type=sub_type,
            line=self.token_start_line,
            column=self.token_start_column,
            error_message=error_message,
        )
        self.tokens.append(token)
        self._sync_lexeme_begin()
        return token

    def _add_error(self, message: str, lexeme: Optional[str] = None) -> None:
        """Records lexical diagnostic error and marks invalid token in the token stream."""
        if lexeme is None:
            lexeme = self._extract_lexeme()

        err = LexicalError(
            line=self.token_start_line,
            column=self.token_start_column,
            lexeme=lexeme,
            message=message,
        )
        self.errors.append(err)
        self._add_token(
            token_type=TokenType.INVALID,
            sub_type="ERROR",
            lexeme=lexeme,
            error_message=message,
        )

    # ---------------- Tokenization Engine ---------------- #

    def tokenize(self) -> Tuple[List[Token], List[LexicalError]]:
        """
        Main scanner loop: Executes two-pointer lexical analysis.
        Returns:
            Tuple[List[Token], List[LexicalError]]: Scanned tokens and detected diagnostics.
        """
        while not self._is_at_end():
            self._sync_lexeme_begin()
            ch = self._peek()

            # 1. Whitespace handling
            if ch in self.WHITESPACE:
                self._advance()
                self._sync_lexeme_begin()
                continue

            # 2. Comments handling (Single line // and Multi line /* ... */)
            if ch == "/":
                next_ch = self._peek(1)
                if next_ch == "/":
                    # Single-line comment: advance forward until newline or EOF
                    self._advance()  # '/'
                    self._advance()  # '/'
                    while not self._is_at_end() and self._peek() not in ("\n", "\r"):
                        self._advance()
                    self._sync_lexeme_begin()
                    continue
                elif next_ch == "*":
                    # Multi-line comment: advance forward until closing */
                    self._advance()  # '/'
                    self._advance()  # '*'
                    comment_closed = False
                    while not self._is_at_end():
                        if self._peek() == "*" and self._peek(1) == "/":
                            self._advance()  # '*'
                            self._advance()  # '/'
                            comment_closed = True
                            break
                        self._advance()

                    if not comment_closed:
                        self._add_error(
                            f"Unterminated multi-line comment starting at line {self.token_start_line}, col {self.token_start_column}",
                            lexeme="/*",
                        )
                    else:
                        self._sync_lexeme_begin()
                    continue

            # 3. Preprocessor Directives (#include, #define, #pragma, etc.)
            if ch == "#":
                self._scan_preprocessor()
                continue

            # 4. String Literals ("...")
            if ch == '"':
                self._scan_string()
                continue

            # 5. Character Constants ('c', '\n')
            if ch == "'":
                self._scan_char()
                continue

            # 6. Numeric Constants:
            # - Starts with digit: 123, 0x1A, 3.14, 10.
            # - Starts with decimal point followed by digit: .5, .123
            if ch in self.DIGITS or (ch == "." and self._peek(1) in self.DIGITS):
                self._scan_number()
                continue

            # 7. Identifiers and Keywords (starts with [a-zA-Z_])
            if ch in self.ASCII_LETTERS_UNDERSCORE:
                self._scan_identifier_or_keyword()
                continue

            # 8. Fast Operator Dispatch (O(1) prefix lookup)
            if ch in self.OPERATORS_BY_FIRST_CHAR:
                if self._scan_operator():
                    continue

            # 9. Delimiters
            if ch in self.DELIMITERS:
                self._advance()
                delim = self._extract_lexeme()
                self._add_token(
                    token_type=TokenType.DELIMITER,
                    sub_type=self.DELIMITERS[delim],
                )
                continue

            # 10. Stray / Unrecognized Character
            bad_ch = self._advance()
            self._add_error(
                f"Unrecognized character '{bad_ch}' (ASCII: {ord(bad_ch)})"
            )

        return self.tokens, self.errors

    def _scan_preprocessor(self) -> None:
        """Scans preprocessor directives like #include <stdio.h> or #define MAX 100."""
        self._advance()  # '#'

        # Skip horizontal whitespace between '#' and directive name
        while not self._is_at_end() and self._peek() in (" ", "\t"):
            self._advance()

        # Read directive keyword
        d_name_start = self.forward
        while not self._is_at_end() and self._peek() in self.ASCII_ALNUM_UNDERSCORE:
            self._advance()

        d_name = self.source[d_name_start:self.forward]
        if not d_name:
            self._add_error(
                "Stray '#' preprocessor token without directive name",
                lexeme="#",
            )
            return

        self._add_token(
            token_type=TokenType.PREPROCESSOR,
            sub_type="DIRECTIVE",
            lexeme=f"#{d_name}",
        )

        # For #include directives, handle header <...> or "..." immediately following
        if d_name == "include":
            while not self._is_at_end() and self._peek() in (" ", "\t"):
                self._advance()
            self._sync_lexeme_begin()

            if self._peek() == "<":
                self._advance()  # '<'
                while not self._is_at_end() and self._peek() not in (">", "\n", "\r"):
                    self._advance()
                if self._peek() == ">":
                    self._advance()  # '>'
                    self._add_token(
                        token_type=TokenType.CONSTANT,
                        sub_type="HEADER_NAME",
                    )
                else:
                    self._add_error(
                        "Unterminated header name: missing closing '>'",
                    )

    def _scan_string(self) -> None:
        """Advances forward pointer through string literal until closing '\"' or newline/EOF."""
        self._advance()  # opening '"'
        terminated = False

        while not self._is_at_end():
            ch = self._peek()
            if ch in ("\n", "\r"):
                # Raw newline inside string is invalid in C
                break
            if ch == "\\":
                self._advance()  # '\'
                if not self._is_at_end():
                    self._advance()  # escaped char
                continue
            if ch == '"':
                self._advance()  # closing '"'
                terminated = True
                break
            self._advance()

        if terminated:
            self._add_token(
                token_type=TokenType.CONSTANT,
                sub_type="STRING",
            )
        else:
            self._add_error(
                "Unterminated string literal: missing closing double-quote '\"'",
            )

    def _scan_char(self) -> None:
        """Advances forward pointer through character literal until closing single-quote."""
        self._advance()  # opening '\''
        terminated = False

        while not self._is_at_end():
            ch = self._peek()
            if ch in ("\n", "\r"):
                break
            if ch == "\\":
                self._advance()  # '\'
                if not self._is_at_end():
                    self._advance()  # escaped char
                continue
            if ch == "'":
                self._advance()  # closing '\''
                terminated = True
                break
            self._advance()

        if not terminated:
            self._add_error(
                "Unterminated character constant: missing closing single-quote '\''",
            )
            return

        lexeme = self._extract_lexeme()
        inner = lexeme[1:-1]
        if len(inner) == 0:
            self._add_error("Empty character constant")
        elif len(inner) == 1 or (inner.startswith("\\") and len(inner) in (2, 3, 4)):
            self._add_token(
                token_type=TokenType.CONSTANT,
                sub_type="CHAR",
            )
        else:
            self._add_error(
                f"Multi-character constant '{lexeme}' is invalid or non-portable in C"
            )

    def _scan_number(self) -> None:
        """
        Advances forward pointer through integer, hex, octal, or float constants.
        Detects lexical anomalies:
        - Numbers immediately followed by identifier chars (e.g. 123total)
        - Numbers with multiple decimal points (e.g. 3.14.15)
        - Hexadecimal numbers missing hex digits (e.g. 0x) or with invalid digits
        - Floats with empty exponents (e.g. 1.5e)
        """
        # 1. Hexadecimal constant: 0x... or 0X...
        if self._peek() == "0" and self._peek(1) in ("x", "X"):
            self._advance()  # '0'
            self._advance()  # 'x' / 'X'
            has_hex_digits = False

            while not self._is_at_end() and self._peek() in self.ASCII_ALNUM_UNDERSCORE:
                ch = self._peek()
                if ch in self.HEX_DIGITS:
                    has_hex_digits = True
                    self._advance()
                elif ch.lower() in ("u", "l"):
                    self._advance()  # integer suffix
                else:
                    # Invalid hex digit
                    while not self._is_at_end() and self._peek() in self.ASCII_ALNUM_UNDERSCORE:
                        self._advance()
                    lexeme = self._extract_lexeme()
                    self._add_error(
                        f"Malformed hexadecimal constant '{lexeme}': invalid hex digit"
                    )
                    return

            lexeme = self._extract_lexeme()
            if not has_hex_digits:
                self._add_error(
                    f"Malformed hexadecimal constant '{lexeme}': expected at least one hex digit"
                )
                return

            self._add_token(
                token_type=TokenType.CONSTANT,
                sub_type="INTEGER (HEX)",
            )
            return

        # 2. Decimal or Floating-Point constant
        is_float = False
        dot_count = 0

        while not self._is_at_end():
            ch = self._peek()
            if ch in self.DIGITS:
                self._advance()
            elif ch == ".":
                dot_count += 1
                if dot_count == 1:
                    is_float = True
                self._advance()
            else:
                break

        # Check scientific notation (e or E)
        if not self._is_at_end() and self._peek().lower() == "e":
            is_float = True
            self._advance()  # 'e' / 'E'
            if not self._is_at_end() and self._peek() in ("+", "-"):
                self._advance()
            has_exp_digits = False
            while not self._is_at_end() and self._peek() in self.DIGITS:
                has_exp_digits = True
                self._advance()
            if not has_exp_digits:
                while not self._is_at_end() and self._peek() in self.ASCII_ALNUM_UNDERSCORE:
                    self._advance()
                lexeme = self._extract_lexeme()
                self._add_error(
                    f"Malformed floating-point constant '{lexeme}': missing exponent digits"
                )
                return

        # Check for multiple decimal points error
        if dot_count > 1:
            while not self._is_at_end() and (self._peek() in self.ASCII_ALNUM_UNDERSCORE or self._peek() == "."):
                self._advance()
            lexeme = self._extract_lexeme()
            self._add_error(
                f"Malformed numeric constant '{lexeme}': contains multiple decimal points"
            )
            return

        # Check trailing suffix characters
        suffix_start = self.forward
        while not self._is_at_end() and self._peek() in self.ASCII_ALNUM_UNDERSCORE:
            self._advance()

        suffix = self.source[suffix_start:self.forward]
        lexeme = self._extract_lexeme()

        if suffix:
            if is_float and suffix in self.FLOAT_SUFFIXES:
                pass
            elif not is_float and suffix in self.INT_SUFFIXES:
                pass
            else:
                self._add_error(
                    f"Invalid token '{lexeme}': identifiers cannot begin with a number (malformed literal)"
                )
                return

        sub = (
            "FLOAT"
            if is_float
            else (
                "INTEGER (OCTAL)"
                if lexeme.startswith("0") and len(lexeme) > 1 and lexeme.isdigit()
                else "INTEGER"
            )
        )
        self._add_token(
            token_type=TokenType.CONSTANT,
            sub_type=sub,
        )

    def _scan_identifier_or_keyword(self) -> None:
        """Advances forward pointer across identifier characters [a-zA-Z0-9_]."""
        while not self._is_at_end() and self._peek() in self.ASCII_ALNUM_UNDERSCORE:
            self._advance()

        lexeme = self._extract_lexeme()
        if lexeme in self.KEYWORDS:
            self._add_token(
                token_type=TokenType.KEYWORD,
                sub_type="RESERVED_KEYWORD",
            )
        else:
            self._add_token(
                token_type=TokenType.IDENTIFIER,
                sub_type="USER_DEFINED",
            )

    def _scan_operator(self) -> bool:
        """
        Matches operators using fast first-character prefix table and Maximal Munch.
        """
        first_ch = self._peek()
        candidates = self.OPERATORS_BY_FIRST_CHAR.get(first_ch)
        if not candidates:
            return False

        # Candidates are pre-sorted by descending length
        for op_str, op_type in candidates:
            op_len = len(op_str)
            if self.source[self.forward: self.forward + op_len] == op_str:
                # Disambiguate '.' when followed by a digit (it is a float, not member access)
                if op_str == "." and self._peek(1) in self.DIGITS:
                    return False

                for _ in range(op_len):
                    self._advance()

                self._add_token(
                    token_type=TokenType.OPERATOR,
                    sub_type=op_type,
                )
                return True

        return False
