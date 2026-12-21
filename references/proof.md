# Breaking an optimality claim into smaller proofs

## Contents

1. State the proposition
2. Check existence and termination
3. Choose a proof technique
4. Induction and loop invariants
5. Justify reductions and transformations
6. Match upper and lower bounds
7. Quantifiers in games and under uncertainty
8. Approximation guarantees and conclusions

## 1. State exactly what you want to prove

Read the symbols in words. ∀ means “for every,” ∃ means “there exists,” ¬ means “negation,” ∧ means “and,” ⇒ means “implies,” and ⇔ means “if and only if.”
Write Fᵢ(x) for feasibility of x on input I and fᵢ(x) for its score. For a single input, drop the subscript.

| Claim | What you need to show |
|---|---|
| a is feasible | F(a) |
| a maximizes the objective | F(a) ∧ ∀x (F(x) ⇒ f(x) ≤ f(a)) |
| a minimizes the objective | F(a) ∧ ∀x (F(x) ⇒ f(x) ≥ f(a)) |
| The optimal value is v | A feasible solution attains v, and every feasible value is at least as bad as v |
| The optimum is unique | a is optimal, and every solution with the same optimal value equals a |
| The algorithm is always correct | It terminates on every admissible input and returns a correct solution or correctly reports infeasibility |

1. State the ranges and units of the variables. Counting items and measuring a divisible quantity give different feasible spaces.
2. Account for boundary cases, ties, rounding points, and intermediate rewards in the objective.
3. Check candidate a against the original rules. Feasibility is required regardless of the score.
4. A single better feasible solution refutes optimality of a, regardless of the true optimal value.
5. Separate a proof for one input from a proof for the whole algorithm. Success on 100,000 inputs covers those cases. The universal claim needs an argument for arbitrary I.

For example, a feasible solution with cost 33 refutes a claimed minimum of 39 on the same input. To prove that 33 is optimal, you still need to rule out better values, such as 32.

## 2. Check that a solution exists and the computation terminates

- If no feasible solution exists, follow the problem's rules for reporting infeasibility.
- A real-valued objective on a nonempty finite feasible set attains both a maximum and a minimum. Preserve the restrictions that make the set finite.
- On infinite sets, distinguish a supremum from an attained maximum. On 0 ≤ x < 1, the supremum of x is 1 and every feasible x lies below it.
- If the objective can improve without bound, there is no finite optimum. For example, maximizing x subject to x ≥ 0 is unbounded.
- To use an existence theorem for a continuous function's maximum, check its hypotheses, such as a nonempty, closed, bounded domain. A strict inequality may exclude a boundary point required by the theorem.
- For recursion, find a nonnegative integer measure that decreases in each call, or a tuple that decreases lexicographically. Examples include array length, the number of undecided variables, and the number of remaining stones.
- For a loop, show that the termination measure decreases, stays nonnegative, and cannot be held constant through infinitely many iterations.
- Justify termination and time complexity separately. Code that stops after 2ⁿ steps may exceed the time limit for large n.
- For stochastic processes, distinguish almost-sure termination from finite expected running time. A process can stop with probability 1 while having infinite expected running time.

## 3. Choose a proof technique based on the structure

| Observed structure | Proof to try | Counterexample to look for first |
|---|---|---|
| There are few solutions | Exhaustive enumeration and completeness of the generator | A missed boundary case, symmetry, or ordering |
| The current answer depends on answers to smaller problems | Strong induction and DP transitions | Different histories merged into the same state |
| The algorithm takes the best-looking choice first | An exchange argument or a greedy stays-ahead proof | A change in weights, total count, or future constraints |
| The search prunes a branch | A rigorous upper or lower bound for that branch | An estimate used as a certified bound |
| Equivalent boards or solutions are merged | State correspondence and score preservation | A difference in move reconstruction or hidden information |
| A complex problem is reduced to another problem | A solution mapping and a relationship between objectives | A solver result that cannot be mapped back |
| A differentiable function is minimized | Convexity and optimality conditions | Another basin in a nonconvex problem |
| A bound on the score can be computed separately | A certificate that matches the candidate's value | A reversed inequality or incorrect integer rounding direction |

If a method gets stuck, record which hypothesis failed and try another technique. Justify each property before relying on it.

### Write an exchange argument in four sentences

1. “Choose an arbitrary optimal solution O.”
2. “Construct O′ by replacing one choice in O with the algorithm's choice g.”
3. “O′ satisfies every constraint and its objective value is at least as good.”
4. “Fix this choice and apply the same argument to the remaining problem.”

In interval scheduling, choosing the meeting that finishes earliest leaves at least as much room for later meetings. This proves that the greedy method maximizes the number of meetings. With different rewards per meeting, equally many meetings can have different scores. Compare the objective values after the exchange.

## 4. Fill in every part of the induction or invariant

### DP and recursion

1. Define the state in one sentence. For example, “the maximum value at exactly weight w using the first i items” specifies both the constraints and the objective.
2. Check the smallest states directly. Keep an infeasible state distinct from a feasible state worth zero.
3. Remove the final choice of a current optimal solution to identify its predecessor state. Show that the recurrence includes that choice.
4. Show that every option in the recurrence assembles into a solution that obeys the original rules. Together with step 3, this proves both directions.
5. Show that every predecessor is computed first or that the termination measure decreases on each recursive call.
6. If you computed only the value, check whether you can reconstruct choices attaining it. A proof of existence alone can suffice when that is all the problem asks for.

### Loops

State an invariant that holds immediately before each iteration. Prove all three steps.

- **Initialization.** The statement holds before the first iteration.
- **Preservation.** One execution of the loop body preserves it.
- **Termination.** The invariant and the exit condition imply the desired conclusion.

For example, in a binary search where an integer predicate P changes once from true to false, maintain P(lo) true and P(hi) false. When hi−lo=1, lo is the last true position. The midpoint calculation and update must always shrink the interval. Handle inputs for which a true or false endpoint is missing.

### Connection to the implementation

Mathematical integers are unbounded, while C++ integer types have finite ranges. Calculate the largest absolute values of sums, products, and distances, including intermediate results. When moving a formula tested with Python integers to a narrower type, verify those ranges again.
Check array bounds, initial infeasible values, update order, and tie handling against the definitions. If you proved only the mathematical theorem, state which parts of the submitted code you verified separately.

## 5. Justify reductions in states or choices

### State compression

1. State the rule mapping an original state s to its representative C(s).
2. For two states with the same representative, show how future legal moves and incremental scores correspond.
3. Map every original move to a representative move, and show how each representative move you use can be played in the original state.
4. Preserve terminal payoffs and whose turn it is. For stochastic transitions, preserve the probability assigned to each representative successor.
5. If there is hidden information, check that the representation reveals no new information to a player who could not distinguish the original states.

If you merge mirror images of a board, map the recommended move back to the original coordinates. In a knapsack problem, two states with the same current total can have different futures if different items remain.
In games, a two-way correspondence that matches every move of either player and preserves the payoff can establish that two states have the same future. A one-way correspondence may establish a bound. Check its direction.

### Dominance and pruning

- To discard state b because a dominates it, show that every continuation from b is possible from a and the final score is at least as good.
- In maximization, if every completion of a branch scores at most U and a feasible solution with score B is already known, prune the branch when U ≤ B if you need only one optimal solution.
- Keep tied branches when counting optimal solutions or listing all optimal strategies. In general-sum games, deleting weakly dominated strategies can remove equilibria.
- A time budget can leave branches unexplored. Optimality for those branches remains unproved until you establish a bound or examine them.

### Reduction to another problem

Write down the mapping of feasible solutions, the relationship between objective values, and the reverse mapping. Omitting an original feasible solution can produce a value worse than the true optimum. Admitting an extra solution can produce a value that the original problem cannot attain.
Prove both directions for an exact reduction. One direction may suffice for a bound. In maximization, a relaxation that expands the original feasible set gives an upper bound on the original optimum.

## 6. Match lower and upper bounds

For maximization, the value of a feasible solution is a lower bound L, and a value that bounds every feasible score from above is an upper bound U. For minimization, a feasible solution gives U, and a value no greater than any feasible cost gives L. Equality L=U proves optimality for the input.

### Example of combining constraints

Maximize 3x+2y for nonnegative integers x,y subject to x+y ≤ 4 and x ≤ 2.
Candidate (2,2) scores 10. For every feasible pair, 3x+2y=2(x+y)+x ≤ 2×4+2=10.
To find the weights, start with the coefficient 2 of y and multiply x+y ≤ 4 by 2. Take the remaining x from x ≤ 2.

Do the same in the general case. To maximize cᵀx subject to x ≥ 0 and Ax ≤ b, find weights y ≥ 0 with Aᵀy ≥ c.
Then cᵀx ≤ yᵀAx ≤ yᵀb. If the candidate value equals yᵀb, it is optimal. The inequality itself can be checked directly using weak duality.
For minimization with x ≥ 0 and Ax ≥ b, use y ≥ 0 and Aᵀy ≤ c to obtain yᵀb ≤ yᵀAx ≤ cᵀx.

| Problem | Feasibility witness | Certificate for the opposite bound |
|---|---|---|
| Shortest path | An actual path of length d | h(v)−h(u) ≤ w(u,v) for every edge, with a terminal-to-source potential difference of d |
| Maximum flow | A flow satisfying capacities and flow conservation | A cut separating source and sink with capacity equal to the flow value |
| Minimum-cost assignment | An actual one-to-one assignment | The sum of row and column potentials whose pairwise sums are bounded above by the costs |
| Matrix game | The minimum expected payoff guaranteed by distribution p | The maximum expected payoff attainable against the opponent's distribution q |

Check the certificate independently of the search procedure. When a numerical solver supplies weights, verify them with exact rational arithmetic or rigorous error bounds. See [solver modeling](solver-modeling.md) and [verification tools](tools.md).

## 7. Keep the quantifier order in games and under uncertainty

Let σ be your entire strategy and τ the opponent's entire strategy. A strategy maps each observable history to an action or a distribution over actions. Let U(σ,τ) be your payoff. If chance is involved, specify the expectation you use.

- “I can guarantee at least v against any opponent” means ∃σ ∀τ U(σ,τ) ≥ v.
- ∀τ ∃σ is a weaker claim that allows a different response to each opponent strategy. Require executable policies to use only information they can observe, including when choosing a response.
- If your strategy σ₀ satisfies U(σ₀,τ) ≥ v for all τ and the opponent's strategy τ₀ satisfies U(σ,τ₀) ≤ v for all σ, then v is the optimal value.
- In a finite matrix game, checking expected payoffs against all pure actions suffices to check all mixed actions. A mixture's payoff is a weighted average of those values.
- In an infinite strategy space, the worst opponent may fail to attain the infimum. The upper bound requires infτ U(σ,τ) ≤ v for every σ. One way to prove this is to exhibit a τ with payoff at most v+ε for each ε>0.
- For a general-sum Nash equilibrium, hold all other strategies fixed and check for a profitable deviation by one player. Maximizing total payoff and requiring equilibrium in every subgame are separate conditions.
- If you choose a solution before the unknown situation ω is revealed, the quantifiers are ∃x ∀ω. If you choose after revelation, they are ∀ω ∃x. If only part of the information is visible, optimize over policies that depend only on those observations.

For a **win–loss recurrence**, let P(s) mean that the player to move in state s loses. In a game that always ends, has no draws, alternates turns, and makes a player with no legal move lose, P(s) ⇔ ∀t∈succ(s), ¬P(t). In a state with no moves, the right-hand side is true. Give a well-founded measure for induction. With cycles, you must separately justify that the recurrence uniquely determines the desired win–loss classification.

## 8. Report the scope of a guarantee precisely

- If L < U, report the optimal value's interval [L,U] and gap U−L. Keep that gap until the bounds meet.
- For a nonnegative maximization objective, if the candidate value L satisfies L ≥ rU with 0 ≤ r ≤ 1, the candidate attains at least an r fraction of the optimum on that input.
- For minimization with 0 < L ≤ OPT ≤ U, the candidate costs at most U/L times the optimum. The ratio U/L requires a positive lower bound.
- To claim an approximation ratio for all inputs, prove the inequality for all inputs. Ratios computed on specific inputs are measurements for those instances.
- Adding a constant to all scores changes the ratio. For games with zero or negative payoffs, use an additive error ε or loss against a best response and give the payoff units.
- For randomized algorithms, state expectations and probability guarantees along with the order in which randomness, inputs, and opponents are chosen. Establish an expected-value claim across the randomness in the stated model.
- For convex differentiable minimization, appropriate KKT conditions can establish global optimality. Check convexity of the objective and inequalities, and linearity of equality constraints. Necessity of KKT may require an additional condition such as Slater's condition. A stationary point in a nonconvex problem needs a separate global optimality argument.
- Give the scope and evidence for your conclusion. State whether you carried out a mathematical argument, ran Z3, or checked the proof with the Lean kernel. For machine checking, see the [Lean procedure](lean.md).

## Primary sources

- For duality, KKT, and sufficient and necessary conditions, see [Boyd and Vandenberghe's Convex Optimization](https://web.stanford.edu/~boyd/cvxbook/).
- For checking that a formal statement matches the intended problem, see [Lean's proof validation documentation](https://lean-lang.org/doc/reference/latest/ValidatingProofs/).
