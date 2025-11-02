#!/usr/bin/env python3
"""
Test script for flowchart to C converter
Run all examples and display results
"""

import os
import sys
from flowchart_to_c import convert_flowchart_to_c


def test_example(example_file: str, save_output: bool = False):
    """Test a single example file"""
    print(f"\n{'='*60}")
    print(f"Testing: {example_file}")
    print('='*60)
    
    try:
        with open(example_file, 'r', encoding='utf-8') as f:
            mermaid_text = f.read()
        
        print("\n--- Input Mermaid Flowchart ---")
        print(mermaid_text)
        
        c_code = convert_flowchart_to_c(mermaid_text)
        
        print("\n--- Generated C Code ---")
        print(c_code)
        
        if save_output:
            base_name = os.path.splitext(example_file)[0]
            output_file = f"{base_name}.c"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(c_code)
            print(f"\n✓ Saved to: {output_file}")
        
        print("\n✓ Conversion successful!")
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

 
def main():
    """Run all tests"""
    save_output = '--save' in sys.argv or '-s' in sys.argv
    
    examples_dir = "examples"
    
    if not os.path.exists(examples_dir):
        print(f"Error: '{examples_dir}' directory not found")
        sys.exit(1)
    
    # Find all .mmd files
    example_files = [
        os.path.join(examples_dir, f) 
        for f in os.listdir(examples_dir) 
        if f.endswith('.mmd')
    ]
    
    if not example_files:
        print(f"No .mmd files found in '{examples_dir}'")
        sys.exit(1)
    
    print(f"Found {len(example_files)} example(s)")
    if save_output:
        print("Mode: Saving output to .c files")
    
    results = []
    for example_file in sorted(example_files):
        success = test_example(example_file, save_output)
        results.append((example_file, success))
    
    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print('='*60)
    
    for example_file, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status}: {os.path.basename(example_file)}")
    
    passed = sum(1 for _, success in results if success)
    print(f"\nTotal: {passed}/{len(results)} passed")
    
    if not save_output:
        print("\nTip: Use --save or -s flag to export .c files")
        print("     python test_converter.py --save")


if __name__ == "__main__":
    main()
