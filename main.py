import os
import subprocess
import sys

from compiler import scanner
from parser import Parser
from semantic import SemanticAnalyzer, SemanticError
from code_generator import CodeGenerator


def read_source_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def write_cpp_file(path, code):
    with open(path, "w", encoding="utf-8") as f:
        f.write(code)


def remove_old_executable(output_path):
    exe_path = output_path + ".exe" if os.name == "nt" else output_path

    if os.path.exists(exe_path):
        try:
            os.remove(exe_path)
        except PermissionError:
            print(f"Error: '{exe_path}' is currently running or locked.")
            print("Close the running program, then try again.")
            return False

    return True


def compile_cpp(source_path, output_path):
    print("\nCompiling generated C++ code...")

    result = subprocess.run(
        ["g++", source_path, "-o", output_path],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print("\nC++ Compilation Error:")
        print(result.stderr)
        return False

    print("C++ compilation completed successfully.")
    return True


def run_executable(output_path):
    exe_path = output_path + ".exe" if os.name == "nt" else output_path
    exe_abs_path = os.path.abspath(exe_path)

    if not os.path.exists(exe_abs_path):
        print(f"Error: executable '{exe_abs_path}' not found.")
        return

    print("\nRunning generated program...")
    print("--------------------------")
    sys.stdout.flush()

    try:
        subprocess.run([exe_abs_path], check=False)
    except KeyboardInterrupt:
        print("\nProgram stopped by user.")

    print("--------------------------")
    print("Program finished.")


def main():
    source_path = sys.argv[1] if len(sys.argv) > 1 else "test.ws"
    cpp_path = "output.cpp"
    exe_path = "output"

    try:
        code = read_source_file(source_path)

        print("Scanning...")
        tokens = scanner(code)

        print("Parsing...")
        parser = Parser(tokens)
        syntax_tree = parser.parse()

        print("Semantic analysis...")
        analyzer = SemanticAnalyzer()
        analyzer.analyze(syntax_tree)
        print("Semantic analysis completed successfully.")

        print("Generating C++ code...")
        generator = CodeGenerator()
        cpp_code = generator.generate(syntax_tree)

        write_cpp_file(cpp_path, cpp_code)
        print(f"C++ code generated successfully in '{cpp_path}'.")

        if not remove_old_executable(exe_path):
            sys.exit(1)

        if compile_cpp(cpp_path, exe_path):
            run_executable(exe_path)

    except FileNotFoundError:
        print(f"Error: file '{source_path}' not found.")

    except SyntaxError as e:
        print(e)

    except SemanticError as e:
        print(e)

    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
