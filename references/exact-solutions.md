# Exact answers and optimality claims

Use this when the answer must be exact, or when the conclusion claims optimality, a forced win, or a guarantee. For an average score over random inputs, return to [score improvement](../SKILL.md#3-improve-an-average-score).

## Contents

1. Compare representations for difficult problems.
2. Find an exact solution.
3. Make the four parts of an optimality claim explicit.
4. Get unstuck while reading the statement.

## 1. Compare representations for difficult problems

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

## 2. Find an exact solution

1. **Work by hand.** Write down the smallest legal input, one with a single choice, and one with a tie. For a game, work backward through at least three positions from the end.
2. **Build a slow, trustworthy reference solution.** Enumerate every case for small inputs and recompute scores from the original statement. Keep the reference solution independent of the candidate's formulas, pruning, and symmetry reductions.
3. **Improve efficiency.** Look for repeated calculations, redundant choices, and states with identical futures. For each omission, explain why it preserves the answer. Compare worst-case time and space with the actual limits. Support complexity and pruning claims with proofs appropriate to each claim.
4. **Look for counterexamples.** Compare exhaustively within a small range, then test boundaries, asymmetries, blocked states, duplicates, and long paths. When results differ, shrink the input while preserving the failure and use the statement to identify whether the candidate, reference solution, or checker is wrong. Rerun the same input after the fix.
5. **Prove correctness.** Show that the answer is feasible and that no better answer exists. If you deliver code, match the proof's states to the implementation's variables, initialization, update order, and integer ranges. If optimality remains open, try a different proof method and report the bounds and remaining gap.

## 3. Make the four parts of an optimality claim explicit

1. **Proposition.** Define the admissible input I, the type of an answer x, feasibility F(I,x), and the objective f(I,x). For minimization the goal is `F(I,a) ∧ ∀x, F(I,x) → f(I,a)≤f(I,x)`. Specify whether the proof concerns one input or the algorithm on every input.
2. **Feasibility.** Reconstruct candidate a and check every original requirement. For a strategy, check that it uses only available observations and that play terminates or its value is well-defined.
3. **Optimality.** Choose a valid argument, such as induction, an exchange argument, monotonicity, duality, exhaustive search, an infeasibility certificate, or strategies for both players in a game. In minimization, if the lower bound L on all feasible costs equals the candidate cost U, the candidate is optimal. Otherwise report the certified gap U−L.
4. **Coverage and implementation.** Check the correspondence between the statement and model, proof states and program variables, and real numbers and their integer or floating-point representations. With Lean, fix the specification, compile every theorem, and inspect its axiom dependencies. Discharge proof obligations without `sorry`, unchecked axioms, or assumptions that already assert the conclusion.

The program that finds a solution can be separate from the program that checks its certificate. This skill includes exact rational checks for shortest paths, maximum flow, assignment, Nash, CE, CCE, discounted MDPs, and Farkas infeasibility certificates. These checks perform calculations against the stated mathematical model. Proving the checkers themselves correct in Lean is a separate task. Read the solver's termination status, tolerances, and remaining gap together.

## 4. Get unstuck while reading the statement

In rock-paper-scissors, play paper against an opponent who always plays rock. If the opponent knows your strategy and chooses simultaneously, check whether the rules allow mixed strategies. If the opponent chooses after seeing your move, they can win every time.

**If you get stuck, fill in these five lines.**

- At each step, I choose ___.
- The conditions that forbid this choice are ___.
- I know ___ and cannot observe ___.
- After the choice, ___ changes.
- The final score is computed from ___.

If any line is still blank, work through a small input by hand. Keep unknown facts as variables and record which conditions you have confirmed.
