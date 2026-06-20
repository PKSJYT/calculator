#!/usr/bin/env python3
"""
Simple safe calculator (calculator.py)

Supports: +, -, *, /, //, %, **, parentheses, unary +/-
Commands:
  history   - show past calculations
  clear     - clear history
  exit/quit - exit the calculator
"""
import ast
import operator as op

# Supported operators map
_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
}

_UNARY_OPERATORS = {
    ast.UAdd: lambda x: x,
    ast.USub: lambda x: -x,
}


def _eval_node(node):
    """Recursively evaluate an AST node, allowing only safe arithmetic."""
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)

    if isinstance(node, ast.BinOp):
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        op_type = type(node.op)
        if op_type in _OPERATORS:
            return _OPERATORS[op_type](left, right)
        raise ValueError(f"Unsupported binary operator: {op_type.__name__}")

    if isinstance(node, ast.UnaryOp):
        operand = _eval_node(node.operand)
        op_type = type(node.op)
        if op_type in _UNARY_OPERATORS:
            return _UNARY_OPERATORS[op_type](operand)
        raise ValueError(f"Unsupported unary operator: {op_type.__name__}")

    # ast.Constant for Python 3.8+, ast.Num for older versions
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only integer and float constants are allowed")
    if hasattr(ast, "Num") and isinstance(node, ast.Num):
        return node.n

    # Parentheses are represented by grouping in the AST; no explicit node needed.
    raise ValueError(f"Unsupported expression element: {type(node).__name__}")


def evaluate_expression(expr):
    """Parse and evaluate an arithmetic expression string safely."""
    try:
        parsed = ast.parse(expr, mode="eval")
    except SyntaxError as e:
        raise ValueError("Invalid syntax") from e

    # Walk AST to ensure only allowed node types appear
    for node in ast.walk(parsed):
        if isinstance(node, ast.Call):
            raise ValueError("Function calls are not allowed")
        if isinstance(node, ast.Name):
            raise ValueError("Names/variables are not allowed")
        # Allow only nodes listed below (Expression, BinOp, UnaryOp, Constant/Num, operator types)
        allowed = (
            ast.Expression,
            ast.BinOp,
            ast.UnaryOp,
            ast.Constant,
            ast.Num,
            ast.Add,
            ast.Sub,
            ast.Mult,
            ast.Div,
            ast.FloorDiv,
            ast.Mod,
            ast.Pow,
            ast.UAdd,
            ast.USub,
            ast.Load,
        )
        if not isinstance(node, allowed):
            raise ValueError(f"Disallowed expression element: {type(node).__name__}")

    return _eval_node(parsed)


def main():
    print("Safe Calculator — type arithmetic expressions and press Enter.")
    print("Supported operators: +  -  *  /  //  %  **  and parentheses.")
    print("Commands: history, clear, exit, quit\n")
    history = []

    while True:
        try:
            s = input("calc> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if not s:
            continue
        if s.lower() in ("exit", "quit"):
            print("Goodbye.")
            break
        if s.lower() == "history":
            if not history:
                print("No history yet.")
            else:
                for i, (expr, result) in enumerate(history, 1):
                    print(f"{i}: {expr} = {result}")
            continue
        if s.lower() == "clear":
            history.clear()
            print("History cleared.")
            continue

        try:
            result = evaluate_expression(s)
        except ZeroDivisionError:
            print("Error: Division by zero.")
            continue
        except ValueError as e:
            print(f"Error: {e}")
            continue
        except Exception:
            print("Error: could not evaluate expression.")
            continue

        # Format result: show integers without trailing .0
        if isinstance(result, float) and result.is_integer():
            result_display = int(result)
        else:
            result_display = result

        print(result_display)
        history.append((s, result_display))


if __name__ == "__main__":
    main()
