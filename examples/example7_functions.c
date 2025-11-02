#include <stdio.h>
#include <stdint.h>

// Function prototypes
void calculate_sum(void);
void print_result(void);

int main(void) {
    uint32_t a = 5;
    uint32_t b = 10;
    uint32_t result = calculate_sum a, b;

    u32 a = 5;
    u32 b = 10;
    result = calculate_sum(a, b);
    if (result > 10) {
        print_result();
    } else {
        result = 0;
    }

    return 0;
}