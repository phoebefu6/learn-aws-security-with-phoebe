"""drill.py is solution.py without the answers: every function before the line '# ---- given' that is not marked as given."""
import ast
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
for f in sorted(ROOT.glob("starter/session-*/solution.py")):
    src = f.read_text(); lines = src.split("\n"); cut = src[:src.index("# ---- given")].count("\n") + 1; done = []
    for fn in reversed([n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.lineno < cut]):
        if ast.get_docstring(fn).startswith("Given:"): continue
        lines[fn.body[0].end_lineno:fn.end_lineno] = ["    raise NotImplementedError"]; done.append(fn.name)
    out = "\n".join(lines).replace("from datetime import date\n", "from datetime import date\n")
    (f.parent / "drill.py").write_text(out); print(f.parent.name, done[::-1])
