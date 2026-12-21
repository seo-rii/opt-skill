# Model a problem for a solver and verify the result

## Contents

1. Choose a solver
2. Connect the original problem and the model
3. Model variables and logical conditions
4. Check for a better solution
5. Interpret statuses and bounds
6. Linear programming certificates
7. Integer programming and CP-SAT
8. Real-valued, multiobjective, and iterative verification

## 1. Choose a tool based on the form of the model

| Expressions and objective | First tool to consider | What to check |
|---|---|---|
| Boolean choices and logical conditions | SAT | Does the Boolean formula express every intended condition? |
| Logic with integers, reals, arrays, or bit operations | SMT, such as Z3 | Check the operation semantics, the theories used, and the possibility of an unknown result. |
| Divisible quantities, linear constraints, and a linear objective | LP | Check numerical error, feasibility, and dual bounds. |
| Linear expressions with some integer or binary choices | MILP | Check integrality, linearization, and valid global bounds. |
| Finite integer ranges, ordering, scheduling, and resource constraints | CP-SAT | Check integer coefficients and ranges and the direction of conditional constraints. |
| Convex continuous optimization | An appropriate convex solver | Check convexity and the assumptions for error bounds and duality. |

Use solvers to obtain reference solutions on small instances as well. If the submission environment lacks the solver, use its results to verify an independent algorithm and write the submission separately.
Check the installed tools and versions first. If a library is unavailable, continue with exhaustive search or a direct inequality when either can solve the task.

## 2. Translate the original problem into a model in five steps

1. Define a variable for each actual decision. Record its meaning, units, allowed range, and whether it is integral.
2. Form a constraint for every condition in the problem and connect it to the relevant variables. Include unselected jobs, start and finish times, simultaneous events, and empty sets.
3. Express the objective that the actual evaluator computes. Apply penalties and rounding in the same order as the evaluator.
4. Explain how to encode an original solution as variable values and reconstruct an original solution from those values.
5. Check a small feasible solution and a clearly infeasible one to ensure the model accepts and rejects them as expected.

After reconstruction, rescore the solution under the original rules. If the score differs from the solver's objective, fix the model before optimizing further.

### Guarantees depend on what the model represents

- If feasible solutions correspond in both directions and the correspondence preserves the score, the model can solve the original problem exactly.
- If the model is a relaxation that includes every original solution, it gives an upper bound for maximization and a lower bound for minimization. A solution of the relaxation may violate the original constraints.
- If the model admits only some of the original solutions, use it to find feasible candidates. Its optimum applies to the restricted set.
- To prove that **no better solution exists**, the formula must include every better solution to the original problem. An arbitrarily small upper bound on a variable can break this requirement.

For example, the LP relaxation of integer x+y ≤ 5 allows fractional x,y as well. Since it retains every original solution, its maximum score is an upper bound. Adding a guess such as “x is probably at most 2” could remove a better integer solution.

## 3. Match variable semantics and logical directions

| Type | Meaning | Common mistake |
|---|---|---|
| Int | Mathematical integer | Omitting nonnegativity for natural numbers |
| Real | Mathematical real | Rounding a continuous solution and treating it as a valid integer solution |
| BitVec(w) | Arithmetic at exactly w bits | Assuming equivalence to unbounded integer arithmetic |
| Bool | True or false | Using a one-way implication as an equivalence |
| Array or function | Values indexed by arguments | Omitting index-domain constraints or the requirement to choose consistently given the same information |

- BitVec addition wraps at the selected width. Distinguish signed and unsigned comparisons. Derive the bit width from the problem's range before using a bit-vector model.
- In C++, signed integer overflow and same-width BitVec arithmetic have different semantics. When verifying an implementation, establish the conditions under which overflow cannot occur.
- Integer division and remainder on negative operands vary by language. For example, check whether C++'s −7/3 and SMT-LIB's div agree. Exclude zero denominators separately.
- Use rational arithmetic or an exact fraction string for 1/3. For measured values that were already approximate, state the uncertainty of the inputs.

### Build conditional constraints

“If b is true, then x ≥ 5” means b ⇒ x ≥ 5. When b is false, the implication places no restriction on x.
If b is equivalent to x ≥ 5, include both that implication and ¬b ⇒ x ≤ 4. The second formula assumes x is integral.
CP-SAT's `only_enforce_if` enforces the specified direction. Include both directions when required, as in the [official channeling example](https://developers.google.com/optimization/cp/channeling).

To express z ⇔ (a ∧ b) in SAT, include all of (¬z ∨ a), (¬z ∨ b), and (z ∨ ¬a ∨ ¬b). With just the first two clauses, setting z to false can bypass the intended condition.
When introducing auxiliary variables, check that for each assignment of the original variables, an appropriate assignment of auxiliary values exists exactly when the original condition holds.

## 4. Ask directly whether a better solution exists

For a maximization candidate a with score v, check **F(x) ∧ f(x)>v**. For minimization, check **F(x) ∧ f(x)<v**.
A counterexample requires a strict improvement. To enumerate all optima, establish the optimal value first, then fix f(x)=v and enumerate the solutions.

1. Check the original constraints F alone to establish that at least one feasible solution exists. If the original problem is infeasible, report that conclusion.
2. Substitute candidate a and check feasibility and score v independently.
3. Add the strict improvement constraint and run the check. Use a fresh model or explicitly remove temporary constraints from previous experiments.
4. If the result is sat, reconstruct the solution from the variables and check it against the original problem. Use it to improve the candidate if it is valid.
5. If the result is unsat, the model has no better solution. Use the correspondence from Section 2 to complete the proof for the original problem.
6. If the result is unknown or the solver times out, report the current candidate and established bounds. A silent log does not establish unsat.

### Two examples you can run

[packing.smt2](../scripts/packing.smt2) asks whether an integer solution has 3x+2y>10 under x+y ≤ 4, x ≤ 2, and x,y ≥ 0. Verify candidate (2,2). If the formula is unsat, 10 is optimal.
[takeaway.smt2](../scripts/takeaway.smt2) asks for n ≥ 0 where the losing-position formula for the game of removing 1, 3, or 4 items differs from the win/loss recurrence. Check without an upper bound, then use induction based on n decreasing with each move.

```bash
python3 scripts/smt_check.py scripts/packing.smt2
python3 scripts/smt_check.py scripts/takeaway.smt2
```

Until you have run the checks, label any described output as expected. The included checker accepts a single constraint set ending in one `(check-sat)`. For optimization commands or multiple checks, use the solver API directly.
See the [tools reference](tools.md) for precise usage. To verify what the result means, change 10 to 9 and check that the solver finds a strictly better feasible solution than the new threshold.

### Avoid vacuous proofs and account for limited search

The assumptions x ≥ 0 and x < 0 rule out counterexamples to every conclusion. Determine whether an unsat result comes from contradictory original constraints or from the strict improvement constraint.
Bounded model checking that finds no program error through step 100 covers only those steps. Prove a finite bound for the full execution or use an invariant that covers every step.
When possible, reformulate a claim over unbounded integers as a quantifier-free search for a counterexample. Supply separate reasoning for arbitrary infinite-game strategies or termination of recursive procedures.

## 5. Interpret solver statuses and bounds

| Result | Meaning | Next action |
|---|---|---|
| SAT | A model satisfies the constraints | Reconstruct the solution and check it against the original problem. |
| UNSAT | No model satisfies the constraints | Check for contradictory assumptions and missing cases in the search space. |
| FEASIBLE | The solver found a feasible solution | Record its score and the global bound separately. |
| OPTIMAL | The result meets the solver's stopping criteria for optimality | Check the allowed gap and numerical tolerances. Verify a certificate if needed. |
| INFEASIBLE | The model has no feasible solution | Check equivalence with the original problem, inputs, and constraint directions. |
| UNKNOWN or interrupted | The solver reached no conclusion | Use only verified feasible solutions and established bounds. |
| MODEL_INVALID or execution error | The model or run is invalid | Fix the model and run it again. |

See the [official CP-SAT guide](https://developers.google.com/optimization/cp/cp_solver) for the status definitions and integer-model requirements. Record how settings such as the objective gap limit affect the stopping criteria.
For maximization, feasible candidate ≤ true optimum ≤ global upper bound. For minimization, global lower bound ≤ true optimum ≤ feasible candidate. If the order is reversed, inspect the objective direction, rounding, or model.
Use the same model and scale for both bounds of an interval. Distinguish a bound for the current branch from a global bound covering all remaining branches.

An UNSAT core identifies a subset of jointly inconsistent constraints. Independent verification requires more than that list.
If you need a different level of assurance, independently check a proof log in a supported format, a small rational certificate, or a Lean theorem for the key claim. Record the solver judgment and the independent certificate check separately.

## 6. Check LP solutions and bounds with exact arithmetic

Consider the maximization form x ≥ 0, Ax ≤ b, with objective cᵀx. Check candidate x and weights y separately.

1. Check x ≥ 0 and Ax ≤ b.
2. Check y ≥ 0 and Aᵀy ≥ c.
3. Compute the candidate value cᵀx and the bound bᵀy. Equality proves optimality by [weak duality](proof.md).

The `lp` mode in the included `opt.py` checks x and y for this form using rational arithmetic. Replace a free variable z with z⁺−z⁻, where both variables are nonnegative. You can split an equality into two inequalities. Recheck the objective and dimensions after the transformation.
If you prove that every objective value is integral, you can round an exact maximization upper bound of 10.7 down to 10. If only some variables are integral or coefficients are fractional, prove that the rounding is valid before applying it.
After reconstructing a rational y from floating-point values, require every inequality to hold. A small reported error alone does not justify the `exact` label.

### Certify infeasibility

Consider Ax ≤ b with free real variables. If you find weights y ≥ 0 such that yᵀA=0 and yᵀb<0, the weighted sum of constraints gives 0 ≤ a negative number. This is one form of a Farkas certificate.
For example, adding x ≤ 1 and −x ≤ −2 with weight 1 each gives 0 ≤ −1. Include bounds when needed, such as writing x ≥ 0 as the row −x ≤ 0.
An infeasible integer model may have a feasible LP relaxation. Establish integer feasibility separately if an LP infeasibility certificate is unavailable.

## 7. Encode integer choices and conditional constraints accurately

- Use 0–1 variables to select items. Express “at most one,” “exactly one,” and “at least one” as sum ≤1, =1, and ≥1, respectively.
- Define allowed start and end times precisely for ordering and resource constraints. If another job may start at the previous job's end time, check that the model uses half-open intervals [start,end).
- When using specialized constraints such as AllDifferent or NoOverlap, consult the documentation for the installed version on optional jobs and conditional support.
- When converting rational coefficients to integers, multiply by a common denominator to preserve the inequality. Truncating decimals changes the problem. Check the solver's integer range after rescaling.

### Derive a numerical big-M constant

Suppose 0 ≤ x ≤ 10 and b∈{0,1}, and x ≤ 3 is required only when b=1. Write x ≤ 3+7(1−b).
For b=0, this gives x ≤ 10, preserving the full original range. For b=1 it gives x ≤ 3. The original upper bound of 10 justifies M=7.
With M=2, the model imposes x ≤ 5 even when b=0, losing feasible solutions. An unnecessarily large M can weaken the relaxation and increase the effect of floating-point errors. Consider a tight bound or an indicator constraint where available.
See [Gurobi's numerical documentation](https://docs.gurobi.com/projects/optimizer/en/current/concepts/numericguide/tolerances_scaling.html) for integrality, tolerances, and scaling issues.

Finding a better candidate in branch and bound still leaves unexplored branches to account for. Record the completion status, remaining bound, and stopping reason together.
If the global lower and upper bounds differ, try a stronger relaxation, valid cuts, variable ordering, or a warm start. Prove that each cut holds for all original solutions before adding it.

## 8. Real-valued, multiobjective, and iterative verification

- In real-valued maximization under x<1, the feasible point 0.999 does not attain a maximum. See the [Z3 optimization documentation](https://microsoft.github.io/z3guide/docs/optimization/arithmeticaloptimization/) for unbounded objectives and strict inequalities.
- To prove a nonlinear local solver's result is globally optimal, provide evidence such as convexity, a global bound, interval arithmetic, or a problem-specific inequality. The solver's stopping condition alone is insufficient.
- For a lexicographic objective, establish the first objective's optimum v₁ and hold it fixed while optimizing the second. Before replacing the two objectives with M·f₁+f₂, align their optimization directions, find the smallest positive gap Δ between distinct values of the first objective, and bound the total range R of the second. Prove MΔ>R. With an integer first objective, you can use Δ=1. A continuous objective may have no smallest positive gap or sufficient finite M, so use sequential optimization in that case.
- To prove Pareto optimality, rule out a solution that is at least as good on every objective and better on at least one. Positive weighted sums may miss some Pareto-optimal solutions.
- For strategies facing an opponent or unknown input, you can alternate between generating a candidate and searching for a counterexample. Add each counterexample to the constraints and find another candidate.
- Exhausting a restricted class of strategies establishes infeasibility only in that class. To guarantee that the iterative procedure completes, justify termination, for example by establishing a finite candidate space.

## Primary sources

- [Programming Z3](https://theory.stanford.edu/~nikolaj/programmingz3.html) covers models, assumptions, unsatisfiable cores, proofs, and bounded model checking.
- [SMT-LIB Ints](https://smt-lib.org/theories-Ints.shtml) specifies the exact semantics of div and mod.
- [Boyd and Vandenberghe's textbook](https://web.stanford.edu/~boyd/cvxbook/) describes the assumptions for duality and Farkas certificates.
