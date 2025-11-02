"""
Function Handler Module
Handles function calls, definitions, and prototypes
"""

import re
from typing import Dict, List, Set, Tuple


class Function:
    """Represents a function with parameters and return type"""
    
    def __init__(self, name: str, return_type: str = 'void', params: List[Tuple[str, str]] = None):
        self.name = name
        self.return_type = return_type
        self.params = params or []  # List of (type, name) tuples
    
    def get_prototype(self) -> str:
        """Generate function prototype"""
        if self.params:
            params_str = ', '.join(f"{ptype} {pname}" for ptype, pname in self.params)
        else:
            params_str = 'void'
        
        return f"{self.return_type} {self.name}({params_str});"
    
    def get_definition_header(self) -> str:
        """Generate function definition header"""
        if self.params:
            params_str = ', '.join(f"{ptype} {pname}" for ptype, pname in self.params)
        else:
            params_str = 'void'
        
        return f"{self.return_type} {self.name}({params_str}) {{"


class FunctionHandler:
    """Handle function calls and definitions"""
    
    def __init__(self):
        self.functions: Dict[str, Function] = {}
        self.function_calls: Set[str] = set()
    
    def is_function_call(self, text: str) -> bool:
        """
        Check if text is a function call
        Examples:
        - "Call calculate_sum"
        - "calculate_sum(a, b)"
        - "result = calculate_sum(a, b)"
        - "result = calculate_sum a, b" (without parentheses)
        """
        # Pattern 1: "Call function_name"
        if re.match(r'(?i)call\s+\w+', text):
            return True
        
        # Pattern 2: "function_name(...)" with parentheses
        if re.search(r'\w+\s*$$[^)]*$$', text):
            return True
        
        # Pattern 3: "result = function_name args" without parentheses
        if re.match(r'\w+\s*=\s*\w+\s+[\w\s,]+$', text):
            return True
        
        return False
    
    def parse_function_call(self, text: str) -> Tuple[str, List[str], str | None]:
        """
        Parse function call and extract function name, arguments, and return variable
        Returns: (function_name, args, return_var)
        
        Examples:
        - "Call calculate_sum" -> ("calculate_sum", [], None)
        - "calculate_sum(a, b)" -> ("calculate_sum", ["a", "b"], None)
        - "result = calculate_sum(a, b)" -> ("calculate_sum", ["a", "b"], "result")
        - "result = calculate_sum a, b" -> ("calculate_sum", ["a", "b"], "result")
        """
        # Pattern 1: "Call function_name"
        match = re.match(r'(?i)call\s+(\w+)', text)
        if match:
            func_name = match.group(1)
            if func_name and not func_name.isdigit():
                self.function_calls.add(func_name)
                return (func_name, [], None)
        
        # Pattern 2: "result = function_name(args)" with parentheses
        match = re.match(r'(\w+)\s*=\s*(\w+)\s*$$([^)]*)$$', text)
        if match:
            return_var = match.group(1)
            func_name = match.group(2)
            args_str = match.group(3).strip()
            args = [arg.strip() for arg in args_str.split(',')] if args_str else []
            if func_name and not func_name.isdigit():
                self.function_calls.add(func_name)
                return (func_name, args, return_var)
        
        # Pattern 3: "result = function_name args" without parentheses
        match = re.match(r'(\w+)\s*=\s*(\w+)\s+([\w\s,]+)$', text)
        if match:
            return_var = match.group(1)
            func_name = match.group(2)
            args_str = match.group(3).strip()
            args = [arg.strip() for arg in args_str.split(',')] if args_str else []
            if func_name and not func_name.isdigit():
                self.function_calls.add(func_name)
                return (func_name, args, return_var)
        
        # Pattern 4: "function_name(args)" with parentheses
        match = re.match(r'(\w+)\s*$$([^)]*)$$', text)
        if match:
            func_name = match.group(1)
            args_str = match.group(2).strip()
            args = [arg.strip() for arg in args_str.split(',')] if args_str else []
            if func_name and not func_name.isdigit():
                self.function_calls.add(func_name)
                return (func_name, args, None)
        
        return ('', [], None)
    
    def convert_to_c_call(self, text: str) -> str:
        """
        Convert function call notation to C code
        
        Examples:
        - "Call calculate_sum" -> "calculate_sum()"
        - "calculate_sum(a, b)" -> "calculate_sum(a, b)"
        - "result = calculate_sum(a, b)" -> "result = calculate_sum(a, b)"
        - "result = calculate_sum a, b" -> "result = calculate_sum(a, b)"
        """
        func_name, args, return_var = self.parse_function_call(text)
        
        if not func_name:
            return text
        
        # Build function call
        args_str = ', '.join(args) if args else ''
        func_call = f"{func_name}({args_str})"
        
        # Add return variable if present
        if return_var:
            return f"{return_var} = {func_call}"
        
        return func_call
    
    def register_function(self, name: str, return_type: str = 'void', params: List[Tuple[str, str]] = None):
        """Register a function for prototype generation"""
        self.functions[name] = Function(name, return_type, params)
    
    def get_prototypes(self) -> List[str]:
        """Get all function prototypes for called functions"""
        prototypes = []
        
        for func_name in self.function_calls:
            if func_name in self.functions:
                prototypes.append(self.functions[func_name].get_prototype())
            else:
                # Generate default prototype for unknown functions
                prototypes.append(f"void {func_name}(void);")
        
        return prototypes
