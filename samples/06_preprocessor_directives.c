#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>

#define BUFFER_SIZE 4096
#define PI 3.1415926535
#define SQUARE(x) ((x) * (x))

#ifndef DEBUG_MODE
#define DEBUG_MODE 1
#endif

#ifdef PLATFORM_POSIX
#define OS_NAME "POSIX"
#else
#define OS_NAME "GENERIC"
#endif

#pragma once

int main() {
    int buf[BUFFER_SIZE];
    int area = SQUARE(5);

    if (DEBUG_MODE) {
        printf("Running on %s with area %d\n", OS_NAME, area);
    }

    return 0;
}
