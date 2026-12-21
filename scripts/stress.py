"""Compare two deterministic solvers and try smaller failing inputs within a budget.
Cases are immutable. Normalize non-unique correct outputs before comparing.
"""
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Failure:
    index: int
    original: Any
    reduced: Any
    expected: Any
    actual: Any
    checks: int


def find(cases, oracle, candidate, *, valid, smaller, size, equivalent=None, budget=500):
    """Return (number_tested, Failure or None). Exceptions propagate, including timeouts.
    smaller(s) must yield finitely many cases, size must be well-founded.
    equivalent(s,expected,actual) is optional. budget limits shrinking attempts only.
    """
    same = equivalent if equivalent is not None else lambda s, x, y: x == y
    tested = 0
    if type(budget) is not int or budget < 0:
        raise ValueError("budget must be a nonnegative integer")
    for idx, initial in enumerate(cases):
        if not valid(initial):
            raise ValueError(f"Input generator produced an illegal case at {idx}.")
        tested += 1
        expected, actual = oracle(initial), candidate(initial)
        if same(initial, expected, actual):
            continue
        current, checks = initial, 0
        while checks < budget:
            changed = False
            for sub in smaller(current):
                if checks >= budget:
                    break
                checks += 1
                if not valid(sub) or not size(sub) < size(current):
                    continue
                want, got = oracle(sub), candidate(sub)
                if not same(sub, want, got):
                    current, changed = sub, True
                    break
            if not changed:
                break
        want, got = oracle(current), candidate(current)
        if same(current, want, got):
            raise ValueError("Failure did not reproduce. Fix seeds and state resets.")
        return tested, Failure(idx, initial, current, want, got, checks)
    if not tested:
        raise ValueError("No inputs tested.")
    return tested, None


if __name__ == "__main__":
    # Nonempty piles each containing one stone. Taking the last stone loses.
    from functools import cache

    @cache
    def wins(n):
        if n == 0:
            return True
        return not wins(n-1)

    print(find([8, 7], wins, lambda n: n % 2 == 1,
               valid=lambda n: n >= 1, smaller=lambda n: (n-1,), size=int))
