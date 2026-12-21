"""Check ONE trusted standalone SMT-LIB assertion set. Exactly one final (check-sat).
Run each query in a child with a wall-clock limit. Print a model only on sat.
"""
from pathlib import Path
import argparse
import ctypes
import ctypes.util
import re
import shutil
import subprocess
import sys


def worker(text):
    exe = shutil.which("z3")
    if exe:
        # Use exec so the parent timeout covers the solver itself.
        import os
        os.execv(exe, [exe, "-in", "-smt2"])
    try:
        import z3
    except ImportError:
        z3 = None
    if z3 is not None and hasattr(z3, "Solver"):
        s = z3.Solver()
        assertions, _, remainder = text.rpartition("(check-sat)")
        s.from_string(assertions)
        status = s.check()
        print(status)
        if str(status) == "sat" and remainder.strip() == "(get-model)":
            print(s.model())
        return
    path = ctypes.util.find_library("z3")
    if not path:
        raise SystemExit("No Z3 executable, z3-solver package or libz3. Use a direct proof.")
    lib, ptr = ctypes.CDLL(path), ctypes.c_void_p
    for name, args, ret in [
        ("Z3_mk_config", [], ptr), ("Z3_mk_context", [ptr], ptr),
        ("Z3_eval_smtlib2_string", [ptr,ctypes.c_char_p],ctypes.c_char_p),
        ("Z3_del_config", [ptr], None), ("Z3_del_context", [ptr], None)
    ]:
        fn = getattr(lib, name)
        fn.argtypes, fn.restype = args, ret
    cfg = lib.Z3_mk_config()
    ctx = lib.Z3_mk_context(cfg)
    lib.Z3_del_config(cfg)
    try:
        print(lib.Z3_eval_smtlib2_string(ctx, text.encode()).decode().strip())
    finally:
        lib.Z3_del_context(ctx)


def query(src, timeout):
    argv = [sys.executable, str(Path(__file__).resolve()), "--worker"]
    result = subprocess.run(argv, input=src, capture_output=True, text=True, timeout=timeout)
    lines = result.stdout.strip().splitlines()
    if result.returncode or result.stderr.strip() or not lines or lines[0] not in {"sat","unsat","unknown"}:
        raise ValueError((result.stderr + result.stdout).strip() or "Solver failure.")
    return lines


def check(src, timeout=10):
    # Limit the helper to a plain assertion set. Never treat a second answer or an error as a proof.
    if not isinstance(src, str):
        raise ValueError("The SMT source must be text.")
    if type(timeout) not in (int, float) or not 0 < timeout < float("inf"):
        raise ValueError("timeout must be a positive finite number of seconds.")
    src = re.sub(r';[^\n]*', '', src).strip()
    if '"' in src or '|' in src:
        raise ValueError("For quoted symbols or strings use the SMT solver directly.")
    # With quoted strings and symbols excluded, parentheses delimit commands and terms.
    commands = []
    depth = 0
    for token in re.finditer(r'\(\s*([^\s()]+)?|\)', src):
        if token[0] == ")":
            depth -= 1
            if depth < 0:
                raise ValueError("Unbalanced parentheses in the SMT source.")
        else:
            if depth == 0 and token[1] is not None:
                commands.append(token[1])
            depth += 1
    if depth != 0 or commands.count("check-sat") != 1 or not src.endswith("(check-sat)") or any(
        t in {"reset", "reset-assertions", "push", "pop", "include", "exit", "echo",
              "maximize", "minimize", "assert-soft", "set-option"} or
        t.startswith(("check-sat-", "get-")) for t in commands
    ):
        raise ValueError("Provide one assertion set ending in (check-sat).")
    lines = query(src, timeout)
    if len(lines) != 1:
        raise ValueError("Unexpected output: " + str(lines))
    if lines == ["sat"]:
        lines = query(src + "\n(get-model)\n", timeout)
        if lines[0] != "sat":
            raise ValueError("Inconsistent solver results.")
    return "\n".join(lines)


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        # If z3 CLI is available it needs the original stdin file descriptor.
        worker("" if shutil.which("z3") else sys.stdin.read())
    else:
        cli = argparse.ArgumentParser(description=__doc__)
        cli.add_argument("file", type=Path)
        cli.add_argument("--timeout", type=int, default=10)
        args = cli.parse_args()
        try:
            answer = check(args.file.read_text(encoding="utf-8"), args.timeout)
            print(answer)
            if answer == "unknown":
                sys.exit(2)
        except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
            cli.error(str(exc))
