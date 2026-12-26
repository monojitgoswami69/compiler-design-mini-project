#include <stdio.h>

int main() {
    unsigned int a = 60;  // 0011 1100
    unsigned int b = 13;  // 0000 1101
    int result = 0;

    // Bitwise AND, OR, XOR, NOT
    result = a & b;
    result = a | b;
    result = a ^ b;
    result = ~a;

    // Shift operators
    result = a << 2;
    result = b >> 1;

    // Compound assignments
    a &= 0x0F;
    b |= 0x80;
    a ^= b;
    a <<= 1;
    b >>= 2;

    // Logical & Ternary operators
    int x = 10;
    int y = 20;
    int max = (x > y) ? x : y;
    int is_valid = (x != 0 && y >= 10) || !(x < 0);

    return (max > 0) ? 0 : 1;
}
