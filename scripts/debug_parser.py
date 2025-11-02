#!/usr/bin/env python3
"""Debug script to test Mermaid parser"""

import sys
from mermaid_syntax import MermaidSyntaxParser

def debug_parse(mermaid_file):
    """Parse and print graph structure for debugging"""
    print(f"\n{'='*60}")
    print(f"Debugging: {mermaid_file}")
    print(f"{'='*60}\n")
    
    with open(mermaid_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("Input content:")
    print(content)
    print(f"\n{'-'*60}\n")
    
    parser = MermaidSyntaxParser()
    nodes = parser.parse(content)
    
    print(f"Parsed {len(nodes)} nodes:")
    for node_id, node in nodes.items():
        print(f"  {node_id}: {node.shape.value} ({node.type.value}) - '{node.label}'")
    
    print(f"\nConnections:")
    edge_count = 0
    for node_id, node in nodes.items():
        for target_id, condition, link_type in node.connections:
            edge_count += 1
            cond_str = f" [{condition}]" if condition else ""
            print(f"  {node_id} --> {target_id}{cond_str} ({link_type.value})")
    
    print(f"\nTotal edges: {edge_count}")
    
    start_node = parser.get_start_node()
    print(f"\nStart node: {start_node}")
    
    # Check adjacency
    print(f"\nAdjacency list:")
    for node_id, node in nodes.items():
        if node.connections:
            targets = [target_id for target_id, _, _ in node.connections]
            print(f"  {node_id} -> {targets}")
    
    # Validation
    print(f"\nValidation:")
    warnings = parser.validate()
    if warnings:
        for warning in warnings:
            print(f"  {warning}")
    else:
        print("  No warnings")
    
    print(f"\n{'='*60}\n")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python debug_parser.py <mermaid_file>")
        sys.exit(1)
    
    for mermaid_file in sys.argv[1:]:
        try:
            debug_parse(mermaid_file)
        except Exception as e:
            print(f"Error parsing {mermaid_file}: {e}")
            import traceback
            traceback.print_exc()
