"""Exact certificates for explicitly supplied finite mathematical models.

Run: python3 certificates.py MODE [input.json]. Omit the filename for stdin.
Inputs use integers, decimal JSON tokens, or rational strings. No solver needed.
The verifier does not establish that the supplied model matches a problem statement.
"""
import argparse
from fractions import Fraction as Q
import json
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(d, required, optional=""):
    require(isinstance(d, dict), "Expected a JSON object.")
    req, opt = set(required.split()), set(optional.split())
    require(req <= d.keys(), f"Missing fields: {sorted(req-d.keys())}")
    require(d.keys() <= req | opt, f"Unknown fields: {sorted(d.keys()-req-opt)}")


def number(x):
    require(type(x) in (int, str, Q), "Use integer, decimal or rational-string values.")
    return Q(x)


def index(x, n):
    require(type(x) is int and 0 <= x < n, "Vertex or action index out of range.")
    return x


def vector(v, n):
    require(isinstance(v, list) and len(v) == n, f"Expected {n} entries.")
    return [number(x) for x in v]


def matrix(a):
    require(isinstance(a, list) and a and isinstance(a[0], list) and a[0],
            "Expected a nonempty rectangular matrix.")
    return [vector(row, len(a[0])) for row in a]


def probability(v, n):
    result = vector(v, n)
    require(min(result) >= 0 and sum(result) == 1,
            "Probabilities must be nonnegative and sum exactly to 1.")
    return result


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def graph_data(d):
    n = d["n"]
    require(type(n) is int and n > 0, "n must be a positive integer.")
    s, t = index(d["source"], n), index(d["target"], n)
    require(isinstance(d["edges"], list), "edges must be a list.")
    edges = []
    for row in d["edges"]:
        require(isinstance(row, list) and len(row) == 3, "Use [from,to,cost_or_capacity].")
        edges.append((index(row[0], n), index(row[1], n), number(row[2])))
    return n, s, t, edges


def reachable(start, adj):
    seen, stack = {start}, [start]
    while stack:
        for v in adj[stack.pop()]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen


def shortest(d):
    """A feasible directed walk plus a feasible potential proves shortest-walk cost.

    path contains edge indices, to distinguish parallel edges. Repetition is allowed.
    h may be null outside the set of vertices on a source-to-target walk.
    """
    fields(d, "n edges source target path h")
    n, s, t, edges = graph_data(d)
    adj, rev = [[] for _ in range(n)], [[] for _ in range(n)]
    for u, v, _ in edges:
        adj[u].append(v)
        rev[v].append(u)
    active = reachable(s, adj) & reachable(t, rev)
    require(t in active, "Target is unreachable. This mode verifies a finite path optimum.")
    require(isinstance(d["h"], list) and len(d["h"]) == n, "Provide one potential per vertex.")
    h = {v: number(d["h"][v]) for v in active}
    for i, (u, v, w) in enumerate(edges):
        if u in active and v in active:
            require(h[v]-h[u] <= w, f"Potential inequality fails on edge {i}.")
    require(isinstance(d["path"], list), "path must be a list of edge indices.")
    current, value = s, Q(0)
    for edge_id in d["path"]:
        u, v, w = edges[index(edge_id, len(edges))]
        require(current == u, "The proposed walk is not connected.")
        current, value = v, value+w
    require(current == t, "The proposed walk does not end at target.")
    lower = h[t]-h[s]
    return dict(value=value, lower=lower, upper=value, gap=value-lower,
                exact=value == lower, checked_vertices=sorted(active))


def maxflow(d):
    """Nonnegative edge flows and a source-side cut certify maximum directed flow."""
    fields(d, "n edges source target flow cut")
    n, s, t, edges = graph_data(d)
    require(s != t, "Flow source and target must differ.")
    f = vector(d["flow"], len(edges))
    require(isinstance(d["cut"], list), "cut must list source-side vertices.")
    cut = {index(v, n) for v in d["cut"]}
    require(len(cut) == len(d["cut"]) and s in cut and t not in cut,
            "Cut must contain source once and exclude target.")
    balance = [Q(0) for _ in range(n)]
    for i, ((u, v, capacity), flow) in enumerate(zip(edges, f, strict=True)):
        require(0 <= flow <= capacity, f"Flow violates capacity on edge {i}.")
        balance[u] += flow
        balance[v] -= flow
    require(all(balance[v] == 0 for v in range(n) if v not in (s, t)),
            "Flow conservation violated.")
    value = balance[s]
    require(value >= 0 and balance[t] == -value, "Invalid net source/target flow.")
    upper = sum(c for u, v, c in edges if u in cut and v not in cut)
    return dict(value=value, lower=value, upper=upper, gap=upper-value,
                exact=value == upper)


def assignment(d):
    """Square minimum-cost perfect assignment, dual u_i+v_j <= cost_ij."""
    fields(d, "cost matching u v")
    cost = matrix(d["cost"])
    n = len(cost)
    require(len(cost[0]) == n, "Use a square assignment matrix.")
    p = d["matching"]
    require(isinstance(p, list) and len(p) == n, "Provide one column per row.")
    require({index(j, n) for j in p} == set(range(n)), "Matching must be a permutation.")
    u, v = vector(d["u"], n), vector(d["v"], n)
    for i, row in enumerate(cost):
        for j, c in enumerate(row):
            require(u[i]+v[j] <= c, f"Dual inequality fails at ({i},{j}).")
    value, lower = sum(cost[i][p[i]] for i in range(n)), sum(u)+sum(v)
    return dict(value=value, lower=lower, upper=value, gap=value-lower,
                exact=value == lower)


def two_payoffs(d):
    a, b = matrix(d["A"]), matrix(d["B"])
    require(len(a) == len(b) and len(a[0]) == len(b[0]), "A and B must have equal shapes.")
    return a, b, len(a), len(a[0])


def nash(d):
    """Verify two-player independent mixed strategies by every pure deviation."""
    fields(d, "A B p q")
    a, b, n, m = two_payoffs(d)
    p, q = probability(d["p"], n), probability(d["q"], m)
    row = [dot(x, q) for x in a]
    col = [dot(p, x) for x in zip(*b)]
    pay1, pay2 = dot(p, row), dot(q, col)
    gains = [max(row)-pay1, max(col)-pay2]
    return dict(payoffs=[pay1, pay2], deviation_gains=gains,
                best_responses=[row.index(max(row)), col.index(max(col))],
                nash_conv=sum(gains), exact=all(x == 0 for x in gains))


def correlated(d):
    """Verify CE or CCE inequalities for a joint distribution. No independence assumed."""
    fields(d, "A B joint concept")
    require(d["concept"] in ("ce", "cce"), "concept must be ce or cce.")
    a, b, n, m = two_payoffs(d)
    mu = matrix(d["joint"])
    require(len(mu) == n and len(mu[0]) == m, "joint shape must match payoffs.")
    require(all(x >= 0 for row in mu for x in row) and sum(map(sum, mu)) == 1,
            "Joint probabilities must be nonnegative and sum to 1.")
    marg1, marg2 = list(map(sum, mu)), [sum(col) for col in zip(*mu)]
    best_gain, conditional, witness = Q(0), Q(0), None
    full_gains = []
    for player, count in [(0, n), (1, m)]:
        total_gain = Q(0)
        recommendations = range(count) if d["concept"] == "ce" else [None]
        for recommended in recommendations:
            recommendation_gain = Q(0)
            for action in range(count):
                gain = sum(mu[i][j] * ((a[action][j]-a[i][j]) if player == 0
                                     else (b[i][action]-b[i][j]))
                           for i in range(n) for j in range(m)
                           if recommended is None or (i if player == 0 else j) == recommended)
                if gain > best_gain:
                    best_gain, witness = gain, dict(player=player, recommended=recommended,
                                                    action=action)
                recommendation_gain = max(recommendation_gain, gain)
                mass = 1 if recommended is None else (marg1 if player == 0 else marg2)[recommended]
                if mass:
                    conditional = max(conditional, gain/mass)
            total_gain += recommendation_gain
        full_gains.append(total_gain)
    return dict(concept=d["concept"], max_constraint_gain=best_gain, deviation_gains=full_gains,
                max_conditional_gain=conditional, deviation=witness, exact=best_gain == 0)


def mdp(d):
    """Discounted finite fully observable MDP, maximize expected reward.

    rewards[s][a] is immediate expected reward. transitions[s][a] sums to one.
    policy[s] is an action index, optional. If absent, take a greedy action for value.
    All residuals and conservative sup-norm bounds are exact rational numbers.
    """
    fields(d, "gamma rewards transitions value", "policy")
    gamma = number(d["gamma"])
    require(0 <= gamma < 1, "Require discount 0 <= gamma < 1.")
    rewards = d["rewards"]
    require(isinstance(rewards, list) and rewards, "Need at least one state.")
    n, trans = len(rewards), d["transitions"]
    require(isinstance(trans, list) and len(trans) == n, "One transition row per state required.")
    value = vector(d["value"], n)
    qs = []
    for s, actions in enumerate(rewards):
        require(isinstance(actions, list) and actions, "Every state needs at least one action.")
        require(isinstance(trans[s], list) and len(trans[s]) == len(actions),
                "Rewards and transitions must describe identical actions.")
        qs.append([number(r)+gamma*dot(probability(trans[s][a], n), value)
                   for a, r in enumerate(actions)])
    greedy = [row.index(max(row)) for row in qs]
    policy = d.get("policy", greedy)
    require(isinstance(policy, list) and len(policy) == n, "One policy action per state required.")
    policy = [index(a, len(qs[s])) for s, a in enumerate(policy)]
    residual = max(abs(max(qs[s])-value[s]) for s in range(n))
    p_residual = max(abs(qs[s][policy[s]]-value[s]) for s in range(n))
    return dict(greedy=greedy, policy=policy, residual=residual, policy_residual=p_residual,
                value_error_bound=residual/(1-gamma),
                policy_value_error_bound=p_residual/(1-gamma),
                policy_loss_bound=(residual+p_residual)/(1-gamma),
                value_exact=residual == 0, exact=residual == 0 and p_residual == 0)


def infeasible(d):
    """Verify a Farkas witness for Ax <= b. x is unrestricted unless nonnegative=true."""
    fields(d, "A b y", "nonnegative")
    a = matrix(d["A"])
    m = len(a)
    b, y = vector(d["b"], m), vector(d["y"], m)
    flag = d.get("nonnegative", False)
    require(type(flag) is bool and min(y) >= 0, "Use Boolean nonnegative and weights y >= 0.")
    coeff = [dot(y, c) for c in zip(*a)]
    require(all(c >= 0 if flag else c == 0 for c in coeff),
            "Weighted left side does not prove nonnegativity for the chosen domain.")
    rhs = dot(y, b)
    require(rhs < 0, "Need a strictly negative weighted right side.")
    return dict(infeasible=True, weighted_coefficients=coeff, weighted_rhs=rhs)


MODES = dict(shortest=shortest, maxflow=maxflow, assignment=assignment, nash=nash,
             correlated=correlated, mdp=mdp, infeasible=infeasible)


def unique(pairs):
    out = dict(pairs)
    require(len(out) == len(pairs), "Repeated JSON keys.")
    return out


def bad_constant(text):
    raise ValueError(f"Non-finite JSON number {text}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES)
    parser.add_argument("input", nargs="?", type=argparse.FileType("r", encoding="utf-8"),
                        default=sys.stdin)
    parser.add_argument("--require-exact", action="store_true",
                        help="Exit 1 after printing valid but inconclusive certificates.")
    args = parser.parse_args()
    try:
        data = json.load(args.input, parse_float=Q, parse_constant=bad_constant,
                         object_pairs_hook=unique)
        result = MODES[args.mode](data)
        print(json.dumps(result, default=str, allow_nan=False,
                         ensure_ascii=False))
        if args.require_exact and not result.get("exact", result.get("infeasible", False)):
            sys.exit(1)
    except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError) as exc:
        parser.error(str(exc))
