#!/usr/bin/env python3
"""Simple test to debug the converter step by step"""

from mermaid_syntax import MermaidSyntaxParser
from flowchart_to_c import CCodeGenerator

# Simple test case
test_mermaid = """
flowchart TD
    Start([Start]) --> A[x = 10]
    A --> B{x > 5?}
    B -->|Yes| C[result = x * 2]
    B -->|No| D[result = 0]
    C --> End([End])
    D --> End
"""

print("Test Mermaid:")
print(test_mermaid)
print("\n" + "="*60 + "\n")

# Parse
parser = MermaidSyntaxParser()
nodes = parser.parse(test_mermaid)

print(f"Parsed {len(nodes)} nodes:")
for node_id, node in nodes.items():
    print(f"  {node_id}: {node.shape.value} ({node.type.value}) - '{node.label}'")
    if node.connections:
        for target_id, condition, link_type in node.connections:
            cond_str = f" [{condition}]" if condition else ""
            print(f"    --> {target_id}{cond_str}")

start_node = parser.get_start_node()
print(f"\nStart node: {start_node}")

print("\n" + "="*60 + "\n")

# Generate
generator = CCodeGenerator(nodes, start_node)
c_code = generator.generate()

print("Generated C code:")
print(c_code)
