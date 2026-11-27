"""Runs inside a subprocess: loads a candidate file, executes it on JSON inputs.

Isolating candidates in a subprocess lets the verifier enforce a wall-clock
timeout and survive crashes, infinite loops and sys.exit() calls.
"""
import copy
import importlib.util
import json
import sys


def main():
    path, func_name = sys.argv[1], sys.argv[2]
    cases = json.load(sys.stdin)
    spec = importlib.util.spec_from_file_location("candidate", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    func = getattr(module, func_name)
    results = []
    for case in cases:
        original = copy.deepcopy(case)
        try:
            out = func(case)
            results.append({"ok": True, "out": out, "mutated": case != original})
        except Exception as exc:  # report, do not crash the whole run
            results.append({"ok": False, "error": f"{type(exc).__name__}: {exc}"})
    json.dump(results, sys.stdout)


if __name__ == "__main__":
    main()
