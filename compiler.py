# compiler.py
import re

# =========================================
# Dictionaries
# =========================================

keyword_categories = {
    "hogwarts": "MAIN",
    "spell": "FUNCTION",
    "returnspell": "RETURN",

    "say": "OUTPUT",
    "hear": "INPUT",

    "ifmagic": "IF",
    "otherwise": "ELSE",
    "whilemagic": "WHILE",
    "repeat": "FOR",

    "lumos": "TRUE",
    "nox": "FALSE",

    "wand": "INT_TYPE",
    "potion": "FLOAT_TYPE",
    "magicword": "STRING_TYPE",
    "charm": "BOOL_TYPE",
}

operators_categories = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "MULTIPLY",
    "/": "DIVIDE",
    "%": "MOD",

    "=": "ASSIGN",
    "==": "EQUAL",
    "!=": "NOT_EQUAL",
    "<": "LESS_THAN",
    ">": "GREATER_THAN",
    "<=": "LESS_EQUAL",
    ">=": "GREATER_EQUAL",

    "&&": "AND",
    "||": "OR",
    "!": "NOT",
}

symbols_categories = {
    ";": "SEMICOLON",
    ",": "COMMA",
    "(": "LEFT_PAREN",
    ")": "RIGHT_PAREN",
    "{": "LEFT_BRACE",
    "}": "RIGHT_BRACE",
}

# =========================================
# Token patterns
# =========================================

token_patterns = [
    ("COMMENT", r"//.*"),
    ("STRING", r'"[^"\n]*"'),
    ("FLOAT", r"\d+\.\d+"),
    ("INTEGER", r"\d+"),
    ("OPERATOR", r"==|!=|<=|>=|\&\&|\|\||[+\-*/%=<>!]"),
    ("SYMBOL", r"[;,(){}]"),
    ("IDENTIFIER", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("WHITESPACE", r"[ \t\n]+"),
    ("UNKNOWN", r"."),
]

master_pattern = re.compile(
    "|".join(f"(?P<{name}>{pattern})" for name, pattern in token_patterns)
)

# =========================================
# Scanner
# =========================================

def scanner(code):
    tokens = []
    line = 1
    column = 1

    for match in master_pattern.finditer(code):
        token_type = match.lastgroup
        lexeme = match.group(token_type)

        start_line = line
        start_column = column

        newline_count = lexeme.count("\n")
        if newline_count > 0:
            line += newline_count
            column = len(lexeme) - lexeme.rfind("\n")
        else:
            column += len(lexeme)

        if token_type == "WHITESPACE" or token_type == "COMMENT":
            continue

        if token_type == "IDENTIFIER":
            if lexeme in keyword_categories:
                token_type = keyword_categories[lexeme]
            else:
                token_type = "IDENTIFIER"

        elif token_type == "OPERATOR":
            token_type = operators_categories.get(lexeme, "OPERATOR")

        elif token_type == "SYMBOL":
            token_type = symbols_categories.get(lexeme, "SYMBOL")

        elif token_type == "UNKNOWN":
            token_type = "LEXICAL_ERROR"

        tokens.append({
            "token": token_type,
            "lexeme": lexeme,
            "line": start_line,
            "column": start_column
        })

    return tokens


# =========================================
# Main Program
# =========================================

def main():
    file_path = "test.ws"

    with open(file_path, "r") as file:
        code = file.read()

    tokens = scanner(code)

    for token in tokens:
        print(token)


if __name__ == "__main__":
    main()