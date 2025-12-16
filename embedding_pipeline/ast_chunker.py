import ast
from pathlib import Path

def extract_chunks(file_path: Path):
    source = file_path.read_text(encoding="utf-8")
    tree = ast.parse(source)

    chunks = []

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            start = node.lineno - 1
            end = max(
                [getattr(n, "end_lineno", start) for n in ast.walk(node)]
            )

            code = "\n".join(source.splitlines()[start:end])
            symbol = node.name

            chunks.append({
                "symbol": symbol,
                "code": code
            })

    return chunks
