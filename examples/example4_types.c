#include <stdio.h>
#include <stdint.h>

int main(void) {
    uint32_t counter = 0;
    uint8_t flag = 1;
    char status = 'A';
    float temperature = 25.5;

    int counter = 0;
    float temperature = 25.5;
    status = 'A';
    uint8_t flag = 1;
    if (flag == 1) {
        temperature = temperature * 1.8 + 32;
    } else {
        counter = counter + 1;
    }
    Print temperature;

    return 0;
}