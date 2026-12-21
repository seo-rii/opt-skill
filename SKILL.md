---
name: opt-skill
description: >-
  Model game theory, algorithmic contest, combinatorial optimization, and numerical
  optimization problems. Find exact solutions, winning strategies, and equilibria,
  prove correctness or optimality, and improve score-based strategies through
  experiments. Use for large-scale state and variable design, aggregation,
  decomposition, column generation, Nim, Grundy numbers, minimax, Nash equilibria,
  imperfect information, MDPs, greedy algorithms, dynamic programming, graph
  algorithms, LP, MILP, CP-SAT, Z3, Lean 4 proofs with GameTheory and ExistsNashEq,
  axiom checks for mixed Nash equilibria, counterexamples, bounds and approximation
  ratios, AHC, or bot matches.
---

# opt-skill

Start by stating in one sentence what counts as a correct answer. For explanation requests, give the relevant principles and examples. For requests to solve, implement, or verify something, deliver the result itself. Answer in the user's language unless they specify another. Follow the steps below and start with the two to four references that apply to the current problem. Check the prerequisites of each technique before applying it.

## 1. Read the problem statement closely

Use the statement, input and output formats, judge, and supplied code to answer the following questions. Ask briefly only when an unresolved interpretation would change the answer. Continue with any analysis that applies either way.

1. **What do you need to deliver?** Examples include a win or loss, an optimal value, the choices that attain it, the next move, or a program that acts each turn.
2. **What is allowed?** Write down the input sizes, legal choices, termination conditions, ties, exceptions, and time and memory limits. Check numeric ranges, acceptable errors, and the scoring formula.
3. **Who knows what, and when?** Identify the opponents, turn order, simultaneous choices, private information, and random events.
4. **What is the comparison criterion?** Use the one specified in the problem, such as minimum cost, maximum score, worst-case opponent, average performance against a fixed opponent, or Nash equilibrium.

In rock-paper-scissors, play paper against an opponent who always plays rock. If the opponent knows your strategy and chooses simultaneously, check whether the rules allow mixed strategies. If the opponent chooses after seeing your move, they can win every time.

**If you get stuck, fill in these five lines.**

- At each step, I choose ___.
- The conditions that forbid this choice are ___.
- I know ___ and cannot observe ___.
- After the choice, ___ changes.
- The final score is computed from ___.

If any line is still blank, work through a small input by hand. Keep unknown facts as variables and record which conditions you have confirmed.

## 2. Choose the relevant references

| When you encounter this | Start here |
|---|---|
| The state, variables, or constraints are unclear | Use [modeling fundamentals](references/modeling.md) to map the problem statement to a mathematical model and back. |
| A direct formulation is too large or couples subproblems | Use [large-scale modeling](references/large-problems.md) to consider reformulation, aggregation, decomposition, or delayed generation. Follow the [worked modeling examples](references/modeling-recipes.md) for scheduling, routing, cutting, and facility location. |
| One decision maker needs an exact maximum or minimum | Compare exhaustive search, greedy methods, branch and bound, and parameterized approaches in [exact algorithms](references/algorithms.md). |
| The problem depends on previous choices and current resources | Check state sufficiency, transitions, reconstruction, and optimization conditions in [dynamic programming](references/dynamic-programming.md). |
| Paths, connections, pairing, or flow describe the problem | Choose among shortest paths, SCCs, MSTs, matching, flow, and min-cost flow in [graph algorithms](references/graphs.md). |
| The game has alternating moves, wins and losses, cycles, or sums of games | Use [game search](references/games.md) to distinguish termination, draws, Grundy numbers, minimax, and alpha-beta pruning. |
| The problem involves mixed strategies, equilibria, best responses, or multiple stakeholders | Compare the goals of zero-sum games, Nash, CE, CCE, Stackelberg, and cooperative games in [equilibria](references/equilibria.md). |
| The problem has stochastic transitions, discounted payoffs, hidden state, or information sets | Check the assumptions behind MDPs, beliefs, sequence form, and CFR in [stochastic and imperfect-information games](references/stochastic-games.md). |
| You want a solver for logical, integer, or real constraints | Use [solver modeling](references/solver-modeling.md) to connect SAT, SMT, LP, MILP, and CP-SAT to solver statuses and certificates. |
| The problem involves continuous values, derivatives, convexity, or nonlinear objectives | Check constraints, global bounds, KKT conditions, and numerical error in [numerical optimization](references/numerical.md). |
| The goal is to improve a score within a time limit | Use [score improvement](references/search.md) to design feasible solutions, neighborhoods, SA, LNS, MCTS, and the search budget. |
| You are comparing or tuning strategies | Check independent samples, move order, validation sets, confidence intervals, and the cost of failures in [experimental design](references/experiments.md). |
| The conclusion claims optimality, a forced win, a universal guarantee, or an approximation ratio | Use [proof methods](references/proof.md) to write the quantifiers, invariants, induction, and bounds. Read [Lean](references/lean.md) when a machine-checked proof is needed. |
| You need to prove existence, verify a candidate, or build a counterexample for a game in Lean, or use `import GameTheory` | Use the Lake project in [game theory in Lean](references/lean-games.md). Use `ExistsNashEq G` for existence, `OptSkill.nash_iff_pure` for a specific candidate, and `OptSkill.approx_iff_pure` for approximate equilibrium. Check the final theorem's type and axiom dependencies. |
| You need to find implementation errors, flawed abstractions, or counterexamples | Run an independent reference solution, differential checks, input reduction, and solution reconstruction from [validation and counterexamples](references/validation.md). |
| You need to calculate a result, check a certificate, or run matches | Check input formats, commands, success criteria, and constraints in [verification tools](references/tools.md). |

If exactness and score improvement both matter, first solve small instances exactly. Use those solutions to uncover weaknesses in heuristics for larger instances. Submit an approximate solution only when the rules allow one.

## 3. Compare representations for difficult problems

1. **Build a small model directly from the statement.** Include all decisions, constraints, scoring rules, and observation times. On a small input, encode a hand-built solution and reconstruct an answer to the original problem from the model's solution.
2. **Quantify the sources of size.** Estimate the number of variables, constraints, nonzero coefficients, DP states, and transitions, and the bytes per state. With 2,000 tasks and one million candidate times, the task-time binary variables alone number two billion.
3. **Compare two to four candidate models.** Consider counting by type in place of item-level variables, using start and end intervals in place of enumerating all times, or generating path patterns on demand. Consider separating shared decisions from the easier decisions they determine. Aggregate similar-looking cases only after checking differences in deadlines, travel costs, and public information.
4. **State what each model preserves.** Use the table below and state precisely whether the model preserves solutions, optimal values, bounds, or strategy performance.
5. **Compare on small instances.** Compare the original problem's exhaustive search with the reduced model on optimal values, infeasibility, and reconstructed answers. For game abstractions, also compare what opponents observe and which actions they can take.
6. **Scale up and check against the original problem.** Measure time, memory, and the gap between bounds. Reconstruct the answer and evaluate it using the original constraints and scoring rules. If a gap remains, add valid constraints, variables, or bounds, and revisit the representation before using a larger solver.

| Kind of reformulation | What it yields for minimization | What to check |
|---|---|---|
| Exact correspondence | The optimal value and a reconstructible optimal solution | Do feasibility and cost survive both mappings between the original problem and the model? |
| Relaxation that weakens constraints | The relaxed optimum is a lower bound because the relaxation contains every original feasible solution | Use the relaxed optimum or a proven lower bound on it. A single relaxed feasible solution gives its own cost. |
| Restriction that allows only some choices | The cost of a reconstructed feasible solution is an upper bound | Check separately whether an omitted choice gives a better solution. |
| Empirical abstraction or partition | Empirical results until you establish a guarantee | Record verification against the original problem, counterexamples, errors, and failure cases. |

For maximization, reverse the direction of the bounds. Restricting both players' strategies can move the value in either direction. Compute a best response in the full game or establish a valid bound.

Choose a model that meets the accuracy and budget requirements. Build its variables, constraints, and reconstruction procedure, then validate them. When simplifying a model, check each omitted condition for its effect on the conclusion.

## 4. Find an exact solution

1. **Work by hand.** Write down the smallest legal input, one with a single choice, and one with a tie. For a game, work backward through at least three positions from the end.
2. **Build a slow, trustworthy reference solution.** Enumerate every case for small inputs and recompute scores from the original statement. Keep the reference solution independent of the candidate's formulas, pruning, and symmetry reductions.
3. **Improve efficiency.** Look for repeated calculations, redundant choices, and states with identical futures. For each omission, explain why it preserves the answer. Compare worst-case time and space with the actual limits. Support complexity and pruning claims with proofs appropriate to each claim.
4. **Look for counterexamples.** Compare exhaustively within a small range, then test boundaries, asymmetries, blocked states, duplicates, and long paths. When results differ, shrink the input while preserving the failure and use the statement to identify whether the candidate, reference solution, or checker is wrong. Rerun the same input after the fix.
5. **Prove correctness.** Show that the answer is feasible and that no better answer exists. If you deliver code, match the proof's states to the implementation's variables, initialization, update order, and integer ranges. If optimality remains open, try a different proof method and report the bounds and remaining gap.

## 5. Improve a score

1. Build a feasible baseline solution that can be returned whenever the run stops. Fix the judge and limits, and measure running time.
2. Change one thing at a time on the same inputs. Replay failing inputs first. Validate incremental score updates and undo operations by recomputing the entire score. Include invalid outputs and timeouts in the reported results.
3. Reserve final evaluation inputs before tuning. For matches, use the same seeds with both move orders and play several opponents. Give the strategy only the observations the rules allow.
4. Track the best result separately from the current search state. At the end of the budget, rescore the best verified feasible solution. When possible, compute lower and upper bounds, an approximation ratio, or a best response. Report wins according to the opponents tested.

## 6. Make the four parts of an optimality claim explicit

1. **Proposition.** Define the admissible input I, the type of an answer x, feasibility F(I,x), and the objective f(I,x). For minimization the goal is `F(I,a) ∧ ∀x, F(I,x) → f(I,a)≤f(I,x)`. Specify whether the proof concerns one input or the algorithm on every input.
2. **Feasibility.** Reconstruct candidate a and check every original requirement. For a strategy, check that it uses only available observations and that play terminates or its value is well-defined.
3. **Optimality.** Choose a valid argument, such as induction, an exchange argument, monotonicity, duality, exhaustive search, an infeasibility certificate, or strategies for both players in a game. In minimization, if the lower bound L on all feasible costs equals the candidate cost U, the candidate is optimal. Otherwise report the certified gap U−L.
4. **Coverage and implementation.** Check the correspondence between the statement and model, proof states and program variables, and real numbers and their integer or floating-point representations. With Lean, fix the specification, compile every theorem, and inspect its axiom dependencies. Discharge proof obligations without `sorry`, unchecked axioms, or assumptions that already assert the conclusion.

The program that finds a solution can be separate from the program that checks its certificate. This skill includes exact rational checks for shortest paths, maximum flow, assignment, Nash, CE, CCE, discounted MDPs, and Farkas infeasibility certificates. These checks perform calculations against the stated mathematical model. Proving the checkers themselves correct in Lean is a separate task. Read the solver's termination status, tolerances, and remaining gap together.

## 7. Report the strength of the result accurately

- For maximization, show that candidate a is feasible and that score(x) ≤ score(a) for every feasible x. Reverse the inequality for minimization. In a game, check whether your strategy works against every opposing strategy.
- **Check counterevidence first.** If you claim the minimum cost is 39, one feasible solution with cost 33 under the same constraints refutes the claim, regardless of the true minimum.
- Distinguish a **completed proof**, an **exhaustive check within a stated range**, an **experimental result**, and an **untested hypothesis**. Report universal correctness, optimality for one instance, and scores against particular opponents as separate claims. Report Lean verification only after running the checker.
- Report measurements from actual runs. If code could not be compiled or run, mark its output as **expected** and explain why. Distinguish execution failures from a search that found no counterexample.
- Give the answer first. Then include the main idea, a small example, the correctness argument, complexity, code, and the scope and limits of validation as needed. For experiments, record the baseline, candidate, number of seeds, time, score differences, and regressions. Submit results or make external changes only at the user's request.
