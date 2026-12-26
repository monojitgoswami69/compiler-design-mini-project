/*
 * Header multi-line comment
 * Testing unusual spacing and inline comments
 */

#include <stdio.h>

int main() {
    // Normal comment
    int a = 10; // Trailing comment

    /* Inline comment inside an expression */
    int result = a /* operand */ + /* operator */ 5 /* constant */;

    /* Multi-line comment
       spanning several
       lines with code afterwards */ int b = 20;

    int division_check = a / /* dividing */ 2;

    // Consecutive slashes in comments
    // // // Multiple comment markers

    return result + b + division_check;
}
