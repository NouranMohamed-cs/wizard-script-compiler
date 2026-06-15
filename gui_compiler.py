import os
import subprocess
import tkinter as tk
from tkinter import scrolledtext, messagebox
from contextlib import redirect_stdout
from io import StringIO

from compiler import scanner
from parser import Parser
from semantic import SemanticAnalyzer, SemanticError
from code_generator import CodeGenerator


class WizardCompilerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Wizard Script Compiler")
        self.root.geometry("1240x820")
        self.root.minsize(1050, 760)

        self.bg = "#160303"
        self.panel = "#2A0707"
        self.panel_light = "#3E0B0B"
        self.panel_soft = "#240606"
        self.gold = "#D4AF37"
        self.gold_dark = "#9C7418"
        self.text = "#F7E9D0"
        self.muted = "#D8C48A"
        self.editor_bg = "#090909"
        self.editor_fg = "#F8F8F2"
        self.input_bg = "#0B0B0B"
        self.success = "#7CFC90"

        self.root.configure(bg=self.bg)

        self.ws_path = "gui_temp.ws"
        self.generated_path = "gui_output.cpp"
        self.exe_path = "gui_output.exe" if os.name == "nt" else "gui_output"

        self.build_ui()

    def make_button(self, parent, text, command, is_run=False):
        if is_run:
            return tk.Button(
                parent,
                text=text,
                command=command,
                font=("Georgia", 15, "bold"),
                bg="#B22222",
                fg="white",
                activebackground="#FF4500",
                activeforeground="white",
                relief=tk.RAISED,
                bd=4,
                padx=34,
                pady=8,
                cursor="hand2",
            )

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Georgia", 10, "bold"),
            bg=self.panel_light,
            fg=self.gold,
            activebackground=self.gold_dark,
            activeforeground="white",
            relief=tk.RAISED,
            bd=2,
            padx=16,
            pady=7,
            cursor="hand2",
        )

    def build_ui(self):
        header = tk.Frame(self.root, bg=self.bg)
        header.pack(fill=tk.X, pady=(8, 2))

        tk.Label(
            header,
            text="✦ ─── ✧ Hogwarts Coding Lab • Dark Arts Compiler Room ✧ ─── ✦",
            font=("Georgia", 9, "bold"),
            bg=self.bg,
            fg=self.muted,
        ).pack()

        tk.Label(
            header,
            text="⚡ Wizard Script Compiler 🪄",
            font=("Georgia", 28, "bold"),
            bg=self.bg,
            fg=self.gold,
        ).pack()

        tk.Label(
            header,
            text='"Write code like a wizard."',
            font=("Georgia", 13, "italic"),
            bg=self.bg,
            fg=self.text,
        ).pack(pady=(0, 5))

        houses = tk.Frame(header, bg=self.bg)
        houses.pack(pady=(0, 6))

        for house, color in [
            ("🦁 Gryffindor", "#FFB3A7"),
            ("🦡 Hufflepuff", "#FFD966"),
            ("🦅 Ravenclaw", "#9FC5E8"),
            ("🐍 Slytherin", "#93C47D"),
        ]:
            tk.Label(
                houses,
                text=house,
                font=("Georgia", 9, "bold"),
                bg=self.panel_light,
                fg=color,
                padx=10,
                pady=3,
                relief=tk.GROOVE,
                bd=1,
            ).pack(side=tk.LEFT, padx=4)

        button_row = tk.Frame(self.root, bg=self.bg)
        button_row.pack(fill=tk.X, padx=12, pady=(0, 8))

        center_buttons = tk.Frame(button_row, bg=self.bg)
        center_buttons.pack(anchor="center")

        self.make_button(center_buttons, "📜 Load Sample", self.load_sample).pack(side=tk.LEFT, padx=6)
        self.make_button(center_buttons, "🧹 Clear Output", self.clear_output).pack(side=tk.LEFT, padx=6)
        self.make_button(center_buttons, "⚡ RUN CODE", self.run_code, is_run=True).pack(side=tk.LEFT, padx=14)
        self.make_button(center_buttons, "❌ Exit", self.root.destroy).pack(side=tk.LEFT, padx=6)

        main = tk.Frame(self.root, bg=self.bg)
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=(2, 8))

        sidebar = tk.Frame(main, bg=self.panel, bd=2, relief=tk.GROOVE, width=195)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 8))
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="📖 Spell Book",
            font=("Georgia", 13, "bold"),
            bg=self.panel,
            fg=self.gold,
        ).pack(anchor="w", padx=12, pady=(14, 8))

        keyword_box = tk.Frame(sidebar, bg=self.panel_soft, bd=1, relief=tk.GROOVE)
        keyword_box.pack(fill=tk.X, padx=10, pady=(0, 14))

        keywords = [
            ("🏰", "hogwarts", "main"),
            ("🪄", "spell", "function"),
            ("💬", "say", "output"),
            ("👂", "hear", "input"),
            ("⚡", "ifmagic", "if"),
            ("🔁", "repeat", "for loop"),
            ("↩", "returnspell", "return"),
            ("☀", "lumos", "true"),
            ("🌑", "nox", "false"),
        ]

        for icon, kw, meaning in keywords:
            row = tk.Frame(keyword_box, bg=self.panel_soft)
            row.pack(fill=tk.X, padx=6, pady=3)

            tk.Label(row, text=icon, bg=self.panel_soft, fg=self.gold, width=2).pack(side=tk.LEFT)

            tk.Label(
                row,
                text=kw,
                bg=self.panel_soft,
                fg="#7CFC90",
                font=("Consolas", 9, "bold"),
                width=12,
                anchor="w",
            ).pack(side=tk.LEFT)

            tk.Label(
                row,
                text=meaning,
                bg=self.panel_soft,
                fg=self.text,
                font=("Georgia", 8),
                anchor="w",
            ).pack(side=tk.LEFT)

        tk.Label(
            sidebar,
            text="🔑 Data Types",
            font=("Georgia", 12, "bold"),
            bg=self.panel,
            fg=self.gold,
        ).pack(anchor="w", padx=12, pady=(5, 6))

        data_box = tk.Frame(sidebar, bg=self.panel_soft, bd=1, relief=tk.GROOVE)
        data_box.pack(fill=tk.X, padx=10)

        data_types = [
            ("wand", "integer"),
            ("potion", "float"),
            ("magicword", "string"),
            ("charm", "boolean"),
        ]

        for dtype, meaning in data_types:
            row = tk.Frame(data_box, bg=self.panel_soft)
            row.pack(fill=tk.X, padx=8, pady=2)

            tk.Label(
                row,
                text=dtype,
                bg=self.panel_soft,
                fg=self.text,
                font=("Consolas", 8, "bold"),
                width=10,
                anchor="w",
            ).pack(side=tk.LEFT)

            tk.Label(
                row,
                text=f"→ {meaning}",
                bg=self.panel_soft,
                fg=self.text,
                font=("Georgia", 8),
                anchor="w",
            ).pack(side=tk.LEFT)

        tk.Label(
            sidebar,
            text="☟ Tip\nRun the sample first, then edit it.",
            font=("Georgia", 8),
            bg=self.panel,
            fg=self.text,
            justify=tk.LEFT,
        ).pack(side=tk.BOTTOM, anchor="w", padx=12, pady=14)

        center = tk.Frame(main, bg=self.panel, bd=2, relief=tk.GROOVE)
        center.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        center.grid_rowconfigure(1, weight=1)
        center.grid_rowconfigure(4, weight=0)
        center.grid_columnconfigure(0, weight=1)

        tk.Label(
            center,
            text="📜 Wizard Script Code (.ws)",
            font=("Georgia", 12, "bold"),
            bg=self.panel,
            fg=self.gold,
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 5))

        self.code_editor = scrolledtext.ScrolledText(
            center,
            font=("Consolas", 12),
            wrap=tk.NONE,
            bg=self.editor_bg,
            fg=self.editor_fg,
            insertbackground=self.gold,
            selectbackground="#5A1E1E",
            relief=tk.FLAT,
            padx=10,
            pady=10,
        )
        self.code_editor.grid(row=1, column=0, sticky="nsew", padx=10)

        status_bar = tk.Frame(center, bg=self.panel_light, height=25)
        status_bar.grid(row=2, column=0, sticky="ew", padx=10)
        status_bar.grid_propagate(False)

        tk.Label(
            status_bar,
            text="🪄 Ready to cast code",
            bg=self.panel_light,
            fg=self.gold,
            font=("Georgia", 8),
        ).pack(side=tk.LEFT, padx=8)

        tk.Label(
            status_bar,
            text="Wizard Script v1.0",
            bg=self.panel_light,
            fg=self.gold,
            font=("Georgia", 8, "bold"),
        ).pack(side=tk.RIGHT, padx=8)

        tk.Label(
            center,
            text="🪄 Program Input",
            font=("Georgia", 12, "bold"),
            bg=self.panel,
            fg=self.gold,
        ).grid(row=3, column=0, sticky="w", padx=12, pady=(8, 3))

        self.input_box = scrolledtext.ScrolledText(
            center,
            font=("Consolas", 11),
            height=5,
            wrap=tk.WORD,
            bg=self.input_bg,
            fg=self.editor_fg,
            insertbackground=self.gold,
            relief=tk.FLAT,
            padx=10,
            pady=8,
        )
        self.input_box.grid(row=4, column=0, sticky="ew", padx=10, pady=(0, 10))

        right = tk.Frame(main, bg=self.panel, bd=2, relief=tk.GROOVE, width=385)
        right.pack(side=tk.RIGHT, fill=tk.BOTH)
        right.pack_propagate(False)

        tk.Label(
            right,
            text="🔮 Crystal Ball Output",
            font=("Georgia", 12, "bold"),
            bg=self.panel,
            fg=self.gold,
        ).pack(anchor="w", padx=12, pady=(10, 5))

        self.output_box = scrolledtext.ScrolledText(
            right,
            font=("Consolas", 12),
            wrap=tk.WORD,
            bg="#050505",
            fg=self.success,
            insertbackground=self.gold,
            relief=tk.FLAT,
            padx=10,
            pady=10,
            state=tk.DISABLED,
        )
        self.output_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    def write_output(self, text=""):
        self.output_box.config(state=tk.NORMAL)
        self.output_box.insert(tk.END, text + "\n")
        self.output_box.config(state=tk.DISABLED)
        self.output_box.see(tk.END)

    def clear_output(self):
        self.output_box.config(state=tk.NORMAL)
        self.output_box.delete("1.0", tk.END)
        self.output_box.config(state=tk.DISABLED)

    def load_sample(self):
        sample_code = """wand hogwarts() {
    magicword name;
    say "Enter your name:";
    hear name;

    wand x = 10;
    wand y = 20;

    ifmagic (x < y) {
        say "Magic works!";
    } otherwise {
        say "Try again!";
    }

    returnspell 0;
}
"""

        sample_input = "Harry\n"

        self.code_editor.delete("1.0", tk.END)
        self.code_editor.insert(tk.END, sample_code)

        self.input_box.delete("1.0", tk.END)
        self.input_box.insert(tk.END, sample_input)

    def get_program_input(self):
        program_input = self.input_box.get("1.0", "end-1c")

        if program_input and not program_input.endswith("\n"):
            program_input += "\n"

        return program_input

    def remove_old_executable(self):
        if os.path.exists(self.exe_path):
            try:
                os.remove(self.exe_path)
            except PermissionError:
                self.write_output("Error: previous program is still running or locked.")
                self.write_output("Close it first, then run again.")
                return False

        return True

    def compile_generated_program(self):
        result = subprocess.run(
            ["g++", self.generated_path, "-o", self.exe_path],
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            self.write_output()
            self.write_output("Compilation Error:")
            self.write_output(result.stderr.rstrip())
            return False

        return True

    def execute_program(self, program_input):
        result = subprocess.run(
            [os.path.abspath(self.exe_path)],
            input=program_input,
            capture_output=True,
            text=True,
        )

        self.write_output()
        self.write_output("Program Output:")
        self.write_output("--------------------------")

        if result.stdout.strip():
            self.write_output(result.stdout.rstrip())
        else:
            self.write_output("(No output)")

        if result.stderr.strip():
            self.write_output()
            self.write_output("Runtime Error:")
            self.write_output(result.stderr.rstrip())

        self.write_output("--------------------------")
        self.write_output("Program finished.")

    def run_code(self):
        self.clear_output()

        source_code = self.code_editor.get("1.0", "end-1c").strip()
        program_input = self.get_program_input()

        if not source_code:
            messagebox.showwarning("Empty Code", "Please write code first.")
            return

        try:
            self.write_output("Running Wizard Script...")
            self.write_output("--------------------------")

            with open(self.ws_path, "w", encoding="utf-8") as f:
                f.write(source_code)

            self.write_output("Scanning...")
            tokens = scanner(source_code)

            self.write_output("Parsing...")
            parser_output = StringIO()

            with redirect_stdout(parser_output):
                parser = Parser(tokens)
                syntax_tree = parser.parse()

            parser_message = parser_output.getvalue().strip()
            if parser_message:
                self.write_output(parser_message)

            self.write_output("Semantic analysis...")
            analyzer = SemanticAnalyzer()
            analyzer.analyze(syntax_tree)
            self.write_output("Semantic analysis completed successfully.")

            self.write_output("Generating program...")
            generator = CodeGenerator()
            generated_code = generator.generate(syntax_tree)

            with open(self.generated_path, "w", encoding="utf-8") as f:
                f.write(generated_code)

            if not self.remove_old_executable():
                return

            self.write_output("Compiling program...")
            if not self.compile_generated_program():
                return

            self.write_output("Compilation completed successfully.")

            self.write_output("Executing program...")
            self.execute_program(program_input)

        except SyntaxError as e:
            self.write_output()
            self.write_output("Syntax Error:")
            self.write_output(str(e))

        except SemanticError as e:
            self.write_output()
            self.write_output("Semantic Error:")
            self.write_output(str(e))

        except FileNotFoundError:
            self.write_output()
            self.write_output("Error:")
            self.write_output("Compiler tool not found. Make sure g++ works in this terminal.")

        except Exception as e:
            self.write_output()
            self.write_output("Unexpected Error:")
            self.write_output(str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = WizardCompilerGUI(root)
    root.mainloop()