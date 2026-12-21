"""Paired evaluation of two candidates against a fixed, equally weighted opponent pool."""
import random
from fractions import Fraction
from math import lcm


def _number(value):
    try:
        return Fraction(value)
    except (TypeError, ValueError, OverflowError, ZeroDivisionError) as exc:
        raise ValueError("Scores must be finite numbers supported by Fraction.") from exc


def _mean(values):
    return sum(values, Fraction()) / len(values)


def bootstrap_mean_interval(values, *, resamples=3000, rng_seed=12345):
    """Percentile bootstrap of independent paired groups. The coverage is approximate.
    Exact rational resample means prevent overflow, cancellation and underflow.
    The number of distinct source observations still limits the statistical evidence.
    """
    values = [_number(v) for v in values]
    if len(values) < 2 or type(resamples) is not int or resamples < 100:
        raise ValueError("Use at least two observations and an integer resamples >= 100.")
    denominator = lcm(*(v.denominator for v in values))
    scaled = [v.numerator * (denominator // v.denominator) for v in values]
    rng = random.Random(rng_seed)
    sums = sorted(sum(rng.choices(scaled, k=len(scaled))) for _ in range(resamples))
    unit = denominator * len(scaled)
    return (Fraction(sums[resamples // 40], unit),
            Fraction(sums[39 * resamples // 40], unit))


def compare(play, baseline, candidate, opponents, seeds, *, resamples=3000, rng_seed=12345):
    """play(first, second, seed) returns (first_score, second_score), larger is better.
    Each call must reset its game and players. Include timeout/invalid penalties in play().
    Returns rational means and bootstrap endpoints, conditional on this fixed set of bots.
    Statistical coverage is approximate. Use float(value) for plotting.
    """
    opponents, seeds = list(opponents), list(seeds)
    if not opponents or len(seeds) < 2 or len(set(seeds)) != len(seeds) or type(resamples) is not int or resamples < 100:
        raise ValueError("Use a nonempty pool, at least two unique seeds and >=100 resamples.")
    def score(player, opp, seed):
        first, _ = play(player, opp, seed)
        _, second = play(opp, player, seed)
        return (_number(first) + _number(second)) / 2
    rows = []
    for seed in seeds:
        cells = []
        for index, bot in enumerate(opponents):
            if (len(rows) + index) % 2 == 0:
                base = score(baseline, bot, seed)
                new = score(candidate, bot, seed)
            else:
                new = score(candidate, bot, seed)
                base = score(baseline, bot, seed)
            cells.append((base, new))
        rows.append((seed, _mean([a for a, _ in cells]), _mean([b for _, b in cells]),
                     [b-a for a, b in cells]))
    d = [_mean(row[3]) for row in rows]
    interval = bootstrap_mean_interval(d, resamples=resamples, rng_seed=rng_seed)
    return dict(games=4*len(seeds)*len(opponents),
                baseline=_mean([r[1] for r in rows]), candidate=_mean([r[2] for r in rows]),
                delta=_mean(d), ci95=interval,
                by_opponent=[_mean([r[3][i] for r in rows]) for i in range(len(opponents))],
                worst_seed=seeds[d.index(min(d))], rows=rows)


def take_away(first, second, seed):
    """Normal play. Initial size 5..60, legal removals 1, 3, 4. No hidden information."""
    n = random.Random(seed).randint(5, 60)
    turn, bots = 0, (first, second)
    step = 0
    while n:
        legal = [k for k in (1, 3, 4) if k <= n]
        # Same seed + turn index gives a repeatable random number for that turn.
        rng = random.Random(f"bot:{seed}:{step}")
        k = bots[turn](n, legal, rng)
        if k not in legal:
            raise ValueError(f"Illegal move {k} at n={n}")
        n -= k
        turn ^= 1
        step += 1
    return (0, 1) if turn == 0 else (1, 0)


def greedy(n, legal, rng):
    return max(legal)


def uniform(n, legal, rng):
    return rng.choice(legal)


def modular(n, legal, rng):
    return next((k for k in legal if (n-k) % 7 in (0, 2)), legal[-1])


if __name__ == "__main__":
    report = compare(take_away, greedy, modular, [uniform, greedy, modular], range(10000, 10200))
    report.pop("rows")
    print(report)
