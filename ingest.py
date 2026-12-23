import ast, pathlib, subprocess, sys, tempfile

SKIP = {"tests", "docs", "examples"}

def load_chunks(repo_url):
    folder = tempfile.mkdtemp()
    subprocess.run(["git", "clone", "--depth", "1", repo_url, folder], check=True)
    chunks = []
    for path in pathlib.Path(folder).rglob("*.py"):
        relative = path.relative_to(folder)
        if relative.parts[0] in SKIP:
            continue
        source = path.read_text(encoding="utf-8", errors="ignore")
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                chunks.append({"file": str(relative), "start": node.lineno,
                               "end": node.end_lineno, "code": ast.get_source_segment(source, node)})
    print("Folders indexed:", sorted({pathlib.Path(c["file"]).parts[0] for c in chunks}))
    return chunks

if __name__ == "__main__":
    print(len(load_chunks(sys.argv[1])), "chunks")