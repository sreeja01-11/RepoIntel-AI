import ast
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

FunctionNode = Union[ast.FunctionDef, ast.AsyncFunctionDef]

class FileNotFoundForParsingError(FileNotFoundError):
    """Raised when the file to parse doesn't exist."""

class PythonSyntaxError(SyntaxError):
    """Raised when the target file isn't valid Python and `ast.parse` fails."""

def _extract_function_signature(node: FunctionNode) -> Dict[str, Any]:
    arg_names = [arg.arg for arg in node.args.args]
    return {
        "name": node.name,
        "args": arg_names,
        "is_async": isinstance(node, ast.AsyncFunctionDef),
        "decorators": [ast.unparse(dec) for dec in node.decorator_list],
        "docstring": ast.get_docstring(node),
        "lineno": node.lineno,
    }

def _extract_classes(tree: ast.Module) -> List[Dict[str, Any]]:
    classes: List[Dict[str, Any]] = []
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        methods = [
            _extract_function_signature(item)
            for item in node.body
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
        classes.append(
            {
                "name": node.name,
                "bases": [ast.unparse(base) for base in node.bases],
                "methods": methods,
                "docstring": ast.get_docstring(node),
                "lineno": node.lineno,
            }
        )
    return classes

def _extract_standalone_functions(tree: ast.Module) -> List[Dict[str, Any]]:
    return [
        _extract_function_signature(node)
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]

def _extract_imports(tree: ast.Module) -> List[Dict[str, Any]]:
    imports: List[Dict[str, Any]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(
                    {
                        "type": "import",
                        "module": alias.name,
                        "alias": alias.asname,
                        "lineno": node.lineno,
                    }
                )
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                imports.append(
                    {
                        "type": "from_import",
                        "module": node.module,
                        "name": alias.name,
                        "alias": alias.asname,
                        "level": node.level,  
                        "lineno": node.lineno,
                    }
                )

    return imports

def _extract_global_variables(tree: ast.Module) -> List[Dict[str, Any]]:
    globals_found: List[Dict[str, Any]] = []
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    globals_found.append(
                        {
                            "name": target.id,
                            "annotation": None,
                            "value": ast.unparse(node.value),
                            "lineno": node.lineno,
                        }
                    )
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name):
                globals_found.append(
                    {
                        "name": node.target.id,
                        "annotation": ast.unparse(node.annotation),
                        "value": ast.unparse(node.value) if node.value else None,
                        "lineno": node.lineno,
                    }
                )

    return globals_found

def parse_file(file_path: Union[str, Path]) -> Dict[str, Any]:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundForParsingError(f"File not found: '{path}'")
    source = path.read_text(encoding="utf-8", errors="ignore")
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        raise PythonSyntaxError(
            f"Failed to parse '{path}': {exc.msg} (line {exc.lineno})"
        ) from exc
    return {
        "file_path": str(path),
        "module_docstring": ast.get_docstring(tree),
        "classes": _extract_classes(tree),
        "functions": _extract_standalone_functions(tree),
        "imports": _extract_imports(tree),
        "global_variables": _extract_global_variables(tree),
    }