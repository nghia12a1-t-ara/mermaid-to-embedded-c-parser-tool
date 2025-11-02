"""
C Code Generator Module
Main code generator using modular components
"""

from typing import Dict, List, Set, Optional
import re

from mermaid_syntax import Node, NodeType
from type_system import TypeSystem
from embedded_operations import EmbeddedOperations
from function_handler import FunctionHandler


class CCodeGenerator:
    """Generate C code from parsed flowchart"""
    
    def __init__(self, nodes: Dict[str, Node], start_node: str):
        self.nodes = nodes
        self.start_node = start_node
        self.indent_level = 1
        self.variables: Dict[str, tuple[str, str]] = {}  # var_name -> (type, initial_value)
        self.generated_nodes: Set[str] = set()
        
        self.type_system = TypeSystem()
        self.embedded_ops = EmbeddedOperations()
        self.function_handler = FunctionHandler()
    
    def generate(self) -> str:
        """Generate complete C code"""
        code = []
        code.append("#include <stdio.h>")
        code.append("#include <stdint.h>")
        code.append("")
        
        self._extract_variables()
        self._scan_for_functions()
        
        prototypes = self.function_handler.get_prototypes()
        if prototypes:
            code.append("// Function prototypes")
            code.extend(prototypes)
            code.append("")
        
        code.append("int main(void) {")
        
        if self.variables:
            for var, (var_type, init_value) in sorted(self.variables.items()):
                code.append(f"    {var_type} {var} = {init_value};")
            code.append("")
        
        # Generate body
        self.generated_nodes.clear()
        body = self._generate_sequence(self.start_node)
        code.extend(body)
        
        code.append("")
        code.append("    return 0;")
        code.append("}")
        
        return '\n'.join(code)
    
    def _extract_variables(self):
        """Extract variable names, types, and initial values from assignments"""
        for node in self.nodes.values():
            if node.type in [NodeType.PROCESS, NodeType.INPUT_OUTPUT]:
                statements = re.split(r'<br\s*/?>|\n', node.label)
                
                for statement in statements:
                    statement = statement.strip()
                    if not statement or '=' not in statement:
                        continue
                    
                    # Try to extract typed declaration
                    type_info = self.type_system.extract_type_from_declaration(statement)
                    if type_info:
                        var_type, var_name = type_info
                        # Extract initial value
                        match = re.search(rf'{var_name}\s*=\s*(.+)', statement)
                        init_value = match.group(1).strip() if match else '0'
                        
                        if var_name not in self.variables:
                            self.variables[var_name] = (var_type, init_value)
                    else:
                        # Extract untyped variables (default to uint32_t)
                        match = re.match(r'(\w+)\s*=\s*(.+)', statement)
                        if match:
                            var = match.group(1)
                            init_value = match.group(2).strip()
                            if var not in self.variables and not var.isdigit():
                                self.variables[var] = (TypeSystem.DEFAULT_TYPE, init_value)
    
    def _scan_for_functions(self):
        """Scan flowchart for function calls"""
        for node in self.nodes.values():
            if node.type in [NodeType.PROCESS, NodeType.INPUT_OUTPUT]:
                statements = re.split(r'<br\s*/?>|\n', node.label)
                
                for statement in statements:
                    statement = statement.strip()
                    if statement and self.function_handler.is_function_call(statement):
                        self.function_handler.parse_function_call(statement)
    
    def _generate_sequence(self, node_id: str, stop_at: Optional[str] = None) -> List[str]:
        """Generate code for a sequence of nodes"""
        code = []
        current = node_id
        
        while current and current != stop_at:
            if current not in self.nodes:
                break
            
            if current in self.generated_nodes:
                break
            
            node = self.nodes[current]
            indent = "    " * self.indent_level
            
            if node.type == NodeType.START:
                self.generated_nodes.add(current)
                if node.connections:
                    current = node.connections[0][0]
                else:
                    break
            
            elif node.type == NodeType.END:
                self.generated_nodes.add(current)
                break
            
            elif node.type == NodeType.PROCESS or node.type == NodeType.INPUT_OUTPUT:
                self.generated_nodes.add(current)
                
                statements = re.split(r'<br\s*/?>|\n', node.label)
                
                for statement in statements:
                    statement = statement.strip()
                    if not statement:
                        continue
                    
                    if self._is_text_only_label(statement) and not self._is_action_statement(statement):
                        continue
                    
                    c_statement = self._convert_to_c_statement(statement)
                    if c_statement:
                        code.append(f"{indent}{c_statement};")
                
                if node.connections:
                    current = node.connections[0][0]
                else:
                    break
            
            elif node.type == NodeType.DECISION:
                self.generated_nodes.add(current)
                
                yes_branch = None
                no_branch = None
                
                for target_id, cond, _ in node.connections:
                    if cond and ('yes' in cond.lower() or 'true' in cond.lower()):
                        yes_branch = target_id
                    elif cond and ('no' in cond.lower() or 'false' in cond.lower()):
                        no_branch = target_id
                    elif not yes_branch:
                        yes_branch = target_id
                    else:
                        no_branch = target_id
                
                merge_point = self._find_merge_point(yes_branch, no_branch)
                
                condition = self._convert_to_c_condition(node.label)
                code.append(f"{indent}if ({condition}) {{")
                
                if yes_branch:
                    self.indent_level += 1
                    yes_code = self._generate_sequence(yes_branch, merge_point)
                    code.extend(yes_code)
                    self.indent_level -= 1
                
                if no_branch:
                    code.append(f"{indent}}} else {{")
                    self.indent_level += 1
                    no_code = self._generate_sequence(no_branch, merge_point)
                    code.extend(no_code)
                    self.indent_level -= 1
                
                code.append(f"{indent}}}")
                
                current = merge_point
            
            else:
                self.generated_nodes.add(current)
                if node.connections:
                    current = node.connections[0][0]
                else:
                    break
        
        return code
    
    def _find_merge_point(self, yes_branch: Optional[str], no_branch: Optional[str]) -> Optional[str]:
        """Find the node where both branches merge"""
        if not yes_branch or not no_branch:
            return None
        
        yes_path = self._get_path_to_end(yes_branch)
        no_path = self._get_path_to_end(no_branch)
        
        for node_id in no_path:
            if node_id in yes_path:
                return node_id
        
        return None
    
    def _get_path_to_end(self, start_node: str, max_depth: int = 50) -> List[str]:
        """Get the path from start_node to end"""
        path = []
        current = start_node
        visited = set()
        
        while current and len(path) < max_depth:
            if current in visited:
                break
            
            path.append(current)
            visited.add(current)
            
            if current not in self.nodes:
                break
            
            node = self.nodes[current]
            
            if node.type == NodeType.END:
                break
            
            if node.connections:
                current = node.connections[0][0]
            else:
                break
        
        return path
    
    def _convert_to_c_statement(self, label: str) -> str:
        """Convert flowchart label to C statement"""
        # Check embedded operations first
        embedded_code = self.embedded_ops.convert(label)
        if embedded_code:
            return embedded_code
        
        # Check function calls
        if self.function_handler.is_function_call(label):
            return self.function_handler.convert_to_c_call(label)
        
        label = self.type_system.convert_shorthand_types(label)
        
        # Remove type declarations (keep only assignment)
        label = self.type_system.remove_type_declaration(label)
        
        # Handle assignments
        if '=' in label:
            var_match = re.match(r'(\w+)\s*=', label)
            if var_match and var_match.group(1) in self.variables:
                # This is a reassignment, not initial declaration
                return label
            return label
        
        # Handle print statements
        if 'print' in label.lower():
            match = re.search(r'print\s+(\w+)', label, re.IGNORECASE)
            if match:
                var = match.group(1).strip()
                return f'printf("%d\\n", {var})'
        
        # Handle input/read statements
        if 'input' in label.lower() or 'read' in label.lower():
            match = re.search(r'(?:input|read)\s+(\w+)', label, re.IGNORECASE)
            if match:
                var = match.group(1).strip()
                return f'scanf("%d", &{var})'
        
        # Handle process/output statements
        if 'process' in label.lower() or 'output' in label.lower():
            match = re.search(r'(?:process|output)\s+(\w+)', label, re.IGNORECASE)
            if match:
                var = match.group(1).strip()
                return f'printf("%d\\n", {var})'
        
        # If nothing matches, return empty to skip
        return ''
    
    def _is_text_only_label(self, label: str) -> bool:
        """
        Check if label is text-only (no code)
        Examples: [GPIO Blink], [Done], [Initialize]
        """
        # If label has no operators or keywords, it's likely just a label
        code_indicators = ['=', '(', ')', '<', '>', '+', '-', '*', '/', '%']
        
        return not any(indicator in label for indicator in code_indicators)
    
    def _is_action_statement(self, label: str) -> bool:
        """Check if label is an action statement like print, process, etc."""
        action_keywords = ['print', 'input', 'read', 'process', 'output', 'call', 
                          'GPIO', 'delay', 'write']
        label_lower = label.lower()
        return any(keyword.lower() in label_lower for keyword in action_keywords)

    def _convert_to_c_condition(self, label: str) -> str:
        """
        Convert decision node label to C condition
        Examples:
            "x > 5?" -> "x > 5"
            "count == 0?" -> "count == 0"
            "temp >= 100" -> "temp >= 100"
        """
        # Remove trailing question mark if present
        condition = label.strip()
        if condition.endswith('?'):
            condition = condition[:-1].strip()
        
        # Handle common condition patterns
        # Already in C format, just return cleaned up
        return condition
