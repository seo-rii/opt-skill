# Tools for Computation and Certificate Checking

## Contents

1. Choose a command by objective
2. Four basic computations
3. Shortest-path, flow, and assignment certificates
4. Equilibrium, correlated distribution, and MDP certificates
5. Infeasibility and formal proofs
6. Counterexample search and matches
7. When you need additional tools

## 1. Choose a Command by Objective

A **certificate** is information submitted alongside a solution to verify a bound on its value. Examples include vertex potentials for a shortest path, a cut for maximum flow, and row and column weights for an assignment. Checking a certificate can be much simpler than finding the solution.

Run the commands below from the skill directory. From another working directory, use an absolute path to the script. Keep problem-specific files in your working directory. The Python tools require Python 3.10 or later. If the source is read-only, copy the scripts you need along with their dependencies in the same directory.

| Objective | Command |
|---|---|
| Win, loss, or draw, zero-sum mixed strategies, LP bounds, paired experimental differences | `python3 scripts/opt.py MODE case.json` |
| Shortest path, maximum flow, assignment, NE, CE, CCE, discounted MDP, infeasibility | `python3 scripts/certificates.py MODE case.json` |
| Require successful certification through the exit code | Add `--require-exact` to the `certificates.py` command. |
| Check for a better solution or a counterexample to a recurrence | `python3 scripts/smt_check.py model.smt2` |
| A small optimality theorem in Lean | `lean scripts/Optimality.lean` |
| Verify finite games and Nash equilibria in Lean | In the [dedicated project](lean-games.md), run `lake build`, then `lake env lean CheckNash.lean` and `lake env lean NashCertificate.lean`. |
| Compare implementations and shrink counterexamples | Use `find` from `scripts/stress.py`. |
| Evaluate against fixed opponents with alternating sides | Use `compare` from `scripts/arena.py`. |

Both JSON commands read standard input if you omit the filename. Put the JSON object for the desired mode in `case.json`. Indices are zero-based. Use integers or fractions such as `"2/3"` to keep the arithmetic exact. JSON decimals are parsed as their exact decimal values, which still carry any uncertainty from the measurements they represent.

**Check certification separately from successful execution.** A successful run can produce `exact=false`. Read the `exact`, `gap`, and deviation-gain fields in the JSON. With `--require-exact`, `certificates.py` exits with 0 for a sufficient certificate, 1 for a valid result without a proof, or 2 for an input or computation error. In the `infeasible` mode, `infeasible=true` indicates successful certification.

Each certificate applies to the mathematical model you supplied. A mistranslation of the original statement can invalidate the conclusion for that problem. The checker verifies inequalities using rational arithmetic. The Lean kernel does not verify the Python implementation as part of this check.

## 2. Four Basic Computations

### graph

```json
{"edges":[[],[1],[1,0],[2],[2,4]],"terminal_wins":false}
```

Run `python3 scripts/opt.py graph case.json`. In `edges[i]`, list the vertices reachable after one move. Players alternate turns and infinite play is a draw. Set `terminal_wins` to `true` if a player with no legal move wins. The resulting `wdl` labels are L,D,W,L,D. Moving from 2 to 0 wins. If there is no recommended move, `move` is `null`.

From Python, you can also pass a list of hashable states and a successor function to `solve_graph` in [exact.py](../scripts/exact.py). Every successor must appear in the list. This simple mode assumes alternating turns, deterministic transitions, and a single terminal convention for all vertices.

### matrix

```json
{"A":[[2,-1],[-3,4]],"p":["7/10","3/10"],"q":["1/2","1/2"]}
```

This is a two-player zero-sum game in which the row player maximizes the payoff. In `opt.py matrix`, `lower` and `upper` are both 1/2 and `exact` is `true`. If a gap remains, inspect `worst_column` and `best_row` for weaknesses. Use the bounds to decide optimality.

If both `p` and `q` are omitted, SciPy's `linprog` finds candidates, which are then checked against the original matrix using exact fractions. An exact positive affine transformation normalizes large offsets and scales. Rational reconstruction can leave a gap. If `exact` is `false`, report the gap or use a rational solver. Checking supplied probabilities works without SciPy.

### lp

```json
{"sense":"max","A":[[1,1],[1,0]],"b":[4,2],"c":[3,2],"x":[2,2],"y":[2,1],"integer":true}
```

Here `x` is the candidate solution and `y` supplies weights for the constraints. In `opt.py lp`, `value` and `dual` are both 10. The standard maximization form requires x,y≥0, Ax≤b, and Aᵀy≥c. The minimization form uses Ax≥b and Aᵀy≤c. Multiply both sides by −1 to reverse a row's inequality. Represent an equality as two inequalities.

Set `integer` only if **every component of x must be an integer**. With integer objective coefficients as well, you can round the upper bound down and the lower bound up. For a mixed-integer model, check the continuous-relaxation bound and the candidate's integrality conditions separately.

### pairs

```json
{"sense":"min","rows":[[101,10,8],[102,12,13],[103,9,7]]}
```

Each row gives [independent input ID, baseline score, candidate score]. A `mean_gain` of 1 from `opt.py pairs` indicates a mean cost reduction of 1. The candidate performed worse on ID 102. The endpoints of `approx_ci95` from resampling groups of seeds are fraction strings too. The statistical interval is approximate even though its arithmetic is exact.

Treat variants of one input as related observations. If the official score aggregates ratios or ranks, compute that aggregation separately. These three inputs illustrate usage and provide too little information for a general performance claim.

## 3. Shortest-Path, Flow, and Assignment Certificates

### shortest

```json
{"n":4,"edges":[[0,1,3],[1,2,-1],[0,2,5],[3,3,-1]],"source":0,"target":2,"path":[0,1],"h":[0,3,2,null]}
```

Run `certificates.py shortest`. Each edge has the form [source, destination, cost]. Entries in `path` are **edge indices**, so parallel edges stay distinguishable. The checker uses h(v)−h(u)≤cost and takes h(target)−h(source) as a lower bound. A walk with the same length is shortest. The value here is 2.

A vertex outside every source-to-target walk can have potential `null`. The negative cycle at vertex 3 does not affect this answer. A negative cycle reachable from the source and capable of reaching the target rules out a finite shortest-walk certificate. This mode verifies walks, where vertices and edges may repeat. A simple-path requirement needs a separate check.

### maxflow

```json
{"n":4,"edges":[[0,1,3],[0,2,2],[1,2,1],[1,3,2],[2,3,3]],"source":0,"target":3,"flow":[3,2,1,2,3],"cut":[0]}
```

Each entry in `edges` is [source, destination, capacity]. The `flow` array gives the flow on each edge, and `cut` lists the vertices on the source side. Check capacity and conservation and match the flow value 5 with the cut capacity 5. The certificate fails if an intermediate vertex violates conservation. This certificate covers single-commodity directed maximum flow with zero lower bounds. If the problem has lower bounds or vertex demands, use a valid transformation and verify its inverse.

### assignment

```json
{"cost":[[4,1],[2,3]],"matching":[1,0],"u":[1,2],"v":[0,0]}
```

This minimizes the cost of assigning each row and column in a square cost matrix exactly once. The column assigned to row i is `matching[i]`. Check every uᵢ+vⱼ≤costᵢⱼ and the actual cost of the assignment. The candidate cost and the lower bound are both 3. For forbidden combinations, rectangular assignments, or multiple assignments, first explain why the transformation to this format is valid. Potentials u and v may be negative.

## 4. Equilibrium, Correlated Distribution, and MDP Certificates

### nash

```json
{"A":[[3,0],[0,2]],"B":[[2,0],[0,3]],"p":["3/5","2/5"],"q":["2/5","3/5"]}
```

`A` gives the row player's payoffs and `B` gives the column player's payoffs. Check every pure unilateral deviation while the other player keeps their distribution. Both deviation gains are zero, so the independent mixed strategies above form a Nash equilibrium, with expected payoff 6/5 for each player. If a value in `deviation_gains` is positive, the corresponding `best_responses` entry witnesses the improvement. If the table lists only some strategies, the equilibrium check applies within that table. A Lean proof with the same payoffs and probabilities is in [NashCertificate.lean](../scripts/lean-game/NashCertificate.lean).

### correlated

```json
{"A":[[3,0],[0,2]],"B":[[2,0],[0,3]],"joint":[["1/2",0],[0,"1/2"]],"concept":"ce"}
```

This joint distribution recommends the same action to both players, with each action recommended half the time. Use `ce` to check a deviation made after receiving a recommendation. Use `cce` to check deviation to a fixed action chosen before receiving the recommendation. The distribution above is a correlated equilibrium. Keep the joint draws correlated.

- `max_constraint_gain` is the largest violation of any one recommendation-specific inequality.
- `deviation` is a witness for that inequality. It may differ from the witness that attains `max_conditional_gain`.
- `deviation_gains` gives the maximum gain over all deviation rules for each player. For CE, optimize the change separately for each recommendation, then combine the gains. For CCE, choose the best fixed action independently of the recommendation.
- `exact=true` means all conditions for the selected equilibrium concept hold. A violation of one CE inequality cannot serve as an upper bound on the overall deviation gain.

### mdp

```json
{"gamma":"1/2","rewards":[[1,0],[0]],"transitions":[[[1,0],[0,1]],[[0,1]]],"value":[2,0]}
```

For every action at every state, provide the immediate expected reward and the probability of each next state. This is a fully observable finite MDP with a discount factor in [0,1). Model a terminal state as a self-loop with reward 0. In the example, the best action in state 0 earns 1 and stays there, giving value 2.

If the Bellman `residual` is ρ, `value_error_bound` is ρ/(1−gamma). The checker also measures the residual of the chosen `policy` and returns a conservative upper bound on policy loss as `policy_loss_bound`. If you omit `policy`, it chooses actions greedily with respect to `value`. If the policy is suboptimal, `exact` is `false` even when `value_exact` is `true`.

This mode excludes γ=1, average reward, infinite action sets, hidden information, and opponent actions. The existence of a fixed point alone does not justify applying this error bound to those problems.

## 5. Infeasibility and Formal Proofs

### infeasible

```json
{"A":[[1],[-1]],"b":[1,-2],"y":[1,1]}
```

`certificates.py infeasible` checks that Ax≤b has no real solution. Combining the inequalities with y≥0 gives 0 on the left and −1 on the right, a contradiction. With `nonnegative=true`, all variables satisfy x≥0 and it suffices for the coefficients of the weighted left side to be nonnegative.

Integer infeasibility alone does not imply that this certificate exists. If the real relaxation is infeasible, the integer problem is infeasible as well. A failed search among a few positive choices of y leaves feasibility unresolved.

### Z3

```bash
python3 scripts/smt_check.py scripts/packing.smt2
python3 scripts/smt_check.py scripts/takeaway.smt2
```

Supply one trusted SMT-LIB constraint set ending with a single `(check-sat)`. This requires the Z3 executable, Python's `z3-solver` package, or the system `libz3`. The default limit is 10 seconds per query. On `sat`, print the variable values and substitute them into the original problem. On `unsat`, **the supplied formula** is infeasible. Confirm which counterexample the formula represents using [Solver Modeling](solver-modeling.md). Treat `unknown` and timeouts as inconclusive.

### Lean

```bash
lean scripts/Optimality.lean
```

[Optimality.lean](../scripts/Optimality.lean) contains a concrete optimality theorem with value 10 and a general upper-bound certificate theorem. The printed axioms were checked in Lean 4.35.0 and 4.37.1. Recheck with the version in your environment. Within a project, you can use `lake env lean`. See also the [Lean workflow](lean.md).

### Using GameTheory with Lean

[CheckNash.lean](../scripts/lean-game/CheckNash.lean) runs `#check ExistsNashEq` and `#print axioms ExistsNashEq`. Build it with Lake from the directory that contains it, following the [build and application steps](lean-games.md). This requires Mathlib and an external library. For a request to verify a single value, you can start with the `nash` mode above.

## 6. Counterexample Search and Matches

- Pass the input collection, an independent reference solver, and the candidate solver to `find` in [stress.py](../scripts/stress.py). Provide `valid` to recognize legal inputs, `smaller` to produce smaller candidates, and `size` to measure size. Keep the runs reproducible. Use `equivalent` to compare feasibility and scores when multiple answers are possible.
- `reduced` is the counterexample found under the chosen reduction method and budget. A smaller counterexample may exist. Exceptions and timeouts are separate failures, and shrinking an input can make its timeout disappear.
- Compile C++ with the allowed language standard, for example with `g++ -std=c++20 -O2 solution.cpp -o solution`. Check the actual binary's output, exit status, and runtime independently of any Python translation.
- For `compare` in [arena.py](../scripts/arena.py), provide `play(first, second, seed)`, which resets state on every call and returns the two scores in order. Handle time limits and penalties for invalid moves in the official referee.
- Compare baseline and candidate on identical opponents, seeds, and starting sides. The means, differences, and confidence interval endpoints are `Fraction` values, preserving small improvements over large baseline scores. Convert to decimal only when needed for visualization.
- Running `scripts/arena.py` directly executes an example with three opponents, 200 seeds, and 2,400 matches. `ci95` is an approximate interval for the fixed opponent list and independent seeds. See [Experiment Design](experiments.md) for assumptions.

## 7. When You Need Additional Tools

Check what the problem requires and what your environment already supports before installing external packages.

| Required capability | Tools to consider |
|---|---|
| Integer, logical, and scheduling constraints | [OR-Tools CP-SAT](https://developers.google.com/optimization/cp/cp_solver), [Z3](https://github.com/Z3Prover/z3) |
| Continuous and integer linear programming and verification | SciPy/HiGHS, PyGambit, exact rational certificates |
| Game search and imperfect information | [OpenSpiel](https://github.com/google-deepmind/open_spiel) |
| Combinatorial games and sequence conjectures | [impartial-games](https://github.com/beling/impartial-games), [CGSuite](https://github.com/aaron-siegel/cgsuite), [OEIS](https://oeis.org/) |
| Formal proofs | [Official Lean guidance](https://github.com/leanprover/skills), [Lean LSP](https://github.com/oOo0oOo/lean-lsp-mcp), [Combinatorial games](https://github.com/vihdzp/combinatorial-games), [EconCSLib](https://github.com/gametheoryinlean/EconCSLib) |
| Tuning and strategy implementation improvements | Optuna, Pahcer, ShinkaEvolve, ALE-Bench |

Record the external tool's version, input semantics, and tolerance criteria. Report execution only for tools you actually ran. Install external tools separately from the skill.
