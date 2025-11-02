# Flowchart to C Code Converter - Examples

## Usage

### 1. Convert and automatically save .c file

```bash
# Automatically create output.c from input.mmd
python scripts/flowchart_to_c.py examples/example1_simple.mmd
# Output: examples/example1_simple.c
```

### 2. Specify output file name

```bash
python scripts/flowchart_to_c.py examples/example1_simple.mmd my_program.c
```

### 3. Test all examples

```bash
# Only display results
python scripts/test_converter.py

# Save all outputs to .c files
python scripts/test_converter.py --save
```

### 4. Compile and run C code

```bash
gcc examples/example1_simple.c -o program
./program
```

## Examples

### Example 1: Simple If-Else
File: `example1_simple.mmd`

A simple flowchart with an if-else statement:
- Assign x = 10
- Check x > 5
- If true: result = x * 2
- If false: result = 0
- Print the result

Run:
```bash
python scripts/flowchart_to_c.py examples/example1_simple.mmd
gcc examples/example1_simple.c -o example1 && ./example1
```

### Example 2: Loop
File: `example2_loop.mmd`

Flowchart with a loop:
- Initialize i = 0, sum = 0
- Loop while i < 10
- Accumulate sum = sum + i
- Increment i
- Print the total

Run:
```bash
python scripts/flowchart_to_c.py examples/example2_loop.mmd
gcc examples/example2_loop.c -o example2 && ./example2
```

### Example 3: Nested Conditions
File: `example3_nested.mmd`

Flowchart with nested conditions:
- Assign x = 15
- Check x > 10
  - If true: check x > 20
    - If true: result = 3
    - If false: result = 2
  - If false: result = 1
- Print the result

Run:
```bash
python scripts/flowchart_to_c.py examples/example3_nested.mmd
gcc examples/example3_nested.c -o example3 && ./example3
```

### Example 7: Function Calls

File: `example7_functions.mmd`

Flowchart with function calls:
- Initialize a = 5, b = 10
- Call function: result = calculate_sum(a, b)
- Check result > 10
  - If true: call print_result()
  - If false: result = 0

Function call syntax:
- `Call function_name` - Call a function with no parameters
- `function_name(arg1, arg2)` - Call a function with parameters
- `result = function_name(arg1, arg2)` - Call a function and store the result

Run:
```bash
python scripts/flowchart_to_c.py examples/example7_functions.mmd
# Code will automatically generate function prototypes
```

## Supported Mermaid Syntax

Based on the official documentation: https://mermaid.js.org/syntax/flowchart.html

### Node Shapes

- `[text]` - Rectangle (process/statement)
- `(text)` - Round edges
- `([text])` - Stadium shape
- `[[text]]` - Subroutine
- `[(text)]` - Cylindrical (database)
- `((text))` - Circle (start/end)
- `{text}` - Rhombus (decision)
- `{{text}}` - Hexagon
- `[/text/]` - Parallelogram (I/O)
- `[\text\]` - Parallelogram alt
- `[/text\]` - Trapezoid
- `[\text/]` - Trapezoid alt
- `(((text)))` - Double circle

### Link Types

- `-->` - Arrow link
- `---` - Open link (line)
- `-.->` - Dotted link
- `==>` - Thick link
- `--o` - Circle edge
- `--x` - Cross edge

### Link Labels

```mermaid
A --> |Yes| B
A --> |No| C
```

### Direction

```mermaid
flowchart TD  # Top to bottom
flowchart LR  # Left to right
flowchart BT  # Bottom to top
flowchart RL  # Right to left
```

### Subgraphs

```mermaid
flowchart TD
    subgraph sub1[Subgraph Title]
        A[Node 1]
        B[Node 2]
    end
    A --> B
```

### Supported Statements:
- Assignment: `x = 10`, `result = x * 2`
- Print: `Print x`, `Print result`
- Input: `Input x`, `Read value`

### Supported Conditions:
- Comparison: `x > 5`, `i < 10`, `x == 0`
- Operators: `>`, `<`, `>=`, `<=`, `==`, `!=`

## Create your own flowchart

1. Create a new `.mmd` file
2. Start with `flowchart TD`
3. Define nodes and connections
4. Run the converter

Example:
```mermaid
flowchart TD
    A[Start] --> B[Your code here]
    B --> C{Condition?}
    C -->|Yes| D[Action 1]
    C -->|No| E[Action 2]
    D --> F[End]
    E --> F
```

## Features

- ✓ Automatically exports to .c file
- ✓ Automatically generates file name from input (example.mmd → example.c)
- ✓ Supports if/else, loops, nested conditions
- ✓ Automatically declares variables
- ✓ Converts Print/Input statements
- ✓ Generates standard C code that compiles immediately
- ✓ Full support for Mermaid syntax (shapes, links, directions)
- ✓ Flowchart validation (detects structural errors)
- ✓ Supports embedded types (uint8_t, uint16_t, uint32_t, u8/U8, u16/U16, u32/U32)
- ✓ Supports embedded operations (GPIO_PIN_SET, GPIO_PIN_RESET, delay_ms, delay_us)
- ✓ Supports function calls and auto-generates prototypes
- ✓ Modular architecture, easy to maintain and test

## Current Limitations

- Arrays and pointers not supported yet
- Function definitions not supported (only prototypes and calls)
- For loops not supported (only while)
