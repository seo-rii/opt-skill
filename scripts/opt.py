"""Read a problem as JSON on stdin or from a file. Arithmetic input is exact.
Modes: graph, matrix, lp, pairs. See references/tools.md in this skill.
"""
import argparse
from fractions import Fraction
import json
import math
import sys

from exact import solve_graph
from matrix import certificate, propose
from arena import bootstrap_mean_interval


def need(ok, message):
    if not ok:
        raise ValueError(message)


def keys(d, required, optional=()):
    req, opt = set(required.split()), set(optional.split() if optional else [])
    need(isinstance(d, dict), "Expected a JSON object.")
    need(req <= d.keys(), f"Missing fields: {sorted(req - d.keys())}")
    need(d.keys() <= req | opt, f"Unexpected fields: {sorted(d.keys() - req - opt)}")


def rational(x):
    if isinstance(x, bool) or not isinstance(x, (int, str, Fraction)):
        raise ValueError("Use integers or rational strings such as 1/3.")
    return Fraction(x)


def vector(v, size):
    need(isinstance(v, list) and len(v) == size and size, f"Expected vector of length {size}.")
    return list(map(rational, v))


def dot(u, v):
    return sum(a*b for a, b in zip(u, v, strict=True))


def lp(d):
    """Verify max c.x with Ax <= b, or min c.x with Ax >= b. In both cases x >= 0."""
    keys(d, "sense A b c x y", "integer")
    maximize = d["sense"] == "max"
    need(maximize or d["sense"] == "min", "sense must be max or min")
    integer = d.get("integer", False)
    need(type(integer) is bool, "integer must be true or false")
    m, n = len(d["A"]), len(d["c"])
    need(isinstance(d["A"], list) and m and n, "Use a nonempty rectangular A.")
    A = [vector(row, n) for row in d["A"]]
    b, c, x, y = [vector(d[k], size) for k, size in zip("bcxy", (m, n, n, m))]
    need(min(x) >= 0 and min(y) >= 0, "x and y must be nonnegative.")
    need(not integer or all(t.denominator == 1 for t in x), "x must be integral.")
    sign = 1 if maximize else -1
    for i, row in enumerate(A):
        need(sign * (dot(row, x)-b[i]) <= 0, f"Primal constraint {i} violated.")
    for j, col in enumerate(zip(*A)):
        need(sign * (dot(col, y)-c[j]) >= 0, f"Dual constraint {j} violated.")
    value, bound = dot(c, x), dot(b, y)
    # If every feasible objective is integral, a tighter integer bound follows.
    adjusted = bound
    if integer and all(t.denominator == 1 for t in c):
        adjusted = Fraction(math.floor(bound) if maximize else math.ceil(bound))
    lower, upper = (value, adjusted) if maximize else (adjusted, value)
    return dict(value=value, dual=bound, lower=lower, upper=upper,
                gap=upper-lower, exact=lower == upper)


def matrix(d):
    keys(d, "A", "p q")
    need(isinstance(d["A"], list) and len(d["A"]) > 0, "A must be a nonempty matrix.")
    a = [vector(row, len(d["A"][0])) for row in d["A"]]
    need(("p" in d) == ("q" in d), "Supply both p and q, or neither.")
    if "p" in d:
        p, q = vector(d["p"], len(a)), vector(d["q"], len(a[0]))
        result = certificate(a, p, q)
    else:
        p, q, result = propose(a)
    return dict(p=p, q=q, **result)


def graph(d):
    keys(d, "edges", "terminal_wins")
    edges = d["edges"]
    need(isinstance(edges, list) and edges, "Use adjacency lists, including [] for terminals.")
    need(all(isinstance(row, list) and all(type(t) is int and 0 <= t < len(edges)
             for t in row) for row in edges), "Use zero-based vertex indices.")
    flag = d.get("terminal_wins", False)
    need(type(flag) is bool, "terminal_wins must be true or false")
    ids = range(len(edges))
    labels, moves = solve_graph(ids, edges.__getitem__, terminal_wins=flag)
    return dict(wdl=[labels[i] for i in ids], move=[moves.get(i) for i in ids])


def pairs(d):
    """One independent group per row. Pre-aggregate related runs before using this."""
    keys(d, "sense rows")
    need(d["sense"] in ("max", "min"), "sense must be max or min")
    rows = d["rows"]
    need(isinstance(rows, list) and len(rows) >= 2, "At least two paired inputs are required.")
    seen, diffs = set(), []
    for row in rows:
        need(isinstance(row, list) and len(row)==3, "Each row must be [id,baseline,candidate].")
        k, b, c = row
        need(type(k) in (str,int) and k not in seen, "IDs must be unique integers or strings.")
        seen.add(k)
        diffs.append((rational(c)-rational(b)) * (1 if d["sense"] == "max" else -1))
    interval = bootstrap_mean_interval(diffs, resamples=2000, rng_seed=42)
    return dict(n=len(rows), improved=sum(x>0 for x in diffs), tied=diffs.count(0),
                worse=sum(x<0 for x in diffs), worst_id=rows[diffs.index(min(diffs))][0],
                mean_gain=sum(diffs)/len(diffs), approx_ci95=list(interval))


def obj(pairs_):
    result = dict(pairs_)
    need(len(result) == len(pairs_), "Repeated JSON keys.")
    return result


if __name__ == "__main__":
    modes = {"matrix":matrix, "graph":graph, "lp":lp, "pairs":pairs}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=modes)
    parser.add_argument("input", nargs="?", type=argparse.FileType("r", encoding="utf-8"),
                        default=sys.stdin)
    args = parser.parse_args()
    try:
        data = json.load(args.input, parse_float=Fraction, object_pairs_hook=obj)
        print(json.dumps(modes[args.mode](data), ensure_ascii=False, default=str, allow_nan=False))
    except (ValueError, KeyError, TypeError, ZeroDivisionError, ImportError, RuntimeError,
            OverflowError, IndexError) as e:
        parser.error(str(e))
