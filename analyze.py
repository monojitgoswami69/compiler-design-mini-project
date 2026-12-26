#!/usr/bin/env python3
"""
analyze.py - Command Line Interface for Mini Lexical Analyzer
Course Outcome: CO2 (Compiler Design Mini Project)

Usage:
    python3 analyze.py <filename>
    python3 analyze.py <filename> [--output <report.txt>]

Features:
    - Scans C-like source code into tokens (Keywords, Identifiers, Constants, Operators, Delimiters).
    - Formats a clean monochrome ASCII table with token numbers, lexemes, categories, and positions.
    - Accurately counts total tokens and categorizes token distributions.
    - Detects invalid tokens and prints comprehensive diagnostics.
"""

import sys
import os
import argparse
from typing import List
from lexer import Lexer, Token, TokenType, LexicalError


def format_lexeme_for_display(lexeme: str, max_len: int = 26) -> str:
    """Safely escapes newlines and truncates overly long lexemes for clean table formatting."""
    escaped = lexeme.replace("\r", "\\r").replace("\n", "\\n").replace("\t", "\\t")
    if len(escaped) > max_len:
        return escaped[: max_len - 3] + "..."
    return escaped


def print_banner(filename: str, source_code: str) -> None:
    lines = source_code.splitlines()
    total_lines = len(lines)
    total_chars = len(source_code)

    border = "=" * 80
    print(f"\n{border}")
    print(f"{'MINI LEXICAL ANALYZER FOR C-LIKE LANGUAGE':^80}")
    print(f"{'Course Outcome: CO2 | Compiler Design':^80}")
    print(border)
    print(f" Target File:   {filename}")
    print(f" Source Size:   {total_lines} lines | {total_chars} characters")
    print(f"{'-' * 80}\n")


def print_token_table(tokens: List[Token]) -> None:
    """Renders a clean monochrome ASCII table of all scanned tokens."""
    # Column definitions: (Header, Width, Align) -> Total line length = 80
    cols = [
        ("No.", 6, "right"),
        ("Lexeme", 26, "left"),
        ("Token Category", 18, "left"),
        ("Line", 6, "right"),
        ("Column", 8, "right"),
    ]

    sep_line = "+" + "+".join("-" * (w + 2) for _, w, _ in cols) + "+"
    header_line = "|" + "|".join(f" {name:^{w}} " for name, w, _ in cols) + "|"

    print(sep_line)
    print(header_line)
    print(sep_line)

    for tok in tokens:
        idx_str = f"{tok.index:>{cols[0][1]}}"
        lex_disp = format_lexeme_for_display(tok.lexeme, cols[1][1])
        lex_str = f"{lex_disp:<{cols[1][1]}}"
        cat_disp = tok.display_type()
        cat_str = f"{cat_disp:<{cols[2][1]}}"
        line_str = f"{tok.line:>{cols[3][1]}}"
        col_str = f"{tok.column:>{cols[4][1]}}"

        row_content = f"| {idx_str} | {lex_str} | {cat_str} | {line_str} | {col_str} |"
        print(row_content)

    print(f"{sep_line}\n")


def print_diagnostics(errors: List[LexicalError]) -> None:
    """Displays error messages for any invalid tokens detected."""
    border = "=" * 80
    if errors:
        print(border)
        print(f"{f'LEXICAL ERRORS DETECTED ({len(errors)})':^80}")
        print(border)
        for err in errors:
            loc = f"[Line {err.line}, Col {err.column}]"
            disp_lex = format_lexeme_for_display(err.lexeme, 20)
            print(f"  {loc:<18} Lexeme: '{disp_lex}' -> {err.message}")
        print(f"{'-' * 80}\n")
    else:
        print(border)
        print(f"{'LEXICAL STATUS: NO ERRORS DETECTED (SUCCESS)':^80}")
        print(f"{'All tokens scanned and classified successfully with valid C syntax.':^80}")
        print(f"{border}\n")


def print_summary(tokens: List[Token], errors: List[LexicalError]) -> None:
    """Prints total token count and distribution across token categories."""
    total_tokens = len(tokens)
    error_count = len(errors)
    valid_count = total_tokens - error_count

    # Category counts
    keywords = sum(1 for t in tokens if t.token_type == TokenType.KEYWORD)
    identifiers = sum(1 for t in tokens if t.token_type == TokenType.IDENTIFIER)
    constants = sum(1 for t in tokens if t.token_type == TokenType.CONSTANT)
    operators = sum(1 for t in tokens if t.token_type == TokenType.OPERATOR)
    delimiters = sum(1 for t in tokens if t.token_type == TokenType.DELIMITER)
    preprocessors = sum(1 for t in tokens if t.token_type == TokenType.PREPROCESSOR)
    invalids = sum(1 for t in tokens if t.token_type == TokenType.INVALID)

    border = "=" * 80
    print(border)
    print(f"{'LEXICAL ANALYSIS SUMMARY REPORT':^80}")
    print(border)
    print(f"  Total Tokens Identified : {total_tokens}")
    print(f"  Valid Tokens Scanned     : {valid_count}")
    print(f"  Invalid Tokens / Errors  : {error_count}")
    print()
    print("  Breakdown by Token Category:")
    print(f"    - Keywords             : {keywords:>4}")
    print(f"    - Identifiers          : {identifiers:>4}")
    print(f"    - Constants            : {constants:>4}")
    print(f"    - Operators            : {operators:>4}")
    print(f"    - Delimiters           : {delimiters:>4}")
    if preprocessors:
        print(f"    - Preprocessors        : {preprocessors:>4}")
    if invalids:
        print(f"    - Invalid Tokens       : {invalids:>4}")
    print(f"{'=' * 80}\n")


def generate_text_report(
    filename: str, source_code: str, tokens: List[Token], errors: List[LexicalError]
) -> str:
    """Generates plain text representation suitable for saving to file."""
    lines = []
    lines.append("=" * 80)
    lines.append("MINI LEXICAL ANALYZER FOR C-LIKE LANGUAGE (CO2)")
    lines.append(f"Target File: {filename}")
    lines.append("=" * 80)
    lines.append("")

    # Table
    header = f"{'No.':<6} {'Lexeme':<26} {'Token Category':<18} {'Line':<6} {'Column':<8}"
    lines.append(header)
    lines.append("-" * 80)
    for tok in tokens:
        lex_disp = format_lexeme_for_display(tok.lexeme, 26)
        cat_disp = tok.display_type()
        lines.append(f"{tok.index:<6} {lex_disp:<26} {cat_disp:<18} {tok.line:<6} {tok.column:<8}")
    lines.append("-" * 80)
    lines.append("")

    # Diagnostics
    if errors:
        lines.append("=" * 80)
        lines.append(f"LEXICAL ERRORS ({len(errors)}):")
        lines.append("=" * 80)
        for err in errors:
            lines.append(f"[Line {err.line}, Col {err.column}] Lexeme '{err.lexeme}': {err.message}")
        lines.append("")
    else:
        lines.append("LEXICAL STATUS: NO ERRORS DETECTED (SUCCESS)\n")

    # Summary
    lines.append("=" * 80)
    lines.append("SUMMARY REPORT")
    lines.append("=" * 80)
    lines.append(f"Total Tokens: {len(tokens)}")
    lines.append(f"Valid Tokens: {len(tokens) - len(errors)}")
    lines.append(f"Errors      : {len(errors)}")
    lines.append("=" * 80)
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Mini Lexical Analyzer for C-like Programming Language (Compiler Design CO2)",
        usage="python3 analyze.py <filename> [options]",
        epilog="Example: python3 analyze.py samples/valid_sample.c",
    )
    parser.add_argument(
        "filename",
        nargs="?",
        help="Path to the C-like source code file to analyze",
    )
    parser.add_argument(
        "-o",
        "--output",
        dest="output_file",
        help="Optional path to save analysis report to a text file",
    )

    args = parser.parse_args()

    if not args.filename:
        print("\n[!] Error: No input file specified.")
        print("\nUsage:")
        print("    python3 analyze.py <filename(with relative dir if needed)>")
        print("\nExample:")
        print("    python3 analyze.py samples/valid_sample.c\n")
        sys.exit(1)

    target_path = os.path.abspath(args.filename)
    if not os.path.exists(target_path):
        print(f"\n[!] Error: File '{args.filename}' not found.")
        print(f"    Looked at: {target_path}\n")
        sys.exit(1)

    try:
        with open(target_path, "r", encoding="utf-8") as f:
            source_code = f.read()
    except Exception as e:
        print(f"\n[!] Error reading file '{args.filename}': {e}\n")
        sys.exit(1)

    # Execute Lexical Analysis
    lexer = Lexer(source_code, source_name=args.filename)
    tokens, errors = lexer.tokenize()

    # Display Results to Terminal (Clean Monochrome / White output)
    print_banner(args.filename, source_code)
    print_token_table(tokens)
    print_diagnostics(errors)
    print_summary(tokens, errors)

    # Optional report export
    if args.output_file:
        try:
            report_text = generate_text_report(args.filename, source_code, tokens, errors)
            with open(args.output_file, "w", encoding="utf-8") as rf:
                rf.write(report_text)
            print(f"[+] Report saved successfully to: {args.output_file}\n")
        except Exception as e:
            print(f"[!] Failed to save report to '{args.output_file}': {e}\n")


if __name__ == "__main__":
    main()
