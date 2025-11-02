"""
Embedded Operations Module
Handles embedded-specific operations like GPIO, delays, etc.
"""

import re


class EmbeddedOperations:
    """Handle embedded-specific operations"""
    
    @staticmethod
    def is_gpio_operation(text: str) -> bool:
        """Check if text is a GPIO operation"""
        return text.startswith('GPIO_PIN_SET') or text.startswith('GPIO_PIN_RESET')
    
    @staticmethod
    def is_delay_operation(text: str) -> bool:
        """Check if text is a delay operation"""
        return text.startswith('delay_ms') or text.startswith('delay_us')
    
    @staticmethod
    def convert_gpio_set(text: str) -> str:
        """
        Convert GPIO_PIN_SET operation to HAL call
        Example: GPIO_PIN_SET PA5 -> HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_SET)
        """
        match = re.search(r'GPIO_PIN_SET\s+P([A-Z])(\d+)', text)
        if match:
            port = match.group(1)
            pin = match.group(2)
            return f'HAL_GPIO_WritePin(GPIO{port}, GPIO_PIN_{pin}, GPIO_PIN_SET)'
        return 'GPIO_PIN_SET()'
    
    @staticmethod
    def convert_gpio_reset(text: str) -> str:
        """
        Convert GPIO_PIN_RESET operation to HAL call
        Example: GPIO_PIN_RESET PA5 -> HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_RESET)
        """
        match = re.search(r'GPIO_PIN_RESET\s+P([A-Z])(\d+)', text)
        if match:
            port = match.group(1)
            pin = match.group(2)
            return f'HAL_GPIO_WritePin(GPIO{port}, GPIO_PIN_{pin}, GPIO_PIN_RESET)'
        return 'GPIO_PIN_RESET()'
    
    @staticmethod
    def convert_delay_ms(text: str) -> str:
        """
        Convert delay_ms operation to HAL_Delay
        Example: delay_ms 500 -> HAL_Delay(500)
        """
        match = re.search(r'delay_ms\s+(\d+)', text)
        if match:
            delay_val = match.group(1)
            return f'HAL_Delay({delay_val})'
        return 'HAL_Delay(0)'
    
    @staticmethod
    def convert_delay_us(text: str) -> str:
        """
        Convert delay_us operation to delay_us call
        Example: delay_us 100 -> delay_us(100)
        """
        match = re.search(r'delay_us\s+(\d+)', text)
        if match:
            delay_val = match.group(1)
            return f'delay_us({delay_val})'
        return 'delay_us(0)'
    
    @staticmethod
    def convert(text: str) -> str | None:
        """
        Try to convert text to embedded operation
        Returns converted code or None if not an embedded operation
        """
        if text.startswith('GPIO_PIN_SET'):
            return EmbeddedOperations.convert_gpio_set(text)
        elif text.startswith('GPIO_PIN_RESET'):
            return EmbeddedOperations.convert_gpio_reset(text)
        elif text.startswith('delay_ms'):
            return EmbeddedOperations.convert_delay_ms(text)
        elif text.startswith('delay_us'):
            return EmbeddedOperations.convert_delay_us(text)
        
        return None
