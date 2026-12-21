# Turning a Problem into a Computational Model

## Contents

1. Objective and output
2. State and information
3. Defining variables
4. Multiple objectives and uncertainty
5. Numeric ranges and implementation
6. Computational budget
7. Questions to validate the model

## 1. Write Down the Objective and Output First

Read the problem statement and complete the sentence “For this input, choose ___ to maximize ___ subject to ___.” For a minimization problem, replace “maximize” with “minimize.” If the decision is still unclear, select a row from the table.

| Required output | What to model | What goes wrong if it is omitted |
|---|---|---|
| A single number | Whether that value is attainable and a global bound | The output is an upper bound that no solution attains |
| A list of items, edges, or an ordering | Choice variables and solution reconstruction | The optimal value is correct but the output is invalid |
| An action on each turn | A policy that maps observations to legal moves | A solution for one state is presented as a full strategy |
| Whether a solution is feasible | The conjunction of all required conditions | A high-scoring solution passes despite violating a condition |
| All solutions or their count | What constitutes a duplicate and whether distinct solutions can have the same value | Pruning designed to find one optimum discards other answers |
| An approximation or a high score | Allowed error, official scoring, and runtime budget | A proxy improves while the official score declines |

Read one sample input by hand and trace how a choice becomes an output. Check whether the submission expects a function, a class, standard input and output, or an interactive protocol. Output rules are a separate condition even when the objective value matches.

**Distinguish optimality for one input from correctness of a general algorithm.** Enumerating every route for a ten-city instance verifies optimality for that instance. Extending the claim to any number of cities requires correctness and termination on every allowed input.

## 2. Check That the State Captures Enough Information

A state stores the information that determines future choices and rewards. When compressing a history into a state, check the following.

1. Represent two distinct histories by the same state.
2. Check whether the same action is available after both histories.
3. Check whether the action leads to the same next state and incremental reward.
4. If there is a difference, add enough information to distinguish the histories.

| Apparent state | Information you may also need |
|---|---|
| Grid coordinates | Keys, remaining wall breaks, whose turn it is, and whether it is day or night |
| Set of visited cities | Last city, starting city, and remaining fuel |
| Number of stones | Previous take, pass rights, and whose turn it is |
| Public arrangement of cards | Your hand, the public action history, and information needed to estimate probabilities |
| Board position that can recur | Repetition count, remaining turns, and irreversible state changes |
| Prefix of a job list | End time for each machine and shared resource usage |

**Consider a route with one coupon.** Two paths can reach the same vertex at cost 5, with the coupon still available on one path and spent on the other. Expand each vertex to `(location, coupon used)` and then find a shortest path. Lower cost alone does not establish that a state with a spent coupon dominates one with a coupon available.

**Record the full environment state and the player's observation separately.** The referee may know every card, but the strategy must use only its own observations. Give the strategy two states with the same observation and compare the resulting action distributions. If the action changes with the random seed held fixed, hidden information may be leaking or the legal-move rule may be wrong.

When implementing simultaneous moves in code that processes players sequentially, keep the first player's choice hidden from the second. Compute the transition after collecting both actions.

## 3. Define the Variables

Record these four pieces in the vocabulary of the actual problem.

| Component | Example | Check |
|---|---|---|
| Variable | xᵢ=1 if you select item i, and 0 otherwise | Is it legal to choose half an item? |
| Domain | xᵢ∈{0,1}, start time sᵢ≥0 | Integer or real? Are there lower and upper limits? |
| Constraint | Σwᵢxᵢ≤W | Do the units match the input, and is equality allowed? |
| Objective | Maximize Σvᵢxᵢ | Are discounts, penalties, bonuses, and the order of rounding included? |

1. Show that the variables represent every legal solution. A model that excludes a possible optimum is too restrictive.
2. Reconstruct a concrete answer from the variables and check it against the statement. If the model admits solutions the statement forbids, check the candidate's feasibility separately.
3. Compare the modeled objective with the official score of the reconstructed answer. Avoid transformations that change the ordering of candidates.
4. Solve a **relaxation** first if helpful. A model that contains all original solutions and admits others gives an upper bound for maximization or a lower bound for minimization.
5. If you restrict the model to a particular class, the best solution found gives a lower bound for maximization or an upper bound for minimization. A search over that restricted set alone cannot establish global optimality.

In 0–1 knapsack, allowing fractional items yields an upper bound on the maximum score. Keeping only a subset of items yields a lower bound from the best score within that subset. State which way you changed the feasible set.

## 4. Multiple Objectives and Uncertainty

### Define the Comparison Rule for Multiple Objectives

- **Lexicographic priorities.** Optimize the first objective, fix its value with a constraint, and optimize the second. If you cannot certify the first optimum within the budget, overall lexicographic optimality remains unverified.
- **Weighted sum.** Take the weights and units from the statement. Weights you choose yourself encode assumptions about the user's preferences. Disclose them in the answer.
- **Pareto efficiency.** A solution is Pareto efficient if no other solution improves at least one objective without worsening any of the others. A single weighted sum need not find every Pareto-efficient solution to a discrete problem.
- **Objective with a constraint.** Put the limit in the constraints, as in “minimize cost with latency at most 10.” If you add a large penalty to the objective instead, prove when the penalty rules out all constraint violations.

To replace the lexicographic score `(completed count, -cost)` with `M × completed count − cost`, choose M greater than the largest possible cost difference. If costs can differ by 1,000, M=100 can reverse the priority of one completed item. When the first objective is real-valued and differences can be arbitrarily small, a single finite M may fail to encode the lexicographic ordering.

### State the Source of Uncertainty

| Objective | What to compute | What to check |
|---|---|---|
| Expected value with known probabilities | Sum the reward times the probability for each case | This establishes an average over the distribution |
| Protection against the worst case | Minimum reward over all admissible scenarios | Define the set of admissible scenarios precisely |
| Chance constraint | Whether the probability of failure is within the limit | A small sample with zero failures is insufficient to infer a zero probability |
| Tail risk | The distribution over large losses and how you aggregate them | A better mean can come with worse losses in the tail |
| Online decision | An action based on information revealed so far | A choice made with knowledge of future inputs is an offline benchmark |
| Adaptive decision | What can be decided again after an observation | The quantifiers must reflect the timing and the available information |

**Check whether you can see the coin before choosing.** Suppose A scores 10 and B scores 0 on heads, with the scores reversed on tails. Choosing before seeing the outcome gives a best expected score of 5. Choosing after seeing it gives 10. Optimizing separately in each scenario and averaging the results solves the latter problem.

When the algorithm faces an opponent repeatedly, distinguish the following cases.

- If the opponent follows a fixed distribution, optimize the expectation under that distribution.
- If the opponent sees your strategy and then responds, compute a legal best response.
- A mixed strategy's guarantee depends on whether the opponent sees your realized random choice.
- If the opponent adapts to history, performance under a fixed sampling distribution alone cannot support a general guarantee.

## 5. Match Numeric Ranges to the Implementation

### Integers and Real Numbers

1. Bound additions, products, and cumulative sums. Elements that fit in 32 bits can still produce a sum over n elements or a comparison product that overflows.
2. In C++, cast to a wider integer type before multiplying. A cast after overflow in the narrower type cannot recover the correct value.
3. Check reachability before adding a cost to `INF`. Negative costs and `−INF` raise the same issue.
4. To compare fractions exactly, ensure the denominators are positive, then cross-multiply. Use wider integers or arbitrary precision if the products can overflow.
5. For floating-point computations, decide whether the tolerance is absolute or relative and what to compare near zero. Choose the tolerance for the problem at hand.
6. Check that probabilities are nonnegative and sum to 1. To certify a result from rounded decimals exactly, recheck it using the original fractions.

**Look for differences hidden by a large baseline.** The difference between 10³⁰ and 10³⁰+1 is 1. Converting both scores to floating point first can make them equal. Compute the exact paired differences on matching inputs before passing them to statistical or visualization tools.

### Intervals and Directions

- Write down whether intervals are `[l,r]` or `[l,r)`. Their lengths are r−l+1 and r−l, respectively.
- Check whether arrival and departure times can coincide. For nonoverlapping meetings, `end≤start` and `end<start` give different answers.
- When representing an undirected edge by two directed edges, check whether using the capacity or cost twice is legal.
- Specify the tie-breaking rule if the order of equal sort keys matters. Rely on stable sorting only when stability is part of the intended rule.

## 6. Set the Computational Budget from the Input Size

Count vertices, edges, states, and actions per state separately. Give the actual maximum n alongside an estimate such as O(n²).

| Observation | Candidates |
|---|---|
| Few elements with large numeric values | Subset search, permutations, meet-in-the-middle, branch-and-bound |
| Many elements with small capacity or small total value | Knapsack DP, bitsets |
| A small parameter such as width, treewidth, or remaining resources | DP or branching parameterized by it |
| All game states are explicit and number in the hundreds of thousands | State graphs, retrograde analysis, memoization |
| A highly branching game tree where an exact solution is unnecessary | Time-limited search, sampling, heuristics |
| Many identical queries | Preprocessing, caching, offline processing, data structures |

Actual performance depends on the language, data structure, and memory layout. Check whether array elements are Python objects or fixed-width integers. Estimate dictionary memory from the number of states. Account for recursion depth and copying.

Use the same reference solver and judge for methods with different performance profiles. If you switch at a threshold from a method suited to small inputs to one suited to large inputs, test both sides of that threshold.

## 7. Questions to Validate the Model

After writing the equations and code, apply these questions to real inputs.

1. Is the all-zero assignment feasible? Does the answer match the original statement?
2. Who wins when there are no choices or only the last action remains?
3. Should the answer stay the same after exchanging inputs or renaming them?
4. Did relaxing a constraint make a maximum smaller or a minimum larger?
5. Did a larger runtime budget cause you to lose the best feasible solution already stored?
6. Did you obtain a better score than the exact solution? Check feasibility, the sign of the score, and missing constraints first.
7. What general proof can you give after observing that the examples pass?

Keep any inputs that expose errors as regression cases. If the model changes, trace the effects of the revised conditions before reusing existing proofs and tests.
