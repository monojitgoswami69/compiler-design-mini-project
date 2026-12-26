#include <stdio.h>
#include <string.h>

typedef enum {
    READ_ONLY,
    WRITE_ONLY,
    READ_WRITE
} FileAccessMode;

struct Point {
    double x;
    double y;
};

union DataPacket {
    int int_val;
    float float_val;
    char str_val[16];
};

typedef struct Node {
    int id;
    struct Point location;
    struct Node *next;
} Node;

int main() {
    FileAccessMode mode = READ_WRITE;
    struct Point p1 = { 10.5, 20.75 };

    Node n1;
    Node n2;
    Node *head = &n1;

    n1.id = 1;
    n1.location = p1;
    n1.next = &n2;

    n2.id = 2;
    n2.location.x = 30.0;
    n2.location.y = 40.0;
    n2.next = NULL;

    printf("Head id: %d, x: %f\n", head->id, head->location.x);

    union DataPacket packet;
    packet.int_val = 100;
    packet.float_val = 3.14f;

    return 0;
}
