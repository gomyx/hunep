#!/usr/bin/env python3
"""hunep: Parses Python files with the ast module and reports function and lambda parameters whose default value is a list, dict, set or similar.

Usage: python3 main.py [--json] [--quiet] [--max N] FILE [FILE ...]
Exit status: 0 nothing found, 1 findings, 2 a file could not be read.
MIT License. See LICENSE.
"""
import argparse
import json
import os
import sys

import ast

CALLS = {"list", "dict", "set", "bytearray", "deque", "defaultdict", "OrderedDict", "Counter"}
LITERALS = (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.DictComp, ast.SetComp)


def _mutable(node):
    if isinstance(node, LITERALS):
        return True
    if isinstance(node, ast.Call):
        f = node.func
        return (f.id if isinstance(f, ast.Name) else getattr(f, "attr", "")) in CALLS
    return False


def check(text, base="."):
    """Return (line, message) for parameters with a mutable default value."""
    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        return [(e.lineno or 1, f"cannot parse: {e.msg}")]
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        a = node.args
        pos = a.posonlyargs + a.args
        pairs = list(zip(pos[len(pos) - len(a.defaults):], a.defaults))
        pairs += [(k, d) for k, d in zip(a.kwonlyargs, a.kw_defaults) if d is not None]
        for arg, d in pairs:
            if _mutable(d):
                src = ast.unparse(d)
                src = src if len(src) <= 20 else src[:17] + "..."
                name = getattr(node, "name", "lambda")
                out.append((d.lineno, f"{name}(): '{arg.arg}' defaults to {src}, shared by every call; use None"))
    return out



def main(argv=None):
    ap = argparse.ArgumentParser(prog="hunep", description="Parses Python files with the ast module and reports function and lambda parameters whose default value is a list, dict, set or similar.")
    ap.add_argument("files", nargs="+", help="files to check ('-' reads standard input)")
    ap.add_argument("--json", action="store_true", help="print one JSON object per finding")
    ap.add_argument("--quiet", action="store_true", help="print nothing; only set the exit status")
    ap.add_argument("--max", type=int, default=0, metavar="N", help="stop after N findings (0 = no limit)")
    args = ap.parse_args(argv)
    total = 0
    for path in args.files:
        try:
            raw = sys.stdin.buffer.read() if path == "-" else open(path, "rb").read()
            text = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"hunep: {path}: {e}", file=sys.stderr)
            return 2
        base = "." if path == "-" else os.path.dirname(path) or "."
        for line, message in sorted(check(text, base)):
            total += 1
            if not args.quiet:
                if args.json:
                    print(json.dumps({"file": path, "line": line, "message": message}))
                else:
                    print(f"{path}:{line}: {message}")
            if args.max and total >= args.max:
                return 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
