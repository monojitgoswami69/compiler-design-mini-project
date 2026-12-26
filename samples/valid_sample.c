#include <stdio.h>

/*
 * Function: factorial
 * Computes the factorial of a positive integer n.
 */
int factorial(int n) {
    if (n <= 1) {
        return 1;
    } else {
        return n * factorial(n - 1);
    }
}

int main() {
    int num = 5;
    float pi = 3.14159;
    char grade = 'A';
    int result = 0;

    // Calculate factorial of num
    result = factorial(num);

    if (result > 100 && grade == 'A') {
        printf("Factorial of %d is %d\n", num, result);
        pi += 0.05;
    }

    return 0;
}
