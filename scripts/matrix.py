"""Certificate for a two-player zero-sum matrix. The row player maximizes."""
from fractions import Fraction as F


def _rational(x):
    if isinstance(x, (float, bool)):
        raise TypeError("Use integer payoffs, strings or explicit fractions.")
    return F(x)


def _matrix(rows):
    if isinstance(rows, (str, bytes)):
        raise ValueError("Expected rows of numeric values, not a string.")
    a = []
    for row in rows:
        if isinstance(row, (str, bytes)):
            raise ValueError("Each matrix row must be an iterable of numbers.")
        a.append(list(map(_rational, row)))
    if not a or not a[0] or any(len(row) != len(a[0]) for row in a):
        raise ValueError("Expected a nonempty rectangular matrix.")
    return a


def _distribution(vec, n):
    if isinstance(vec, (str, bytes)):
        raise ValueError("Use an iterable of probabilities, not a string.")
    p = list(map(_rational, vec))
    if len(p) != n or min(p) < 0 or sum(p) != 1:
        raise ValueError("Probabilities must have the correct length, be nonnegative and sum to 1.")
    return p


def certificate(a, p, q):
    """Verify rational strategies. Equality of the bounds certifies minimax optimality."""
    a = _matrix(a)
    p = _distribution(p, len(a))
    q = _distribution(q, len(a[0]))
    def dot(x, y):
        return sum(u*v for u, v in zip(x, y))
    pay_by_col = [dot(p, col) for col in zip(*a)]
    pay_by_row = [dot(q, row) for row in a]
    low, high = min(pay_by_col), max(pay_by_row)
    return dict(lower=low, upper=high, gap=high-low, exact=(low == high),
                worst_column=pay_by_col.index(low), best_row=pay_by_row.index(high),
                payoff=dot(p, pay_by_row))


def propose(a, max_denominator=100000):
    """Optional SciPy LP. Fraction recovery is heuristic. Always inspect the exact gap."""
    import numpy as np
    from scipy.optimize import linprog
    if type(max_denominator) is not int or max_denominator < 1:
        raise ValueError("max_denominator must be a positive integer.")
    a = _matrix(a)
    # A positive affine transformation preserves both players' optimal strategies.
    # Normalize in rational arithmetic before converting to floats.
    low = min(min(row) for row in a)
    span = max(max(row) for row in a) - low
    mat = np.asarray([[float((v-low)/span) if span else 0.0 for v in row]
                      for row in a])
    def maximize_min(m):
        n, k = m.shape
        res = linprog([0]*n + [-1], A_ub=np.column_stack((-m.T, np.ones(k))),
                      b_ub=np.zeros(k), A_eq=[[1]*n + [0]], b_eq=[1],
                      bounds=[(0, 1)]*n + [(None, None)], method="highs")
        if not res.success:
            raise RuntimeError(res.message)
        x = [F(max(0.0, float(t))).limit_denominator(max_denominator) for t in res.x[:-1]]
        if not sum(x):
            raise ValueError("Increase max_denominator or use a rational solver.")
        return [t / sum(x) for t in x]
    p, q = maximize_min(mat), maximize_min(-mat.T)
    return p, q, certificate(a, p, q)


if __name__ == "__main__":
    # Rock, Paper, Scissors. Win = +1, draw = 0 and loss = -1.
    a = [[0,-1,1], [1,0,-1], [-1,1,0]]
    safe = ["1/3"]*3
    exploit = [0,1,0]
    opponent = ["4/5", "1/10", "1/10"]
    for name, policy in [("uniform", safe), ("paper", exploit)]:
        c = certificate(a, policy, opponent)
        print(f"{name}: vs biased opponent={c['payoff']}, worst case={c['lower']}")
    print("equilibrium:", certificate(a, safe, safe))
