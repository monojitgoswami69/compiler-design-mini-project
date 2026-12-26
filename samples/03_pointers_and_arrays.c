#include <stdio.h>
#include <stdlib.h>

void swap_pointers(int **a, int **b) {
    int *temp = *a;
    *a = *b;
    *b = temp;
}

int main() {
    int matrix[3][3] = {
        { 1, 2, 3 },
        { 4, 5, 6 },
        { 7, 8, 9 }
    };

    int *ptr = &matrix[0][0];
    int sum = 0;

    for (int i = 0; i < 9; i++) {
        sum += *(ptr + i);
    }

    int val1 = 42;
    int val2 = 99;
    int *p1 = &val1;
    int *p2 = &val2;

    swap_pointers(&p1, &p2);

    printf("Sum of elements: %d\n", sum);
    printf("Swapped value: %d\n", *p1);

    return 0;
}
