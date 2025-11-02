#!/usr/bin/env python3
"""
Flowchart to C Code Converter
Converts Mermaid flowchart syntax to C code
"""

import sys
import os

from mermaid_syntax import MermaidSyntaxParser
from c_code_generator import CCodeGenerator


def convert_flowchart_to_c(mermaid_text: str) -> str:
    """Main conversion function"""
    parser = MermaidSyntaxParser()
    nodes = parser.parse(mermaid_text)
    
    if not nodes:
        raise ValueError("No nodes found in flowchart")
    
    start_node = parser.get_start_node()
    if not start_node:
        raise ValueError("Could not determine start node")
    
    warnings = parser.validate()
    if warnings:
        print("Validation warnings:")
        for warning in warnings:
            print(f"  {warning}")
        print()
    
    generator = CCodeGenerator(nodes, start_node)
    return generator.generate()


def main():
    """CLI entry point"""
    if len(sys.argv) < 2:
        print("Usage: python flowchart_to_c.py <input.mmd> [output.c]")
        print("\nExample:")
        print("  python flowchart_to_c.py example_flowchart.mmd")
        print("  python flowchart_to_c.py example_flowchart.mmd output.c")
        print("\nIf output file is not specified, it will be auto-generated from input filename.")
        sys.exit(1)
    
    input_file = sys.argv[1]
    
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    else:
        base_name = os.path.splitext(input_file)[0]
        output_file = f"{base_name}.c"
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            mermaid_text = f.read()
        
        c_code = convert_flowchart_to_c(mermaid_text)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(c_code)
        
        print(f"✓ Successfully converted flowchart to C code")
        print(f"✓ Input:  {input_file}")
        print(f"✓ Output: {output_file}")
        print(f"\nTo compile and run:")
        print(f"  gcc {output_file} -o program && ./program")
    
    except FileNotFoundError:
        print(f"✗ Error: File '{input_file}' not found")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
