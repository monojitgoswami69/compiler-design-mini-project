#include <stdio.h>

int evaluate_grade(int score) {
    if (score >= 90) {
        return 4; // A
    } else if (score >= 80) {
        return 3; // B
    } else if (score >= 70) {
        return 2; // C
    } else if (score >= 60) {
        return 1; // D
    } else {
        return 0; // F
    }
}

int main() {
    int day = 3;
    char *day_name;

    switch (day) {
        case 1:
            day_name = "Monday";
            break;
        case 2:
            day_name = "Tuesday";
            break;
        case 3:
            day_name = "Wednesday";
            break;
        case 4:
            day_name = "Thursday";
            break;
        case 5:
            day_name = "Friday";
            break;
        default:
            day_name = "Weekend";
            break;
    }

    int sum = 0;
    for (int i = 1; i <= 10; ++i) {
        if (i == 5) {
            continue;
        }
        sum += i;
        if (sum > 40) {
            break;
        }
    }

    int count = 5;
    while (count > 0) {
        count--;
    }

    do {
        count++;
    } while (count < 3);

    return 0;
}
