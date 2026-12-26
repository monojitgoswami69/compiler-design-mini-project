#include <stdio.h>

int main() {
    int a = 5;
    int b = 10;

    // Maximal Munch disambiguation
    int c = a+++b;  // Must be parsed as: a ++ + b
    int d = a---b;  // Must be parsed as: a -- - b

    // Shift vs Relational
    int shift_check = (a << 2) >= (b >> 1);

    // Empty string
    char *empty = "";

    // Escaped quotes in string
    char *nested = "He said \"Yes!\" and smiled.";

    // Single character tokens and zero
    int z = 0;
    float zero_float = 0.0;

    return (c != 0) ? (d & 1) : 0;
}
