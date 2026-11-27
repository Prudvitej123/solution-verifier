# solution-verifier

A small framework for verifying coding-problem solutions deterministically.
It accepts any correct implementation and rejects wrong, slow, input-mutating
and hard-coded ones.

## How it works
- Each candidate runs in an isolated subprocess with a timeout.
- Output is compared to a trusted reference after normalisation, so different
  valid implementations all pass.
- Checks: hand-written edge cases, seeded random cases (a fresh seed each run
  defeats memorised answers), a metamorphic shuffle test, input-mutation
  detection and a large-input performance test.

## Run
    python cli.py merge_intervals candidates/correct_alt.py
    python cli.py merge_intervals candidates/bug_touching.py --seed 7
    python -m unittest -v
    docker build -t solution-verifier . && docker run solution-verifier

## Add a problem
Create `problems/<name>.py` exposing a `PROBLEM`, then register it in
`problems/__init__.py`.
