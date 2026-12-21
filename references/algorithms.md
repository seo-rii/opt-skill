# Choose an exact algorithm from the input structure

## Contents

1. Read the input and estimate complexity
2. Exhaustive search and branch and bound
3. Meet in the middle and state dominance
4. Prove a greedy algorithm
5. A* and iterative deepening
6. Sorting and binary search on the answer
7. Accelerate transitions with data structures
8. Look for small parameters and special structure
9. Connect the problem to mathematical models and other techniques
10. Verify the final choice

## 1. Read the input and estimate complexity

State in one sentence what you choose, which constraints apply, and what you minimize. Distinguish the input length n from the numerical magnitude W. For n=100 and W=10⁹, even O(nW) is impractical. For maximization, use the same procedure with the comparisons reversed.

| Structure in the problem statement | First candidate | What to check first |
|---|---|---|
| The number of choices is small | Exhaustive search, backtracking | Does the algorithm generate every choice? |
| n is moderate and the results from two halves can be combined | Meet in the middle (MITM) | Can you check constraints that span the halves when combining them? |
| Multiple histories lead to the same future | [Dynamic programming](dynamic-programming.md) | Do future choices and rewards stay the same when you discard the history? |
| Replacing one choice with another incurs no loss | Greedy algorithm | Can you prove an exchange that preserves feasibility and the optimal value? |
| The problem moves from state to state | [Shortest paths](graphs.md) | What signs can the costs have, and are repeated visits allowed? |
| Pairing, capacities, or multiple paths | [Matching and flow](graphs.md) | Are there two groups, do quantities have to be integral, and are there costs? |
| Fixing a threshold makes the decision problem easy | Binary search on the answer | Is the decision procedure exact and monotone? |
| Repeated queries for range sums, minima, or maxima | Prefix sums, deque, tree | What types of updates occur, and how do you combine results? |
| Constraints couple several variables | CP-SAT, integer programming | Do the meanings, domains, and constraints agree with the problem statement? |
| Only the score within the time limit matters | [Heuristic search](search.md) | Have you built a feasible solution and an independent evaluator? |

Estimate running time by summing the number of choices tested at each state. Include hidden costs such as average O(1) hash map operations, O(log n) heap operations, and O(n) vector copies. Account for recursion depth and the memory used by Python objects.

- One 8-byte integer per state for 2²⁵ states uses 256 MiB for that array alone. Parent pointers and visited flags add to the total.
- If n² looks feasible and there are multiple test cases, compute the sum of n² over all cases. Use the worst-case limits in place of the average input size.
- Compare candidate algorithms on the same maximum-size input with the actual compiler settings. Label a timing estimate as a prediction if you have yet to run the code.

## 2. Exhaustive search and branch and bound

### Build a reference solution that enumerates every choice

1. Count 2ⁿ choices for inclusion or exclusion, n! for permutations, and qⁿ for q possible values per position.
2. Check every complete assignment against the original constraints and recompute its score from scratch.
3. Record both the best value and a choice that attains it. Include any requirements to count tied solutions or pick the lexicographically first answer.
4. Keep the reference solution independent of the candidate's symmetries, formulas, and pruning. A comparison can pass when both implementations share a bug.

### Justify every branch you prune

For minimization, let B be the cost of the best feasible solution found so far. Compute a lower bound L on the cost of completing a branch. If L ≥ B, pruning the branch preserves the best value. For maximization, test whether the branch's upper bound satisfies U ≤ B. Keep branches that could tie when you need every optimal solution.

```text
search(state)
    return if feasibility is impossible to restore
    return if the rigorous lower bound for minimization is at least the best cost so far
    for a complete solution, check the original constraints and update the best record
    otherwise, try every possible next decision
    restore all state changes after exploring each child
```

Fill in the choices, constraints, and lower bound for the actual problem before running this pseudocode.

- **Feasibility pruning** applies when the constraints can no longer be satisfied. If negative elements remain, a partial sum above the target can still decrease.
- **Relax the problem** to compute a bound. Allowing fractions of items in 0–1 knapsack gives an upper bound on maximum profit. Any feasible 0–1 solution gives a lower bound.
- **Find a good initial solution** to tighten B and prune more branches. You can use a heuristic to order the search while keeping the rigorous bound as the criterion for pruning.
- If you stop at the time limit, report the remaining gap from a feasible solution and the bounds of the unexplored branches. Report only the best value found if you did not retain those bounds.

## 3. Meet in the middle and state dominance

### Apply meet in the middle

To maximize a subset sum subject to a limit T, split the elements into two groups. Generate all subset sums in each group and sort the right-hand list. For each left-hand sum x, binary search for the largest right-hand sum at most T−x. The combination works with negative elements as well.

For example, with [3,5], [4,8], and T=10, the left-hand sums are 0,3,5,8 and the right-hand sums are 0,4,8,12. The best feasible result is 5+4=9. Consider discarding a sum larger than T only if the opposite half has no negative elements.

- Typical complexity including sorting is O(n·2^⌈n/2⌉) time and O(2^⌈n/2⌉) space. Copying each subset adds overhead.
- If you must select exactly k elements, group the sums by cardinality and enforce the cardinality constraint when combining them.
- If you count solutions, retain the multiplicity of each sum. Deduplication is suitable for finding only the optimal value.
- To reconstruct a selection, store the original subset's bitmask alongside its sum.

### Drop dominated states when their futures agree

In a knapsack maximization problem with capacity at most W, suppose states A and B have the same remaining items. If A is lighter and has higher value than B, drop B. Any bundle that fits after B also fits after A, with an objective value at least as good.

- If the weight must equal W **exactly**, a lighter state alone does not establish dominance. The remaining items may be unable to fill the difference.
- With multiple resources, compare all resource use and all objectives together. Keep states that trade one advantage for another.
- The Pareto frontier can be large in the worst case. A large reduction in an experiment does not establish polynomial running time.

## 4. Prove a greedy algorithm

1. State the rule in one line using an exact comparison such as earliest finish time or smallest cost.
2. Take an arbitrary optimal solution and identify its first choice that differs from the rule.
3. Exchange that choice and show that all constraints remain satisfied and the objective does not worsen.
4. The remaining problem must have the same structure for the exchange to apply repeatedly. Try another rule or dynamic programming if the exchange fails.

In the **meeting example** with [0,2), [2,4), and [0,4), the maximum number of meetings is 2. The earliest-finishing meeting can replace the first meeting in any optimal schedule and still leave room for the next one. With rewards 3,3,10, the same selection earns 6 points and the single long meeting earns 10. See [dynamic programming](dynamic-programming.md) for the weighted recurrence.

- In the minimum coin problem with denominations {1,3,4} and amount 6, choosing the largest coin first gives 4+1+1, while 3+3 uses fewer coins.
- Check whether every subset of a feasible set is feasible. Check the **exchange property** too. Given feasible sets of different sizes, there must be an element of the larger set that you can add to the smaller one. Once you have established that the sets form a matroid, use the corresponding theorem to justify selection in weight order.
- When ordering jobs, compute the change in cost from swapping adjacent jobs A,B. Verify that this comparison induces a consistent ordering across all pairs and check whether ties affect the answer.

## 5. A* and iterative deepening

For minimum-cost state search, let g(s) be the cost paid so far and h(s) a lower bound on the remaining cost. A* pops candidates in increasing order of g+h. With finitely many states, nonnegative edges, and h=0 at the goal, check the following conditions.

- Prove **admissibility** by showing that h never exceeds the actual minimum remaining cost. One way to construct h is to relax some rules and solve the resulting easier problem.
- Process a state again if you reach it with a lower g. If h satisfies **consistency**, meaning h(s) ≤ cost(s,t)+h(t), settled states need no reopening.
- Stop when the goal is popped as the minimum from a correctly managed priority queue. Discovering the goal does not suffice.
- The maximum of several lower bounds is itself a lower bound. To add the bounds, justify that you never count the same cost twice.

Check the **reopening example**. The edges are s→a=3, s→b=1, b→a=1, a→t=2, and b→t=100, with h(b)=3 and all other heuristic values zero. The heuristic is admissible, but consistency fails on b→a. Permanently marking a visited after processing it at cost 3 can yield length 5. Reopening a via b at cost 2 yields the optimal length 4.

When memory is limited, consider IDA*. Perform depth-first search with a cutoff on g+h. Raise the cutoff to the smallest value that exceeded it. Prevent cycles within the current path and handle zero-cost cycles and termination. Compare with A* on the same inputs because repeated computation can be substantial. See [the authors' open textbook on A* and pruning multiple paths](https://artint.info/3e/html/ArtInt3e.Ch3.S7.html).

## 6. Sorting and binary search on the answer

- Specify the order of events at the same coordinate when processing sorted input. A positive-length interval [l,r) ends at r, so another interval can start there. Check zero-length intervals separately.
- For two pointers, prove that advancing the right pointer never makes a discarded left endpoint useful again. With [5,−4] and a sum limit of 2, dropping the leading 5 loses the length-2 answer.
- Let P(x) mean that a feasible solution of score at least x exists. Prove that the true values precede the false values. A search timeout cannot serve as a false result for the predicate.
- For an integer maximum, maintain P(lo)=true and P(hi)=false. Return lo once hi−lo=1. If bounds are unavailable, expand the search to find them, handling infeasibility and unbounded values first.
- For continuous values, relate the requested tolerance, search interval, and number of iterations. Floating-point errors in the decision procedure can break monotonicity.

As a **hand calculation**, split [4,3,5] into at most two contiguous segments in the given order and minimize the largest segment sum. A limit of 6 needs [4],[3],[5]. A limit of 7 allows [4,3],[5], so the answer is 7. The greedy decision procedure of packing each segment to capacity works because the elements are nonnegative.

## 7. Accelerate transitions with data structures

| Repeated operation | Candidate | Condition to check |
|---|---|---|
| Static range sums | Prefix sums | Use subtraction, the inverse of addition. Minimum has no such inverse. |
| Range minima with endpoints moving forward | Monotone deque | Define how entries expire and which ones survive ties. |
| Point addition and range sum | Fenwick tree | For assignment, add the difference from the current value. |
| Range summaries that combine | Segment tree | The operation must be associative and have an identity for empty ranges. |
| Range updates and range queries | Lazy propagation | Track the order of update composition and the interval lengths. |
| Queries on prior versions of data | Persistent data structure | Copy only the modified path and count the total nodes. |
| Queries can be reordered and elements are easy to add and remove | Offline sorting, Mo's algorithm | The problem must allow reordering. Interactive queries may require the original order. |
| Connected components merge | Disjoint-set union (DSU) | For edge deletions, consider reverse processing or rollback. |

With lazy propagation, adding 2 to x and then multiplying by 3 gives 3x+6. Reversing the operations gives 3x+2. Use this example to test the argument order of the composition function. If an update adds a to each element, it increases the sum of a segment of length ℓ by aℓ. Check the algebraic requirements in the [official AtCoder lazy segment tree documentation](https://atcoder.github.io/ac-library/production/document_en/lazysegtree.html).

## 8. Look for small parameters and special structure

- A large instance may still have a small number k of choices, small treewidth, few resources, or few distinct values. Consider an algorithm whose exponential part depends only on that parameter.
- For vertex cover of size at most k, pick an uncovered edge (u,v) and branch on including u or including v. Decreasing k by 1 in each branch gives an O(2ᵏ·poly(n)) search. A branch fails when k<0.
- In the same problem, omitting a vertex v of degree greater than k requires selecting more than k neighbors. Include v in every feasible solution. Preprocessing of this kind must preserve feasibility and keep enough information to reconstruct a solution.
- Compress repeated items of the same type and propagate decisions you have already made. Keep enough information to restore removed items in the final answer.
- Check for special structure such as trees, bipartite graphs, intervals, or a grid of bounded width. Special cases can admit efficient algorithms even when the general problem is hard.

## 9. Connect the problem to mathematical models and other techniques

Use 0–1 variables for yes-or-no choices, integer variables for counts, and continuous variables for divisible quantities. Consider LP or integer programming for linear expressions, and CP-SAT for problems with many ordering, logical, or resource-conflict constraints. Clear denominators exactly and check coefficient ranges. If you use a big-M constant, derive a value from the variable domains that is large enough and as tight as possible. See the [official CP-SAT documentation](https://developers.google.com/optimization/cp/cp_solver).

- Rounding a fractional solution can violate constraints. Check the candidate against the original problem and use the relaxed problem's objective bound as described in [optimality proofs](proof.md).
- For string constraints involving repetitions or patterns, augment the DP state with a KMP or automaton state. Verify that suffixes you group together have the same future match outcomes.
- Keep order and length separate. Coordinate compression preserves order. Compute actual lengths by subtracting the original coordinates. In geometric comparisons, check the range of cross products and handle collinear or repeated points.
- If you repeat a composable transition many times, consider matrix exponentiation. Choose operations suited to the objective, such as addition and minimum for shortest paths, or multiplication and addition for counting.

## 10. Verify the final choice

Describe the applicable assumptions, the state and transitions, how to reconstruct the answer, why any omitted cases can be skipped, and the complexity, in that order. If a step is missing, work it out on a smaller example. Compare the original implementation, an independent reference, and the new implementation on identical inputs. Check constant or coefficient overflow, out-of-bounds access, deep recursion, and slow I/O after choosing the algorithm.
