# ==============================
# Semantic Analysis 
# ==============================

class SemanticError(Exception):
    pass


# ==============================
# Symbol Entry (Metadata)
# ==============================
class Symbol:
    def __init__(self, name, dtype, kind, line, params=None, return_type=None):
        self.name = name
        self.dtype = dtype
        self.kind = kind  # variable / function
        self.line = line
        self.params = params or []
        self.return_type = return_type


# ==============================
# Symbol Table (Scopes Stack)
# ==============================
class SymbolTable:
    def __init__(self):
        self.scopes = [{}]

    def push_scope(self):
        self.scopes.append({})

    def pop_scope(self):
        if len(self.scopes) > 1:
            self.scopes.pop()
        else:
            print("Semantic Warning: Attempt to pop global scope ignored.")

    def declare(self, name, dtype, kind, line, params=None, return_type=None):
        current_scope = self.scopes[-1]

        if name in current_scope:
            raise SemanticError(
                f"[Line {line}] '{name}' already declared in this scope"
            )

        current_scope[name] = Symbol(
            name, dtype, kind, line, params, return_type
        )

    def lookup(self, name, line):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]

        raise SemanticError(f"[Line {line}] '{name}' is not declared")


# ==============================
# Semantic Analyzer
# ==============================
class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.current_function = None

    # ==============================
    # Check Type 
    # ==============================
    def check_type(self, data_type1, data_type2, operator):

        # =========================
        # Arithmetic Operators
        # =========================
        if operator in ["+", "-", "*", "/", "%", "arithmetic"]:
            if data_type1 == data_type2:
                return data_type1

            if (data_type1 == "wand" and data_type2 == "potion") or \
               (data_type1 == "potion" and data_type2 == "wand"):
                return "potion"

            raise SemanticError(
                f"Invalid arithmetic operation: {data_type1} {operator} {data_type2}"
            )

        # =========================
        # Comparison Operators
        # =========================
        elif operator in ["<", ">", "<=", ">=", "==", "!=", "comparison"]:
            if data_type1 == data_type2:
                return "charm"

            raise SemanticError(
                f"Invalid comparison: {data_type1} {operator} {data_type2}"
            )

        # =========================
        # Logical Operators
        # =========================
        elif operator in ["&&", "||", "logical"]:
            if data_type1 == "charm" and data_type2 == "charm":
                return "charm"

            raise SemanticError(
                f"Logical operations require boolean, got {data_type1} and {data_type2}"
            )

        # =========================
        # Assignment
        # =========================
        elif operator in ["=", "assignment"]:
            if data_type1 == data_type2:
                return data_type1

            if data_type1 == "potion" and data_type2 == "wand":
                return "potion"

            raise SemanticError(
                f"Cannot assign {data_type2} to {data_type1}"
            )

        # =========================
        # Default (strict)
        # =========================
        else:
            if data_type1 != data_type2:
                raise SemanticError(
                    f"Type mismatch: {data_type1} and {data_type2}"
                )
            return data_type1

    # ==============================
    # Entry Point
    # ==============================
    def analyze(self, root):
        self.visit(root)

    # ==============================
    # Dispatcher
    # ==============================
    def visit(self, node):
        method_name = f"visit_{node.type}"
        method = getattr(self, method_name, self.generic_visit)
        return method(node)

    def generic_visit(self, node):
        for child in node.children or []:
            self.visit(child)

    # ==============================
    # Program
    # ==============================
    def visit_Program(self, node):
        for child in node.children:
            self.visit(child)

    # ==============================
    # Function Declaration
    # ==============================
    def visit_Function(self, node):
        return_type = node.children[0].value
        func_name = node.children[1].value
        params_node = node.children[2]
        body_node = node.children[3]

        param_types = []
        param_names = []

        if params_node.children:
            param_list = params_node.children[0]
            for i in range(0, len(param_list.children), 2):
                type_node = param_list.children[i]
                ident_node = param_list.children[i + 1]
                param_types.append(type_node.value)
                param_names.append(ident_node.value)

        self.symbol_table.declare(
            func_name,
            return_type,
            "function",
            0,
            params=param_types,
            return_type=return_type
        )

        self.symbol_table.push_scope()
        self.current_function = return_type

        for i in range(len(param_names)):
            self.symbol_table.declare(
                param_names[i],
                param_types[i],
                "variable",
                0
            )

        self.visit(body_node)

        self.symbol_table.pop_scope()
        self.current_function = None

    # ==============================
    # Main Function
    # ==============================
    def visit_MainFunction(self, node):
        self.symbol_table.push_scope()
        self.current_function = node.children[0].value

        self.visit(node.children[1])

        self.symbol_table.pop_scope()
        self.current_function = None

    # ==============================
    # Block (Scope)
    # ==============================
    def visit_Block(self, node):
        self.symbol_table.push_scope()

        for child in node.children:
            self.visit(child)

        self.symbol_table.pop_scope()

    # ==============================
    # Declaration
    # ==============================
    def visit_Declaration(self, node):
        dtype = node.children[0].value
        identifier_node = node.children[1]

        name = identifier_node.value
        line = identifier_node.dtype

        self.symbol_table.declare(name, dtype, "variable", line)

        if len(node.children) > 2:
            expr_type = self.visit(node.children[3])
            self.check_type(dtype, expr_type, "assignment")

    # ==============================
    # Assignment
    # ==============================
    def visit_Assignment(self, node):
        identifier_node = node.children[0]
        name = identifier_node.value
        line = identifier_node.dtype

        symbol = self.symbol_table.lookup(name, line)

        expr_type = self.visit(node.children[1])
        self.check_type(symbol.dtype, expr_type, "=")

    # ==============================
    # If Statement
    # ==============================
    def visit_IfStatement(self, node):
        condition_type = self.visit(node.children[0])

        if condition_type != "charm":
            raise SemanticError("If condition must be boolean")

        self.visit(node.children[1])

        if len(node.children) > 2:
            self.visit(node.children[2])

    # ==============================
    # While
    # ==============================
    def visit_WhileStatement(self, node):
        condition_type = self.visit(node.children[0])

        if condition_type != "charm":
            raise SemanticError("While condition must be boolean")

        self.visit(node.children[1])

    # ==============================
    # For
    # ==============================
    def visit_ForStatement(self, node):
        self.symbol_table.push_scope()

        self.visit(node.children[0])

        cond_type = self.visit(node.children[1])
        if cond_type != "charm":
            raise SemanticError("For condition must be boolean")

        self.visit(node.children[2])
        self.visit(node.children[3])

        self.symbol_table.pop_scope()

    # ==============================
    # Return
    # ==============================
    def visit_ReturnStatement(self, node):
        if self.current_function is None:
            raise SemanticError("Return outside function")

        expr_type = self.visit(node.children[0])

        if expr_type != self.current_function:
            raise SemanticError(
                f"Return type mismatch: expected {self.current_function}, got {expr_type}"
            )

    # ==============================
    # Function Call
    # ==============================
    def visit_FunctionCall(self, node):
        func_name = node.value
        args = node.children

        symbol = self.symbol_table.lookup(func_name, 0)

        if symbol.kind != "function":
            raise SemanticError(f"{func_name} is not a function")

        if len(args) != len(symbol.params):
            raise SemanticError(
                f"{func_name} expects {len(symbol.params)} arguments, got {len(args)}"
            )

        for i in range(len(args)):
            arg_type = self.visit(args[i])
            self.check_type(symbol.params[i], arg_type, f"argument {i+1}")

        return symbol.return_type

    # ==============================
    # Binary Operations
    # ==============================
    def visit_OR(self, node):
        left = self.visit(node.children[0])
        right = self.visit(node.children[1])

        if left != "charm" or right != "charm":
            raise SemanticError("Logical ops require boolean")
        return "charm"

    def visit_AND(self, node):
        left = self.visit(node.children[0])
        right = self.visit(node.children[1])

        if left != "charm" or right != "charm":
            raise SemanticError("Logical ops require boolean")
        return "charm"

    def visit_EqualityOp(self, node):
        left = self.visit(node.children[0])
        right = self.visit(node.children[1])

        self.check_type(left, right, node.value)
        return "charm"

    def visit_RelOp(self, node):
        left = self.visit(node.children[0])
        right = self.visit(node.children[1])

        self.check_type(left, right, node.value)
        return "charm"

    def visit_AddOp(self, node):
        left = self.visit(node.children[0])
        right = self.visit(node.children[1])

        return self.check_type(left, right, node.value)

    def visit_MulOp(self, node):
        left = self.visit(node.children[0])
        right = self.visit(node.children[1])

        return self.check_type(left, right, node.value)

    # ==============================
    # Unary
    # ==============================
    def visit_NOT(self, node):
        expr_type = self.visit(node.children[0])

        if expr_type != "charm":
            raise SemanticError("! requires boolean")
        return "charm"

    # ==============================
    # Literals
    # ==============================
    def visit_INTEGER(self, node):
        return "wand"

    def visit_FLOAT(self, node):
        return "potion"

    def visit_STRING(self, node):
        return "magicword"

    def visit_BOOLEAN(self, node):
        return "charm"

    # ==============================
    # Identifier
    # ==============================
    def visit_IDENTIFIER(self, node):
        symbol = self.symbol_table.lookup(node.value, node.dtype)
        return symbol.dtype