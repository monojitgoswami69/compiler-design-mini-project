# Mini Lexical Analyzer for a C-like Language

- **Project ID**: 1
- **Course Outcome**: CO2 (Compiler Design)
- **Objective**: Develop a high-performance, robust lexical analyzer that identifies tokens from a given source program, classifies them into standard token categories, tracks their source positions, counts total tokens, and detects lexical errors with descriptive diagnostics.
- **Implementation Language**: Python 3 (Pure standard library — **zero** external dependencies or virtual environment setups required).

---

## 🚀 Key Architectural Optimizations

| Optimization | Description |
| :--- | :--- |
| **Two-Pointer Model** | Strict textbook implementation of `lexeme_begin` and `forward` pointers with slice-based token extraction (`source[lexeme_begin:forward]`). |
| **$O(1)$ Operator Prefix Table** | Trie/prefix-based first-character dispatch table (`OPERATORS_BY_FIRST_CHAR`) eliminating brute-force scanning. |
| **Maximal Munch Principle** | Disambiguates greedy operator sequences (e.g., `a+++b` correctly parses into `a`, `++`, `+`, `b`). |
| **Pre-computed Fast Sets** | Frozenset lookups for ASCII character classes (`DIGITS`, `HEX_DIGITS`, `ASCII_LETTERS_UNDERSCORE`), avoiding runtime function overhead. |
| **Cross-Platform CRLF/LF** | Normalized handling of Windows (`\r\n`), Unix (`\n`), and old Mac (`\r`) line breaks ensuring exact (Line, Column) positions. |
| **Robust Lexical Recovery** | Diagnostic errors are isolated; the forward pointer cleanly recovers to tokenize subsequent valid code. |
| **Full C Literal Support** | Decimals, Hexadecimals (`0x...`), Octals (`0...`), Floats with leading/trailing dots (`.5`, `10.`), Scientific notation (`1.25e-4`), and Standard C suffixes (`ULL`, `f`, `L`). |

---

## 📂 Project Directory Structure

```text
compiler-design-mini-project/
├── analyze.py                         # CLI entry point script
├── lexer.py                           # Core optimized Lexical Analyzer engine
├── README.md                          # Project documentation and user manual
├── samples/                           # 10+ Diverse Test Programs
│   ├── 01_control_flow.c              # If-else ladders, switch-case, nested loops, break, continue
│   ├── 02_data_structures.c           # Structs, unions, typedefs, enums, . and -> operators
│   ├── 03_pointers_and_arrays.c       # Multidimensional arrays, double pointers, pointer arithmetic
│   ├── 04_bitwise_and_operators.c     # Bitwise shifts, compound assignments, ternary operator
│   ├── 05_constants_and_literals.c    # Hex, octal, scientific floats, suffixes, escape characters
│   ├── 06_preprocessor_directives.c   # #include, #define, #ifndef, #pragma, macros with arguments
│   ├── 07_lexical_errors.c            # Comprehensive error test: invalid chars, bad hex/floats, quotes
│   ├── 08_comments_and_formatting.c   # Inline comments in expressions, multiline spans, division vs comments
│   ├── 09_edge_cases_and_boundary.c   # Maximal munch (a+++b), empty strings, zero constants
│   ├── 10_algorithm_quicksort.c       # Complete QuickSort algorithm and Binary Search implementation
│   ├── valid_sample.c                 # Clean factorial and arithmetic test
│   ├── error_sample.c                 # Basic lexical error demonstration
│   └── complex_sample.c               # Pointers, structs, bitwise, and control flow
└── tests/
    └── test_lexer.py                  # 20 Competitive Pressure Tests (10,000+ tokens stress testing)
```

---

## 💻 How to Run

### 1. Basic Command Line Usage
Run the analyzer by providing the path of any C-like source file:

```bash
python3 analyze.py samples/01_control_flow.c
```

### 2. Testing Other Samples
```bash
# Complex algorithms (QuickSort & Binary Search)
python3 analyze.py samples/10_algorithm_quicksort.c

# Data structures with structs, unions, and pointers
python3 analyze.py samples/02_data_structures.c

# Bitwise operators, shifts, and ternary expressions
python3 analyze.py samples/04_bitwise_and_operators.c

# Comprehensive error diagnostics
python3 analyze.py samples/07_lexical_errors.c
```

### 3. Optional Command Line Arguments
```bash
# Save analysis table and report to a text file
python3 analyze.py samples/01_control_flow.c --output report.txt

# Disable ANSI terminal colors (for redirection or plain logs)
python3 analyze.py samples/01_control_flow.c --no-color
```

---

## 🧪 20 Competitive Pressure Tests

The test suite in [tests/test_lexer.py](file:///Users/monojitgoswami/compiler-design-mini-project/tests/test_lexer.py) covers **20 highly competitive edge cases**:

1. `test_01_empty_and_whitespace_only`: Survives empty source and whitespace-only files.
2. `test_02_crlf_and_lf_position_tracking`: Accurate (line, col) tracking across CRLF (Windows) and LF (Unix).
3. `test_03_maximal_munch_ambiguous_operators`: `a+++b` resolves to `[a, ++, +, b]` and `a---b` to `[a, --, -, b]`.
4. `test_04_compound_assignment_and_shifts`: Multi-char bitwise and compound assignment operators (`<<=`, `>>=`, etc.).
5. `test_05_floating_point_varieties`: Leading dot (`.5`), trailing dot (`10.`), and scientific notation (`1.25e-4`).
6. `test_06_member_access_disambiguation`: Distinguishes dot member access (`obj.field`) from float literals (`.5`).
7. `test_07_hexadecimal_and_octal_constants`: Scans hex (`0x`/`0X`) and octal constants correctly.
8. `test_08_integer_and_float_suffixes`: Valid C suffixes (`u`, `l`, `ll`, `ull`, `f`, `L`).
9. `test_09_string_literals_with_complex_escapes`: Empty strings (`""`), escaped quotes (`\"`), and backslashes (`\\`).
10. `test_10_character_literals_and_escapes`: Standard and escaped character constants (`'\n'`, `'\t'`, `'\\'`, `'\''`).
11. `test_11_inline_and_multiline_comments`: Comments embedded directly inside expressions without spaces (`a/*c*/+/*c*/b`).
12. `test_12_preprocessor_formatting`: Handles preprocessor directives with arbitrary spacing (`#   define   MAX   1024`).
13. `test_13_variadic_ellipsis_and_ternary`: Recognizes ellipsis operator (`...`) and ternary operator (`?:`).
14. `test_14_error_malformed_identifier_starting_with_digit`: Identifiers beginning with digits (`123total`, `99bottles`).
15. `test_15_error_multiple_decimal_points`: Detects malformed floats with multiple decimal points (`3.14.15`).
16. `test_16_error_incomplete_exponents`: Detects floating point constants missing exponent digits (`1.5e`, `2.0e+`).
17. `test_17_error_unclosed_string_at_newline_and_eof`: Catches unterminated strings at newline boundaries and at EOF.
18. `test_18_error_empty_and_multichar_char_constants`: Catches empty char constants (`''`) and non-portable multichars (`'abcd'`).
19. `test_19_error_unterminated_multiline_comment`: Catches multi-line comments that do not close before EOF.
20. `test_20_high_volume_stress_test`: High-volume pressure test parsing **11,000+ tokens** in sub-30 milliseconds without recursion limits or memory leaks.

### Run the Competitive Tests:
```bash
python3 -m unittest discover tests -v
```

---

## 🔍 Token Classification Specifications

### 1. Keywords
Standard C reserved keywords (ISO C99/C11):
`int`, `float`, `char`, `double`, `void`, `long`, `short`, `signed`, `unsigned`, `if`, `else`, `while`, `for`, `do`, `switch`, `case`, `default`, `break`, `continue`, `return`, `struct`, `union`, `typedef`, `const`, `static`, `sizeof`, `enum`, `goto`, `volatile`, `auto`, `register`, `extern`, `bool`, `true`, `false`.

### 2. Identifiers
- Format: `[a-zA-Z_][a-zA-Z0-9_]*`
- Must not be a reserved keyword.
- Identifiers starting with digits (e.g. `123var`) are detected as invalid tokens.

### 3. Constants
- **Integer Constants**: Decimal (`100`), Hexadecimal (`0x2A`), Octal (`0755`)
- **Floating-Point Constants**: Standard (`3.14159`), Exponential scientific notation (`1.25e-2`), Leading decimal (`.5`), Trailing decimal (`10.`)
- **Character Literals**: Enclosed in single quotes with escape support (`'A'`, `'\n'`, `'\t'`, `'\\'`, `'\''`)
- **String Literals**: Enclosed in double quotes with escape support (`"Hello, World!\n"`)

### 4. Operators (Maximal Munch Principle)
- **3-character**: `<<=`, `>>=`, `...`
- **2-character**: `==`, `!=`, `<=`, `>=`, `&&`, `||`, `++`, `--`, `+=`, `-=`, `*=`, `/=`, `%=`, `&=`, `^=`, `|=`, `<<`, `>>`, `->`
- **1-character**: `+`, `-`, `*`, `/`, `%`, `=`, `<`, `>`, `!`, `&`, `|`, `^`, `~`, `.`

### 5. Delimiters
- `;`, `,`, `(`, `)`, `{`, `}`, `[`, `]`, `:`, `?`

### 6. Comments & Preprocessors
- **Single-line comments**: `// ...` (Skipped from token table, preserves coordinate tracking)
- **Multi-line comments**: `/* ... */` (Skipped from token table; unclosed comments raise a diagnostic error)
- **Preprocessor directives**: `#include <header>`, `#define MACRO value`, `#ifdef`, `#pragma`

---

## 📊 Sample Output Preview

```text
================================================================================
                   MINI LEXICAL ANALYZER FOR C-LIKE LANGUAGE                    
                     Course Outcome: CO2 | Compiler Design                      
================================================================================
 Target File:   samples/01_control_flow.c
 Source Size:   62 lines | 1115 characters
--------------------------------------------------------------------------------

+--------+----------------------------+--------------------+--------+----------+
|  No.   |           Lexeme           |   Token Category   |  Line  |  Column  |
+--------+----------------------------+--------------------+--------+----------+
|      1 | #include                   | PREPROCESSOR       |      1 |        1 |
|      2 | <stdio.h>                  | CONSTANT           |      1 |       10 |
|      3 | int                        | KEYWORD            |      3 |        1 |
|      4 | evaluate_grade             | IDENTIFIER         |      3 |        5 |
|      5 | (                          | DELIMITER          |      3 |       19 |
|      6 | int                        | KEYWORD            |      3 |       20 |
|      7 | score                      | IDENTIFIER         |      3 |       24 |
|      8 | )                          | DELIMITER          |      3 |       29 |
|      9 | {                          | DELIMITER          |      3 |       31 |
|     10 | if                         | KEYWORD            |      4 |        5 |
|     11 | (                          | DELIMITER          |      4 |        8 |
|     12 | score                      | IDENTIFIER         |      4 |        9 |
|     13 | >=                         | OPERATOR           |      4 |       15 |
|     14 | 90                         | CONSTANT           |      4 |       18 |
|     15 | )                          | DELIMITER          |      4 |       20 |
...
+--------+----------------------------+--------------------+--------+----------+

================================================================================
                  LEXICAL STATUS: NO ERRORS DETECTED (SUCCESS)                  
      All tokens scanned and classified successfully with valid C syntax.       
================================================================================

================================================================================
                        LEXICAL ANALYSIS SUMMARY REPORT                         
================================================================================
  Total Tokens Identified : 185
  Valid Tokens Scanned     : 185
  Invalid Tokens / Errors  : 0

  Breakdown by Token Category:
    - Keywords             :   38
    - Identifiers          :   29
    - Constants            :   22
    - Operators            :   25
    - Delimiters           :   70
    - Preprocessors        :    1
================================================================================
```
