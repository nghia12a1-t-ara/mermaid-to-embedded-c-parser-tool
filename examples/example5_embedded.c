#include <stdio.h>
#include <stdint.h>

int main(void) {
    uint8_t state = 0;

    uint8_t state = 0;
    if (state < 10) {
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_SET);
        HAL_Delay(500);
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_RESET);
        HAL_Delay(500);
        state = state + 1;
    } else {
    }

    return 0;
}