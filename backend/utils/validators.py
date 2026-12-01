import ast
from typing import List, Dict, Any, Tuple

def validate_rubric_criteria(criteria: List[Dict[str, Any]]) -> Tuple[bool, List[str], float]:
    errors = []
    if not criteria or len(criteria) == 0:
        errors.append("Rubric must contain at least one criterion.")
        return False, errors, 0.0

    total_marks = 0.0
    names_seen = set()

    for idx, c in enumerate(criteria):
        c_num = idx + 1
        name = str(c.get("criterion_name", "")).strip()
        if not name:
            errors.append(f"Criterion #{c_num} is missing a title/name.")
        elif name.lower() in names_seen:
            errors.append(f"Criterion #{c_num} ('{name}') is a duplicate criterion name.")
        else:
            names_seen.add(name.lower())

        try:
            max_m = float(c.get("max_marks", 0))
            if max_m <= 0:
                errors.append(f"Criterion #{c_num} ('{name or 'Unnamed'}') must have maximum marks greater than 0.")
            total_marks += max_m
        except (ValueError, TypeError):
            errors.append(f"Criterion #{c_num} has an invalid maximum mark value.")

    if total_marks <= 0:
        errors.append("Total rubric marks must be greater than 0.")

    return len(errors) == 0, errors, round(total_marks, 2)

def validate_python_code_statically(code_str: str) -> Dict[str, Any]:
    if not code_str or not code_str.strip():
        return {
            "valid_syntax": False,
            "error": "Code submission is empty.",
            "functions": [],
            "classes": [],
            "imports": [],
            "line_count": 0
        }

    lines = code_str.splitlines()
    line_count = len(lines)

    try:
        parsed_ast = ast.parse(code_str)
        functions = []
        classes = []
        imports = []

        for node in ast.walk(parsed_ast):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append(node.name)
            elif isinstance(node, ast.ClassDef):
                classes.append(node.name)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                for alias in node.names:
                    imports.append(f"{module}.{alias.name}")

        return {
            "valid_syntax": True,
            "error": None,
            "functions": list(set(functions)),
            "classes": list(set(classes)),
            "imports": list(set(imports)),
            "line_count": line_count
        }

    except SyntaxError as e:
        return {
            "valid_syntax": False,
            "error": f"SyntaxError at line {e.lineno}, col {e.offset}: {e.msg}",
            "functions": [],
            "classes": [],
            "imports": [],
            "line_count": line_count
        }
    except Exception as e:
        return {
            "valid_syntax": False,
            "error": f"Parse error: {str(e)}",
            "functions": [],
            "classes": [],
            "imports": [],
            "line_count": line_count
        }
