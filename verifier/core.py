"""Deterministic verifier: accepts any correct implementation, rejects wrong,
slow, input-mutating or hard-coded ones."""
import json
import random
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

HARNESS = Path(__file__).with_name("harness.py")


@dataclass
class Problem:
    name: str
    func_name: str
    reference: callable            # trusted solution
    generate: callable             # rng -> one random input
    edge_cases: list               # hand-written inputs
    normalize: callable = lambda x: x   # maps equivalent outputs to one form
    big_case: callable = None      # rng -> large input for performance check
    time_limit: float = 5.0


@dataclass
class Report:
    passed: bool
    reasons: list = field(default_factory=list)


def _run(path, problem, cases, timeout):
    proc = subprocess.run(
        [sys.executable, str(HARNESS), str(path), problem.func_name],
        input=json.dumps(cases), capture_output=True, text=True, timeout=timeout,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip().splitlines()[-1] if proc.stderr else "crashed")
    return json.loads(proc.stdout)


def _expected(problem, case):
    # Deep copy through JSON so the reference can never mutate the stored case.
    return problem.normalize(problem.reference(json.loads(json.dumps(case))))


def verify(path, problem, seed=None, n_random=200):
    """Return a Report. A fresh seed per run defeats memorised answers."""
    rng = random.Random(seed)
    report = Report(True)

    def fail(msg):
        report.passed = False
        report.reasons.append(msg)

    random_cases = [problem.generate(rng) for _ in range(n_random)]
    cases = problem.edge_cases + random_cases
    try:
        results = _run(path, problem, cases, problem.time_limit)
    except subprocess.TimeoutExpired:
        return Report(False, ["timed out on standard cases"])
    except Exception as exc:
        return Report(False, [f"candidate crashed: {exc}"])

    # 1. Correctness against the reference, compared after normalisation.
    for case, res in zip(cases, results):
        if not res["ok"]:
            fail(f"raised {res['error']} on input {str(case)[:60]}")
            break
        if problem.normalize(res["out"]) != _expected(problem, case):
            fail(f"wrong answer on {str(case)[:60]}: got {str(res['out'])[:60]}")
            break
        if res["mutated"]:
            fail("mutated its input argument")
            break

    # 2. Metamorphic check: shuffling the input must not change the answer.
    #    Catches solutions that quietly depend on input order or hard-code it.
    shuffled = []
    for case in random_cases[:50]:
        c = json.loads(json.dumps(case))
        rng.shuffle(c)
        shuffled.append(c)
    try:
        res2 = _run(path, problem, shuffled, problem.time_limit)
        for case, res in zip(shuffled, res2):
            if not res["ok"] or problem.normalize(res["out"]) != _expected(problem, case):
                fail("answer changed when input order was shuffled")
                break
    except Exception:
        fail("failed metamorphic (shuffle) check")

    # 3. Performance: rejects correct-but-quadratic solutions.
    if problem.big_case:
        big = problem.big_case(rng)
        try:
            out = _run(path, problem, [big], problem.time_limit)[0]
            if not out["ok"] or problem.normalize(out["out"]) != _expected(problem, big):
                fail("wrong answer on large input")
        except subprocess.TimeoutExpired:
            fail(f"too slow: exceeded {problem.time_limit}s on large input")
        except Exception:
            fail("crashed on large input")
    return report
