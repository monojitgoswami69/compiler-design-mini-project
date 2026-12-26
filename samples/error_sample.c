/*
 * error_sample.c
 * Contains intentional lexical errors for demonstrating diagnostic capabilities
 */

int main() {
    // 1. Invalid characters
    int score = 95 @;
    int $price = 100;

    // 2. Malformed identifiers / numbers starting with digits
    int 123total = 500;

    // 3. Malformed float (multiple decimal points)
    float invalid_pi = 3.14.15;

    // 4. Empty character constant
    char empty = '';

    // 5. Multi-character character constant
    char too_long = 'abc';

    // 6. Unterminated character constant
    char unclosed_char = 'Z;

    // 7. Unterminated string literal
    char* msg = "Hello, world without closing quote;

    return 0;
}

/* 8. Unterminated multi-line comment reaching EOF
