# Design and verify dynamic programs

## Contents

1. Six questions for defining a state
2. Array, knapsack, and resource DP
3. Sequence and interval DP
4. Subset DP
5. Tree DP and rerooting
6. Narrow grids and digit DP
7. Conditions for faster transitions
8. Reconstruct both the value and the solution
9. Compare the proof and implementation on small cases

## 1. Six questions for defining a state

Dynamic programming avoids recomputing the answer to the same remaining subproblem. Start by following every choice without optimization, then find situations that leave the same choices available later.

1. **What have you processed?** Examples include the first i items, an interval [l,r], a visited set S, or the subtree of v.
2. **What information from the past do you need later?** Keep the last choice, remaining resources, connectivity, or permissions already used.
3. **What does one entry mean?** Define it in one sentence, such as “the best score using exactly w among the first i items.”
4. **What was the last choice?** Identify the smaller state that remains once you remove it.
5. **In what order can you compute the entries?** Show how i, interval length, or set size decreases along dependencies. If a dependency cycle appears, check for missing state information or consider whether you have a shortest-path or fixed-point problem.
6. **Which entry gives the answer?** Specify whether you need exactly W or the maximum over weights at most W, and whether the answer uses one root or all terminal states.

Two histories can share a state only if they have the same future legal choices and incremental scores. Otherwise, keeping only the higher current score can lose an optimum. Store the last city in a route because two histories with the same visited set may have different costs for the next move.

Distinguish the initial state from infeasible states. In a minimization DP, initialize the starting value to 0 and infeasible values to +∞. For maximization, initialize infeasible values to −∞. Use a separate marker for an unvisited state so a valid answer of 0 remains distinguishable. Skip infeasible states when adding costs.

[MIT's material on DP design](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/6022dc36557c5e5df2ad0a77e9463855_MIT6_006S20_r15.pdf) covers the state, recurrence, evaluation order, base cases, answer reconstruction, and complexity.

## 2. Array, knapsack, and resource DP

### Use each item at most once in 0–1 knapsack

For items of weight wᵢ and value vᵢ that you can each select once, with total weight at most W, let D[i,w] be the maximum value using exactly weight w from the first i items. Compare skipping item i, with value D[i−1,w], and taking it, with value D[i−1,w−wᵢ]+vᵢ.

In a one-dimensional array, update weights in descending order from W to wᵢ. This keeps the current item from reading an entry it just updated. Assume positive weights by default and check zero-weight items separately.

**Example.** Let W=4 and take one item of weight 2 and value 3. In the exact-weight DP, initialize D[0]=0 as the only feasible state. An ascending update reads D[2]=3 and sets D[4]=6, using the item twice. Descending updates give the correct answer of 3.

### Distinguish repeatability from the capacity limit

| Rule | Transition order | Pitfall to check |
|---|---|---|
| Each item at most once | Items outermost, weights descending | Read from the preceding layer. |
| Unlimited copies of each item | Items outermost, weights ascending | A zero-weight item with positive value can make the answer unbounded. |
| At most c copies per item | Enumerate counts or split into bundles | Treat each bundle of size 1,2,4,… and the remainder as a 0–1 item. |
| Multiple resources | Use a coordinate for every resource | The number of states is the product of the coordinate ranges. |
| Very large weights and a small sum of values | Minimum weight per value | Check for negative values and whether the empty selection is allowed. |
| Only feasibility matters | Bitset shifts and OR | Check how many copies of the item each bitset update permits. |

Preserve count limits when grouping items of equal weight and value. For a counting problem, a bundle decomposition can give multiple representations of the same number of chosen items.

### Define what order means when counting

When counting ways to make amount T with coins, iterating over denominations in the outer loop counts choices of how many coins to take per denomination. Iterating over amounts in the outer loop and choosing the last coin counts different orders separately. With {1,2} and T=3, the two combinations are 1+1+1 and 1+2. The ordered sequences also include 2+1, for a total of three.

An additive counting DP double-counts if two transitions generate the same solution. Use the original values for comparisons because reducing them modulo a number can change their order. Store the value used to find the maximum separately from the number of solutions attaining it.

## 3. Sequence and interval DP

### Weighted interval scheduling

Sort meetings by finish time. Use binary search to find p(i), the last meeting that finishes before meeting i starts. Let D[i] be the maximum reward from the first i meetings. Then D[i]=max(D[i−1], reward[i]+D[p(i)]). The first term skips i and the second takes it.

For [0,2), [2,4), and [0,4) with rewards 3,3,10, the answer is 10. Set the binary search boundary according to whether two meetings can share an endpoint. The running time is O(n log n).

### Problems with a final split into two intervals

Start with intervals of length 1. Let D[l,r] be the minimum cost of merging [l,r] into one block. Try every final split point k from l through r−1.

```text
D[i,i] = 0
increase len from 2 to n
    r = l + len - 1
    D[l,r] = min(D[l,k] + D[k+1,r] + merge_cost(l,r))
```

If the merge cost in this pseudocode also depends on the shapes of the two final blocks, include those shapes in the state. To merge adjacent blocks in [3,1,4] while paying the combined weight for each merge, (3+1)+4 costs 4+8=12 and 3+(1+4) costs 5+8=13.

Derive other interval transitions from the last action too. Restate the meaning of the state for each problem. Examples include dimensions for matrix-chain multiplication, the final matching pair and its interior and remainder for parentheses, and the current player's net value for games played from both ends.

### Align prefixes of two strings

For edit distance, let D[i,j] be the minimum cost of turning the first i characters of the first string into the first j characters of the second. Consider the four possible last actions of deletion, insertion, matching, or substitution. Initialize the empty-string entries with cumulative costs. Decide whether the units are characters or bytes.

Distinguish a contiguous substring from a subsequence that may skip positions. On a mismatch, the LCS recurrence skips an element from one string. For the longest common substring, the matching run length resets to 0.

## 4. Subset DP

Use a bitmask S when future choices depend on which of n elements you have used. For a route that also depends on visit order, let D[S,v] be the minimum cost of visiting S and finishing at v. For each unvisited city u, update D[S∪{u},u].

- Fix the start and initialize the state containing only the starting bit to 0. If the route must return, add the cost of v→start at the end.
- Typical complexity is O(n²2ⁿ) time and O(n2ⁿ) space. For n=25, an array of 8-byte entries uses 256 MiB even without an extra dimension.
- Splitting each set S into T and S−T typically leads to O(3ⁿ) total submask iterations. Each element can lie outside S, in T, or in S−T.
- When counting unordered partitions, avoid duplicates by fixing a convention such as placing the smallest element of S in T.

When iterating over submasks, handle T=0 separately or include it in the stopping condition. T=(T−1)&S can wrap from T=0 back to S.

**To accumulate subset sums efficiently**, consider SOS DP for Σ(T⊆S) f[T] over all S. Process one bit at a time. For a set S containing bit b, add F[S−{b}] to F[S]. State the invariant that only the bits processed so far can be removed freely. For ordinary addition, invert the transform by replacing the additions with subtractions in the same order. Check that the recurrence has the required subset-sum form before applying the transform.

## 5. Tree DP and rerooting

Root the tree and compute children before parents. Verify that the children are independent once you fix the parent state. For example, to find a maximum-weight independent set, store two values per vertex.

- take[v]=weight[v]+Σ skip[child]
- skip[v]=Σ max(take[child], skip[child])

On a path with vertex weights [4,7,5], taking only the middle vertex gives 7 and taking both endpoints gives 9, so the answer is 9. If weights can be negative and the empty set is allowed, include selecting nothing, with value 0.

If you must select exactly k vertices overall, add a count dimension to take and skip. Merge children one at a time, combining a selections on the parent side with b on the child side to make a+b. Write into a new array so a child cannot be used more than once. Limit the loops to actual subtree sizes to avoid unnecessary transitions.

### Reuse results when every root needs an answer

1. Traverse from one root and record parents and visit order.
2. Process the reverse order to compute contributions flowing from the children.
3. Process the forward order to propagate contributions flowing from the parent. To send information to a neighbor, combine contributions from every other neighbor.
4. If the combine operation has no inverse for removing a contribution, use prefix and suffix aggregates to compute all exclusions in O(degree) time.

In an unweighted tree, let S[u] be the sum of distances from u and size[v] the subtree size of its child v. Then S[v]=S[u]+n−2·size[v]. Moving to v brings you one step closer to the size[v] vertices on its side and one step farther from every other vertex. The sums on a three-vertex path are 3,2,3.

A tree of depth n can exceed the language's recursion limit. Iterative DFS followed by reverse-order processing gives the same computation.

## 6. Narrow grids and digit DP

### Store only the information on the grid frontier

For a small width w, process one row or one cell at a time and store only the frontier that still touches unprocessed cells. In domino tiling, use w bits to represent which frontier cells are already filled by an earlier tile.

1. Advance to the next cell if the current one is filled.
2. If it is empty, generate every legal placement of a horizontal or vertical tile.
3. At the end of a row, pass the mask to the next row. Reject tiles extending outside the board.
4. After processing the whole board, accept only states with an empty frontier. Account for blocked cells in the transitions.

For connectivity questions, an occupancy mask alone is insufficient. Store component labels to show which frontier cells are connected and canonicalize equivalent partitions by assigning labels in order. Determine whether a completed component is allowed to drop out of the frontier. Count the actual state space, which can exceed 2ʷ.

### Process a large integer one digit at a time

To count numbers from 0 through N satisfying a condition, store the digit position, current remainder or automaton state, whether the prefix matches N (tight), and whether a significant digit has appeared (started).

- In a tight state, the next digit is bounded by the corresponding digit of N. After a smaller digit, the remaining ones can range from 0 to 9.
- Decide whether leading zeros represent actual zero digits or an empty prefix. Handle inclusion of the number 0 at the end.
- Compute the count on [L,R] as count(R)−count(L−1). Define the count for a negative upper bound to be 0.
- For example, in 0 through 20 the digit sum is divisible by 3 for 0,3,6,9,12,15,18, giving 7 numbers. For small N, compare with direct enumeration.

## 7. Conditions for faster transitions

Keep a slow recurrence that tries every transition. Compare the chosen optimal split points as well as the values. Check the algebraic form and assumptions before choosing an optimization.

| Method | Required form | Implementation |
|---|---|---|
| Prefix sums | Range sums on a fixed array | Compute the merge cost in O(1). |
| Monotone deque | Valid ranges for candidates move in one direction and comparison values stay fixed | Remove expired candidates at the front and dominated ones at the back. |
| Divide-and-conquer DP | The optimal predecessor is monotone in transitions from the previous layer to the current layer | Use the midpoint's optimal predecessor to narrow the search ranges on its left and right. |
| Knuth optimization | Optimal split points in interval DP are monotone in both directions | Search between the optimal splits of neighboring intervals. |
| Convex hull trick | min(aⱼxᵢ+bⱼ) | Use a monotone deque or a Li Chao tree. |
| Matrix exponentiation | The state count is small and the same transition repeats | Exponentiate the transition matrix using the required composition operations. |

### Divide-and-conquer DP

For D[t,i]=minⱼ(D[t−1,j]+C(j+1,i)), prove that the optimal j is nondecreasing in i. If you need exactly t intervals, the lower bound on j is also t−1. After computing the midpoint i, restrict the left side to predecessors at most the midpoint's best j and the right side to predecessors at least that j. When the cost takes O(1) to compute, this typically costs O(n log n) per layer. Finish the previous layer before reading it.

Observed monotonicity in an experiment needs a proof. Derive a condition such as the Monge inequality from the problem's cost function or give a separate argument. Specify which j you choose when ties occur.

### Knuth optimization

For D[l,r]=C(l,r)+minₗ≤ₖ<ᵣ(D[l,k]+D[k+1,r]), check K[l,r−1] ≤ K[l,r] ≤ K[l+1,r]. Common sufficient conditions for a≤b≤c≤d are C(b,c)≤C(a,d) and C(a,c)+C(b,d)≤C(a,d)+C(b,c). Initialize D[i,i]=0 and K[i,i]=i, and choose a tie-breaking rule consistent with your proof, such as selecting the largest k among equal minima.

Under these conditions, testing k only from K[l,r−1] through min(r−1,K[l+1,r]) gives O(n²) total time. A standard example is a merging problem with nonnegative weights and interval sum as C. Check the exact recurrence and inequality directions in [Yao's original paper](https://bitsavers.trailing-edge.com/pdf/xerox/parc/techReports/CSL-80-4_Efficient_Dynamic_Programming_Using_Quadrangle_Inequalities_198003.pdf).

### Convex hull trick

Expand D[i]=minⱼ<i(D[j]+(xᵢ−xⱼ)²+c) to get xᵢ²+c+minⱼ<i(−2xⱼxᵢ+D[j]+xⱼ²). For each j, insert a line with slope −2xⱼ and intercept D[j]+xⱼ², then query the minimum at xᵢ.

Use a deque if the slopes and query coordinates are monotone in the required directions. For arbitrary order, consider a Li Chao tree on an appropriate domain. Sorting the input to make it monotone can change the original j<i constraint. Compare intersection points with exact cross products and a sufficient integer range.

Binary search on a penalty for the number of choices does not by itself recover the answer at every count. Use it only once you have established the objective's discrete convexity, the count tie-breaking rule, and how to recover the desired count.

## 8. Reconstruct both the value and the solution

- Record the predecessor state and choice on each update. Score the reported choices independently and check that the score equals the stored DP value.
- In a one-row knapsack DP, storing just a parent pointer can be unsafe because later updates change the meaning of its target. Reconstruct from per-layer decisions, immutable path nodes, or recomputation.
- If you need a lexicographically smallest optimal solution, prove that local tie-breaking matches global lexicographic order. If needed, compute suffix feasibility first and then choose the smallest feasible next option from the front.
- To count optimal solutions, replace the count when a better value arrives and add the counts on equal values. Check again whether distinct transitions can represent the same solution.

## 9. Compare the proof and implementation on small cases

Include empty inputs, single elements, equal values, negatives, a resource that cannot be filled exactly, maximum counts, ties, and missing transitions. Show that every choice in the recurrence yields a legal solution and that every legal solution appears through at least one choice. Compute the smaller states a transition references before using them.

Sum the number of transitions at each state to estimate running time. If you reduced space, check that the previous and current layers stay distinct where required. On the same small inputs, compare the values before and after state compression, before and after transition acceleration, and from independent exhaustive search. If you cannot match the proof statements to implementation variables, return to the [proof procedure](proof.md).
