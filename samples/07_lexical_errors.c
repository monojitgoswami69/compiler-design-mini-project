// Comprehensive lexical errors test file

int main() {
    // 1. Invalid characters
    int item@count = 10;
    int $price = 99;
    char `accent = 'a';

    // 2. Identifiers starting with digits
    int 99bottles = 99;
    float 100_percent = 1.0;

    // 3. Numbers with multiple decimal points
    double bad_float = 3.14.159.265;

    // 4. Incomplete exponent in floating-point
    double bad_exp1 = 1.5e;
    double bad_exp2 = 2.0e+;

    // 5. Malformed hexadecimal
    int bad_hex1 = 0x;
    int bad_hex2 = 0x12G4;

    // 6. Character constant errors
    char empty_char = '';
    char too_many = 'toolong';
    char unclosed_char = 'X;

    // 7. Unterminated string literal
    char *bad_str = "String without closing quote at newline;

    return 0;
}

/* 8. Unterminated comment at the very end of file
