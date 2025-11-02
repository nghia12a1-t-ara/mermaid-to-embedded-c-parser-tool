"""
Type System Module
Handles type conversions and variable type management
"""

from typing import Dict
import re


class TypeSystem:
    """Manage C type conversions and variable types"""
    
    # Type mapping for shorthand notation
    TYPE_MAP = {
        'u8': 'uint8_t', 'U8': 'uint8_t',
        'u16': 'uint16_t', 'U16': 'uint16_t',
        'u32': 'uint32_t', 'U32': 'uint32_t',
        'u64': 'uint64_t', 'U64': 'uint64_t',
        'i8': 'int8_t', 'I8': 'int8_t',
        'i16': 'int16_t', 'I16': 'int16_t',
        'i32': 'int32_t', 'I32': 'int32_t',
        'i64': 'int64_t', 'I64': 'int64_t',
        'int': 'uint32_t',  # Convert int to uint32_t for embedded
        'float': 'float',
        'double': 'double',
        'char': 'char',
        'uint8_t': 'uint8_t',
        'uint16_t': 'uint16_t',
        'uint32_t': 'uint32_t',
        'uint64_t': 'uint64_t',
        'int8_t': 'int8_t',
        'int16_t': 'int16_t',
        'int32_t': 'int32_t',
        'int64_t': 'int64_t',
    }
    
    DEFAULT_TYPE = 'uint32_t'
    
    @classmethod
    def normalize_type(cls, type_str: str) -> str:
        """Convert shorthand type to full C type"""
        return cls.TYPE_MAP.get(type_str, cls.DEFAULT_TYPE)
    
    @classmethod
    def extract_type_from_declaration(cls, text: str) -> tuple[str, str] | None:
        """
        Extract type and variable name from declaration
        Returns: (type, var_name) or None
        
        Examples:
        - "u8 counter = 0" -> ("uint8_t", "counter")
        - "uint32_t value = 10" -> ("uint32_t", "value")
        """
        # Pattern: (type) varname = value
        type_keywords = '|'.join(cls.TYPE_MAP.keys())
        pattern = rf'({type_keywords})\s+(\w+)\s*='
        match = re.search(pattern, text)
        
        if match:
            type_str = match.group(1)
            var_name = match.group(2)
            return (cls.normalize_type(type_str), var_name)
        
        return None
    
    @classmethod
    def remove_type_declaration(cls, text: str) -> str:
        """Remove type declaration from text, leaving only the assignment"""
        type_keywords = '|'.join(cls.TYPE_MAP.keys())
        pattern = rf'({type_keywords})\s+'
        return re.sub(pattern, '', text)
    
    @classmethod
    def convert_shorthand_types(cls, text: str) -> str:
        """
        Convert shorthand types to full types in statements
        Example: "u32 a = 5" -> "uint32_t a = 5"
        """
        for shorthand, full_type in cls.TYPE_MAP.items():
            # Match type at word boundary
            pattern = rf'\b{re.escape(shorthand)}\b'
            text = re.sub(pattern, full_type, text)
        return text
    
    @classmethod
    def get_type_pattern(cls) -> str:
        """Get regex pattern for all type keywords"""
        return '|'.join(cls.TYPE_MAP.keys())
