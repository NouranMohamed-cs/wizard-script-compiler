# Wizard Script Compiler 🪄

A magic-themed compiler project for a custom programming language called **Wizard Script**. The compiler performs lexical analysis, parsing, semantic analysis, and C++ code generation, then compiles and runs the generated C++ program.

The project also includes a Tkinter desktop GUI that lets users write Wizard Script code, provide program input, compile it, and view the output in one interface.

## Demo

```ws
wand spell multiply(wand a, wand b) {
    returnspell a * b;
}

wand hogwarts() {
    wand num1 = 5;
    wand num2 = 4;

    wand result;
    result = multiply(num1, num2);

    say "Result:";
    say result;

    ifmagic (result > 10) {
        say "Powerful spell!";
    }
    otherwise {
        say "Weak spell!";
    }

    returnspell 0;
}
```

Generated C++ output:

```cpp
#include <iostream>
#include <string>
using namespace std;

int multiply(int a, int b) {
    return (a * b);
}

int main() {
    int num1 = 5;
    int num2 = 4;
    int result;
    result = multiply(num1, num2);
    cout << "Result:" << endl;
    cout << result << endl;
    if ((result > 10)) {
        cout << "Powerful spell!" << endl;
    } else {
        cout << "Weak spell!" << endl;
    }
    return 0;
}
```

## Features

- Custom lexical scanner for keywords, identifiers, literals, operators, symbols, and comments.
- Recursive-descent parser that builds a syntax tree.
- Semantic analyzer with scoped symbol tables.
- Type checking for arithmetic, comparison, logical operations, assignment, function calls, and return statements.
- Code generator that maps Wizard Script syntax to valid C++.
- CLI compiler pipeline: scan → parse → semantic analysis → generate C++ → compile → run.
- Tkinter GUI with code editor, sample loader, input box, and output panel.

## Language Keywords

| Wizard Script | Meaning |
|---|---|
| `hogwarts` | Main function |
| `spell` | Function declaration |
| `returnspell` | Return statement |
| `say` | Output |
| `hear` | Input |
| `ifmagic` | If statement |
| `otherwise` | Else block |
| `whilemagic` | While loop |
| `repeat` | For loop |
| `lumos` | Boolean true |
| `nox` | Boolean false |

## Data Types

| Wizard Script | C++ Equivalent |
|---|---|
| `wand` | `int` |
| `potion` | `double` |
| `magicword` | `string` |
| `charm` | `bool` |

## Project Structure

```text
wizard-script-compiler/
├── compiler.py              # Lexical scanner
├── parser.py                # Recursive-descent parser and syntax tree nodes
├── semantic.py              # Semantic analyzer and symbol table
├── code_generator.py        # C++ code generator
├── main.py                  # CLI compiler runner
├── gui_compiler.py          # Tkinter desktop GUI
├── test.ws                  # Default sample program
├── examples/
│   ├── multiply.ws
│   └── add.ws
├── docs/
│   └── WIZARD_SCRIPT_LANGUAGE.md
├── screenshots/
│   └── .gitkeep
├── .github/workflows/ci.yml
├── .gitignore
├── LICENSE
└── requirements.txt
```

## Requirements

- Python 3.10+
- `g++` compiler installed and available in your terminal PATH
- Tkinter for the GUI version. Tkinter is included with many Python installations, but on Linux you may need to install it separately.

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/wizard-script-compiler.git
cd wizard-script-compiler
```

No external Python packages are required.

## Run from CLI

Run the default sample:

```bash
python main.py
```

Run a custom Wizard Script file:

```bash
python main.py examples/add.ws
```

The compiler will generate `output.cpp`, compile it using `g++`, and execute the generated program.

## Run the GUI

```bash
python gui_compiler.py
```

Use **Load Sample**, edit the code if needed, add input in the input box, then click **RUN CODE**.

## Example Output

```text
Scanning...
Parsing...
Syntax is correct!
Semantic analysis...
Semantic analysis completed successfully.
Generating C++ code...
C++ code generated successfully in 'output.cpp'.

Compiling generated C++ code...
C++ compilation completed successfully.

Running generated program...
--------------------------
Result:
20
Powerful spell!
--------------------------
Program finished.
```

## How It Works

1. **Scanner** converts source code into tokens.
2. **Parser** checks grammar rules and builds a syntax tree.
3. **Semantic Analyzer** validates declarations, scopes, types, function calls, and return types.
4. **Code Generator** converts the syntax tree into C++ code.
5. **Runner** compiles and executes the generated C++ file.

## Future Improvements

- Add unit tests for scanner, parser, semantic analyzer, and code generator.
- Add better lexical error messages for invalid characters.
- Add arrays and strings operations.
- Add syntax highlighting in the GUI editor.
- Add save/open file support in the GUI.
- Package the GUI as a desktop executable.

## License

This project is licensed under the MIT License.
