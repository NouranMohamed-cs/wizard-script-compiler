class CodeGenerator:
    def __init__(self):
        self.indent_level = 0

    def generate(self, root):
        code = []
        code.append("#include <iostream>")
        code.append("#include <string>")
        code.append("using namespace std;")
        code.append("")

        code.append(self.visit(root))

        return "\n".join(code)

    def indent(self):
        return "    " * self.indent_level

    def map_type(self, dtype):
        type_map = {
            "wand": "int",
            "potion": "double",
            "magicword": "string",
            "charm": "bool",
        }
        return type_map.get(dtype, dtype)

    def visit(self, node):
        method_name = f"visit_{node.type}"
        method = getattr(self, method_name, self.generic_visit)
        return method(node)

    def generic_visit(self, node):
        result = []
        for child in node.children:
            result.append(self.visit(child))
        return "\n".join(result)

    def visit_Program(self, node):
        return "\n\n".join(self.visit(child) for child in node.children)

    def visit_Function(self, node):
        return_type = self.map_type(node.children[0].value)
        name = node.children[1].value
        params = self.visit(node.children[2])
        body = self.visit(node.children[3])

        return f"{return_type} {name}({params}) {body}"

    def visit_MainFunction(self, node):
        return_type = self.map_type(node.children[0].value)
        body = self.visit(node.children[1])

        return f"{return_type} main() {body}"

    def visit_Parameters(self, node):
        if not node.children:
            return ""

        return self.visit(node.children[0])

    def visit_ParamList(self, node):
        params = []

        for i in range(0, len(node.children), 2):
            dtype = self.map_type(node.children[i].value)
            name = node.children[i + 1].value
            params.append(f"{dtype} {name}")

        return ", ".join(params)

    def visit_Block(self, node):
        lines = ["{"]
        self.indent_level += 1

        for child in node.children:
            lines.append(self.indent() + self.visit(child))

        self.indent_level -= 1
        lines.append(self.indent() + "}")

        return "\n".join(lines)

    def visit_Declaration(self, node):
        dtype = self.map_type(node.children[0].value)
        name = node.children[1].value

        if len(node.children) > 2:
            expr = self.visit(node.children[3])
            return f"{dtype} {name} = {expr};"

        return f"{dtype} {name};"

    def visit_Assignment(self, node):
        name = node.children[0].value
        expr = self.visit(node.children[1])

        return f"{name} = {expr};"

    def visit_IfStatement(self, node):
        condition = self.visit(node.children[0])
        if_block = self.visit(node.children[1])

        code = f"if ({condition}) {if_block}"

        if len(node.children) > 2:
            else_block = self.visit(node.children[2])
            code += f" else {else_block}"

        return code

    def visit_WhileStatement(self, node):
        condition = self.visit(node.children[0])
        body = self.visit(node.children[1])

        return f"while ({condition}) {body}"

    def visit_ForStatement(self, node):
        init = self.visit_for_part(node.children[0])
        condition = self.visit(node.children[1])
        update = self.visit_for_part(node.children[2])
        body = self.visit(node.children[3])

        return f"for ({init}; {condition}; {update}) {body}"

    def visit_for_part(self, node):
        if node.type == "Declaration":
            dtype = self.map_type(node.children[0].value)
            name = node.children[1].value

            if len(node.children) > 2:
                expr = self.visit(node.children[3])
                return f"{dtype} {name} = {expr}"

            return f"{dtype} {name}"

        if node.type == "Assignment":
            name = node.children[0].value
            expr = self.visit(node.children[1])
            return f"{name} = {expr}"

        return self.visit(node).rstrip(";")

    def visit_ReturnStatement(self, node):
        expr = self.visit(node.children[0])
        return f"return {expr};"

    def visit_IOStatement(self, node):
        child = node.children[0]

        if node.value == "INPUT":
            return f"cin >> {child.value};"

        expr = self.visit(child)
        return f"cout << {expr} << endl;"

    def visit_FunctionCall(self, node):
        args = [self.visit(child) for child in node.children]
        return f"{node.value}({', '.join(args)})"

    def visit_OR(self, node):
        left = self.visit(node.children[0])
        right = self.visit(node.children[1])
        return f"({left} || {right})"

    def visit_AND(self, node):
        left = self.visit(node.children[0])
        right = self.visit(node.children[1])
        return f"({left} && {right})"

    def visit_EqualityOp(self, node):
        left = self.visit(node.children[0])
        right = self.visit(node.children[1])
        return f"({left} {node.value} {right})"

    def visit_RelOp(self, node):
        left = self.visit(node.children[0])
        right = self.visit(node.children[1])
        return f"({left} {node.value} {right})"

    def visit_AddOp(self, node):
        left = self.visit(node.children[0])
        right = self.visit(node.children[1])
        return f"({left} {node.value} {right})"

    def visit_MulOp(self, node):
        left = self.visit(node.children[0])
        right = self.visit(node.children[1])
        return f"({left} {node.value} {right})"

    def visit_NOT(self, node):
        expr = self.visit(node.children[0])
        return f"(!{expr})"

    def visit_INTEGER(self, node):
        return node.value

    def visit_FLOAT(self, node):
        return node.value

    def visit_STRING(self, node):
        return node.value

    def visit_BOOLEAN(self, node):
        if node.value == "lumos":
            return "true"
        return "false"

    def visit_IDENTIFIER(self, node):
        return node.value