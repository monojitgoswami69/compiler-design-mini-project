#include <stdio.h>

int main() {
    // Integer Constants
    int dec_val = 255;
    int hex_val = 0xFF;
    int hex_upper = 0X1A2B;
    int oct_val = 0755;
    unsigned long long big_num = 18446744073709551615ULL;

    // Floating-Point Constants
    float f1 = 3.14159f;
    double d1 = 2.71828;
    double sci_pos = 1.5e10;
    double sci_neg = 2.5e-4;
    double sci_upper = 3.0E+5;
    double leading_dot = .875;
    double trailing_dot = 42.;

    // Character Constants
    char newline = '\n';
    char tab = '\t';
    char backslash = '\\';
    char quote = '\'';
    char letter = 'Z';

    // String Literals
    char *message = "Hello, \"C Compiler Design\"!\nLine 2 with tab:\tDone.\\";

    return 0;
}
