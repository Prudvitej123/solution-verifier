"""Problem: merge overlapping intervals.

Given a list of [start, end] pairs, return the minimal list of disjoint
intervals covering the same points, sorted by start. Touching intervals
([1,2] and [2,3]) count as overlapping.
"""
from verifier.core import Problem


def reference(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


def generate(rng):
    n = rng.randint(0, 30)
    items = []
    for _ in range(n):
        a = rng.randint(-50, 50)
        items.append([a, a + rng.randint(0, 15)])
    return items


def big_case(rng):
    return [[i * 3, i * 3 + rng.randint(0, 5)] for i in range(20_000)]


EDGE_CASES = [
    [],
    [[1, 1]],
    [[1, 2], [2, 3]],                  # touching intervals merge
    [[1, 10], [2, 3], [4, 5]],         # nested
    [[5, 6], [1, 2], [3, 4]],          # unsorted, disjoint
    [[-5, -1], [-3, 2]],               # negatives
    [[1, 4], [0, 4]],
]

PROBLEM = Problem(
    name="merge_intervals",
    func_name="merge",
    reference=reference,
    generate=generate,
    edge_cases=EDGE_CASES,
    normalize=lambda out: [list(x) for x in out],
    big_case=big_case,
)
