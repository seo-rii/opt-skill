"""Small impartial-game checks. States must be hashable. Every move passes the turn."""
from collections import deque
from functools import cache, reduce
from itertools import combinations_with_replacement
from operator import xor


def solve_graph(states, moves, *, terminal_wins=False):
    """Retrograde W/L/D for a closed, finite, alternating graph. Infinite play = draw.
    W/L/D is for the side to move. Witness is a winning move, or a draw-preserving move.
    Include the side to move and any rule-relevant history in each state as needed.
    """
    if type(terminal_wins) is not bool:
        raise ValueError("terminal_wins must be a Boolean.")
    out = {}
    for s in states:
        if s in out:
            raise ValueError(f"Duplicate state: {s!r}")
        out[s] = tuple(moves(s))
    if not out:
        raise ValueError("Provide at least one state.")
    pred = {s: [] for s in out}
    todo = deque()
    result, witness, left = {}, {}, {}
    for s, children in out.items():
        left[s] = len(children)
        for t in children:
            if t not in out:
                raise ValueError(f"Missing successor of {s!r}: {t!r}")
            pred[t].append(s)
        if not children:
            result[s] = "W" if terminal_wins else "L"
            todo.append(s)
    while todo:
        t = todo.popleft()
        for s in pred[t]:
            if s in result:
                continue
            if result[t] == "L":
                result[s] = "W"
                witness[s] = t
            else:
                left[s] -= 1
                if left[s]:
                    continue
                result[s] = "L"
            todo.append(s)
    for s in out:
        result.setdefault(s, "D")
    for s in out:
        if result[s] == "D":
            witness[s] = next(t for t in out[s] if result[t] == "D")
    return result, witness


def mex(reachable):
    seen = set(reachable)
    x = 0
    while x in seen:
        x += 1
    return x


def nim_moves(s):
    for i, count in enumerate(s):
        keep = s[:i] + s[i+1:]
        for new in range(count):
            yield tuple(sorted(keep + ((new,) if new else ())))


def misere_check(max_piles=7, max_size=7):
    if any(type(v) is not int or v < 0 for v in (max_piles, max_size)):
        raise ValueError("Use nonnegative integer limits.")
    positions = [p for k in range(max_piles+1)
                 for p in combinations_with_replacement(range(1, max_size+1), k)]
    wdl, _ = solve_graph(positions, nim_moves, terminal_wins=True)
    # Analytical candidate only. The graph solver above never uses XOR.
    def predicted_loss(p, parity):
        if all(x == 1 for x in p):
            return len(p) % 2 == parity
        return reduce(xor, p, 0) == 0
    for parity in [0, 1]:
        failures = [p for p in positions if (wdl[p] == "L") != predicted_loss(p, parity)]
        first = next((p for p in failures if p), None)
        print(f"misere Nim: {'odd' if parity else 'even'} singleton count loses, "
              f"tested={len(positions)}, mismatches={len(failures)}, first_nonempty={first}")
        if parity == 1 and failures:
            raise AssertionError(failures[0])
    return wdl


def kayles(limit=167):
    # One move removes one pin or two adjacent pins from a contiguous row.
    if type(limit) is not int or limit < 0:
        raise ValueError("limit must be a nonnegative integer.")
    values = [0]
    for n in range(1, limit+1):
        targets = set()
        for removed in (1, 2):
            remaining = n - removed
            for left in range(remaining // 2 + 1):
                targets.add(values[left] ^ values[remaining-left])
        values.append(mex(targets))
    return values


def verify_kayles():
    # Guy-Smith periodicity theorem for finite octal games (Kayles .77).
    start, period, max_remove = 71, 12, 2
    stop = 2*start + period + max_remove  # exclusive
    g = kayles(stop - 1 + period)
    differences = [i for i in range(stop) if g[i] != g[i+period]]
    if not differences or max(differences) != start - 1:
        raise AssertionError(differences)
    # Independent check on unsplit pin bitmasks. No XOR decomposition here.
    @cache
    def mask_grundy(mask):
        options = set()
        for i in range(mask.bit_length()):
            for bits in (1 << i, 3 << i):
                if mask & bits == bits:
                    options.add(mask_grundy(mask ^ bits))
        return mex(options)
    for n in range(15):
        if mask_grundy((1 << n) - 1) != g[n]:
            raise AssertionError(n)
    print(f"Kayles: g[n]=g[n+{period}] for {start}..{stop-1}, "
          f"last mismatch={max(differences)}, computed through {len(g)-1}")
    return g


if __name__ == "__main__":
    misere_check()
    verify_kayles()
