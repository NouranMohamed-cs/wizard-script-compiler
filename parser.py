from dataclasses import dataclass


# ==============================
# Syntax Tree Node
# ==============================

@dataclass
class STNode:
    type: str
    value: str = ""
    dtype: str = ""
    children: list = None

    def __post_init__(self):
        if self.children is None:
            self.children = []


# ==============================
# Parser
# ==============================

class Parser:

    def __init__(self, tokens):
        self.tokens = tokens + [{"token": "EOF", "lexeme": "", "line": tokens[-1]["line"] if tokens else 1}]
        self.index = 0
        self.st_root = STNode("Program")

    def current_token(self):
        return self.tokens[self.index]

    def peek(self):
        if self.index + 1 < len(self.tokens):
            return self.tokens[self.index + 1]
        return {"token": "EOF"}

    def match(self, expected):
        token = self.current_token()

        if token["token"] == expected:
            self.index += 1
            return token

        raise SyntaxError(
            f"[Syntax Error] Expected {expected}, "
            f"but found {token['token']} ('{token['lexeme']}') "
            f"at line {token['line']}"
        )

    def parse(self):
        node = self.Program()
        self.match("EOF")
        self.st_root.children.append(node)
        print("Syntax is correct!")
        return self.st_root

    def Program(self):
        node = STNode("Program")

        while self.current_token()["token"] in ["INT_TYPE", "FLOAT_TYPE", "STRING_TYPE", "BOOL_TYPE"] and \
                self.peek()["token"] == "FUNCTION":
            node.children.append(self.Function())

        node.children.append(self.MainFunction())
        return node

    def MainFunction(self):
        node = STNode("MainFunction")

        node.children.append(self.Type())
        self.match("MAIN")
        self.match("LEFT_PAREN")
        self.match("RIGHT_PAREN")

        node.children.append(self.Block())
        return node

    def Function(self):
        node = STNode("Function")

        node.children.append(self.Type())
        self.match("FUNCTION")

        name = self.match("IDENTIFIER")
        node.children.append(STNode("IDENTIFIER", name["lexeme"], name["line"]))

        self.match("LEFT_PAREN")
        node.children.append(self.Parameters())
        self.match("RIGHT_PAREN")

        node.children.append(self.Block())
        return node

    def Parameters(self):
        node = STNode("Parameters")

        if self.current_token()["token"] in ["INT_TYPE", "FLOAT_TYPE", "STRING_TYPE", "BOOL_TYPE"]:
            node.children.append(self.ParamList())

        return node

    def ParamList(self):
        node = STNode("ParamList")

        node.children.append(self.Type())

        ident = self.match("IDENTIFIER")
        node.children.append(STNode("IDENTIFIER", ident["lexeme"], ident["line"]))

        while self.current_token()["token"] == "COMMA":
            self.match("COMMA")
            node.children.append(self.Type())

            ident = self.match("IDENTIFIER")
            node.children.append(STNode("IDENTIFIER", ident["lexeme"], ident["line"]))

        return node

    def Type(self):
        token = self.current_token()

        if token["token"] in ["INT_TYPE", "FLOAT_TYPE", "STRING_TYPE", "BOOL_TYPE"]:
            self.match(token["token"])
            return STNode("Type", token["lexeme"])

        raise SyntaxError(
            f"[Syntax Error] Expected data type at line {token['line']}"
        )

    def Block(self):
        node = STNode("Block")

        self.match("LEFT_BRACE")

        while self.current_token()["token"] != "RIGHT_BRACE":
            node.children.append(self.Statement())

        self.match("RIGHT_BRACE")
        return node

    def Statement(self):
        token = self.current_token()["token"]

        if token in ["INT_TYPE", "FLOAT_TYPE", "STRING_TYPE", "BOOL_TYPE"]:
            return self.Declaration()

        elif token == "IDENTIFIER":
            node = self.Assignment()
            self.match("SEMICOLON")
            return node

        elif token == "IF":
            return self.IfStatement()

        elif token == "WHILE":
            return self.WhileStatement()

        elif token == "FOR":
            return self.ForStatement()

        elif token == "RETURN":
            node = self.ReturnStatement()
            self.match("SEMICOLON")
            return node

        elif token in ["OUTPUT", "INPUT"]:
            node = self.IOStatement()
            self.match("SEMICOLON")
            return node

        else:
            node = self.Expression()
            self.match("SEMICOLON")
            return node

    def Declaration(self):
        node = STNode("Declaration")

        node.children.append(self.Type())

        ident = self.match("IDENTIFIER")
        node.children.append(STNode("IDENTIFIER", ident["lexeme"], ident["line"]))

        if self.current_token()["token"] == "ASSIGN":
            assign = self.match("ASSIGN")
            node.children.append(STNode("ASSIGN", assign["lexeme"]))
            node.children.append(self.Expression())

        self.match("SEMICOLON")
        return node

    def Assignment(self):
        node = STNode("Assignment")

        ident = self.match("IDENTIFIER")
        node.children.append(STNode("IDENTIFIER", ident["lexeme"], ident["line"]))

        self.match("ASSIGN")

        node.children.append(self.Expression())
        return node

    def IfStatement(self):
        node = STNode("IfStatement")

        self.match("IF")
        self.match("LEFT_PAREN")

        node.children.append(self.Expression())

        self.match("RIGHT_PAREN")
        node.children.append(self.Block())

        if self.current_token()["token"] == "ELSE":
            self.match("ELSE")
            node.children.append(self.Block())

        return node

    def WhileStatement(self):
        node = STNode("WhileStatement")

        self.match("WHILE")
        self.match("LEFT_PAREN")

        node.children.append(self.Expression())

        self.match("RIGHT_PAREN")
        node.children.append(self.Block())

        return node

    def ForStatement(self):
        node = STNode("ForStatement")

        self.match("FOR")
        self.match("LEFT_PAREN")

        if self.current_token()["token"] in ["INT_TYPE", "FLOAT_TYPE", "STRING_TYPE", "BOOL_TYPE"]:
            init_node = STNode("Declaration")

            init_node.children.append(self.Type())

            ident = self.match("IDENTIFIER")
            init_node.children.append(STNode("IDENTIFIER", ident["lexeme"], ident["line"]))

            if self.current_token()["token"] == "ASSIGN":
                assign = self.match("ASSIGN")
                init_node.children.append(STNode("ASSIGN", assign["lexeme"]))
                init_node.children.append(self.Expression())

            node.children.append(init_node)
        else:
            node.children.append(self.Assignment())

        self.match("SEMICOLON")

        node.children.append(self.Expression())
        self.match("SEMICOLON")

        node.children.append(self.Assignment())

        self.match("RIGHT_PAREN")
        node.children.append(self.Block())

        return node

    def ReturnStatement(self):
        node = STNode("ReturnStatement")

        self.match("RETURN")
        node.children.append(self.Expression())

        return node

    def IOStatement(self):
        if self.current_token()["token"] == "OUTPUT":
            self.match("OUTPUT")

            node = STNode("IOStatement", "OUTPUT")
            node.children.append(self.Expression())
            return node

        elif self.current_token()["token"] == "INPUT":
            self.match("INPUT")

            node = STNode("IOStatement", "INPUT")
            ident = self.match("IDENTIFIER")
            node.children.append(STNode("IDENTIFIER", ident["lexeme"], ident["line"]))
            return node

    def Expression(self):
        return self.OrExpr()

    def OrExpr(self):
        node = self.AndExpr()

        while self.current_token()["token"] == "OR":
            op = self.match("OR")
            new_node = STNode("OR", op["lexeme"])
            new_node.children.append(node)
            new_node.children.append(self.AndExpr())
            node = new_node

        return node

    def AndExpr(self):
        node = self.EqualityExpr()

        while self.current_token()["token"] == "AND":
            op = self.match("AND")
            new_node = STNode("AND", op["lexeme"])
            new_node.children.append(node)
            new_node.children.append(self.EqualityExpr())
            node = new_node

        return node

    def EqualityExpr(self):
        node = self.RelExpr()

        while self.current_token()["token"] in ["EQUAL", "NOT_EQUAL"]:
            op = self.match(self.current_token()["token"])
            new_node = STNode("EqualityOp", op["lexeme"])
            new_node.children.append(node)
            new_node.children.append(self.RelExpr())
            node = new_node

        return node

    def RelExpr(self):
        node = self.AddExpr()

        while self.current_token()["token"] in ["LESS_THAN", "GREATER_THAN",
                                                "LESS_EQUAL", "GREATER_EQUAL"]:
            op = self.match(self.current_token()["token"])
            new_node = STNode("RelOp", op["lexeme"])
            new_node.children.append(node)
            new_node.children.append(self.AddExpr())
            node = new_node

        return node

    def AddExpr(self):
        node = self.MulExpr()

        while self.current_token()["token"] in ["PLUS", "MINUS"]:
            op = self.match(self.current_token()["token"])
            new_node = STNode("AddOp", op["lexeme"])
            new_node.children.append(node)
            new_node.children.append(self.MulExpr())
            node = new_node

        return node

    def MulExpr(self):
        node = self.UnaryExpr()

        while self.current_token()["token"] in ["MULTIPLY", "DIVIDE", "MOD"]:
            op = self.match(self.current_token()["token"])
            new_node = STNode("MulOp", op["lexeme"])
            new_node.children.append(node)
            new_node.children.append(self.UnaryExpr())
            node = new_node

        return node

    def UnaryExpr(self):
        if self.current_token()["token"] == "NOT":
            op = self.match("NOT")
            node = STNode("NOT", op["lexeme"])
            node.children.append(self.UnaryExpr())
            return node

        return self.Primary()

    def Primary(self):
        token = self.current_token()

        if token["token"] in ["INTEGER", "FLOAT", "STRING"]:
            self.match(token["token"])
            return STNode(token["token"], token["lexeme"])

        elif token["token"] == "IDENTIFIER":
            ident = self.match("IDENTIFIER")

            if self.current_token()["token"] == "LEFT_PAREN":
                node = STNode("FunctionCall", ident["lexeme"], ident["line"])

                self.match("LEFT_PAREN")

                if self.current_token()["token"] != "RIGHT_PAREN":
                    node.children.append(self.Expression())

                    while self.current_token()["token"] == "COMMA":
                        self.match("COMMA")
                        node.children.append(self.Expression())

                self.match("RIGHT_PAREN")
                return node

            return STNode("IDENTIFIER", ident["lexeme"], ident["line"])

        elif token["token"] in ["TRUE", "FALSE"]:
            self.match(token["token"])
            return STNode("BOOLEAN", token["lexeme"])

        elif token["token"] == "LEFT_PAREN":
            self.match("LEFT_PAREN")
            node = self.Expression()
            self.match("RIGHT_PAREN")
            return node

        raise SyntaxError(
            f"[Syntax Error] Unexpected token {token['token']} "
            f"('{token['lexeme']}') at line {token['line']}"
        )