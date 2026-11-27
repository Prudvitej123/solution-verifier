# A different valid approach: sweep over endpoint events instead of sorting pairs.
def merge(intervals):
    events = []
    for s, e in intervals:
        events.append((s, 0))   # start sorts before end at the same point
        events.append((e, 1))
    events.sort()
    out, depth, start = [], 0, None
    for x, kind in events:
        if kind == 0:
            if depth == 0:
                start = x
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                out.append([start, x])
    return out
