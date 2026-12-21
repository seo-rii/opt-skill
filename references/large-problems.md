# Reducing Models for Large, Difficult Problems

## Contents

1. Identify what makes the problem large
2. Classify the guarantee of the changed model
3. Change the variable representation
4. Aggregate interchangeable items by count
5. Use sparsity, events, and small separators
6. Decompose by time window and level
7. Benders decomposition
8. Column generation
9. Lagrangian decomposition
10. Generate constraints as needed
11. Double oracle and game abstraction
12. Estimate resources and choose an execution order
13. Carry the proof back to the original problem

Define the objective, feasible solutions, and observations using [modeling.md](modeling.md) first. Then use this guide to change the structure of a large model while tracking the meaning of the original problem. See [modeling-recipes.md](modeling-recipes.md) for detailed mathematical examples and [solver-modeling.md](solver-modeling.md) for solver implementation.

## 1. Identify What Makes the Problem Large

Replace “the problem is hard” with one or more specific causes from the table. Even a model with few variables can be hard because of a weak relaxation, symmetry, or a large branching factor.

| Source of growth | What to count first | Structure to try first |
|---|---|---|
| Product of items, locations, and time points | Fraction of combinations that are actually allowed | Sparse variables, intervals, counts per type |
| Large numeric ranges | Time horizon H, capacity W, integer bit length | Events, ordering variables, representations independent of numeric ranges |
| Too many routes or patterns | Whether routes must be enumerated | Edge formulations, column generation, state expansion |
| A few decisions couple the whole model | Shared variables and the blocks that remain once they are fixed | Benders decomposition, boundary-state DP |
| Shared resources alone couple multiple parts | Number and type of coupling constraints | Lagrangian decomposition, coordination by resource |
| Constraints on every subset | Whether finding a violated constraint is easy | Constraint generation, separation oracle |
| Similar items or machines recur | Whether they can be exchanged without changing costs or feasibility | Count aggregation, safe symmetry breaking |
| Future possibilities and game strategies proliferate | Required memory, observations, and best-response cost | Sufficient states, rolling horizons, double oracle |

Time model generation, relaxation solving, integer search, and solution verification separately. If generation is slow, reduce the representation. If bounds are weak, strengthen the model. If search revisits equivalent decisions, check for symmetry.

## 2. Classify the Guarantee of the Changed Model

The following table assumes **minimization**. Reverse the bound directions for maximization. If you change the cost definition, set inclusion alone yields no bound on the original cost.

| Classification | What to show | What follows |
|---|---|---|
| Exact reformulation | Transform the original and new solutions in both directions while preserving cost | Transfer optimality in the new model to the original problem |
| Relaxation | Every original feasible solution is also represented in the new model | A proven minimum or lower bound in the new model lower-bounds the original problem |
| Restriction | A new feasible solution can be reconstructed as an original feasible solution | The cost of the reconstructed candidate gives an upper bound on the original problem |
| Heuristic | None of those relationships or an error bound has been established | Report the performance of candidates that pass the original checker |

Infeasibility in a restriction leaves feasibility of the original problem open. A proof of infeasibility in a relaxation establishes infeasibility of the original problem.

Classify rounding of times, distances, and probabilities separately. Approximate agreement requires a statement about error. Report the error bound if you can prove one.

For a sequence of transformations, record the direction of each. The objective value of a model obtained by first relaxing and then restricting candidates need not bound the original optimum in a predictable direction.

## 3. Change the Variable Representation

| Initial representation | Alternative | Conditions to check |
|---|---|---|
| Binary variable for job i starting at time t | Start and end times with intervals | Time domains, nonpreemption, machine nonoverlap, precedence |
| Relative order variable for every job pair | Machine sequences or successor variables | Subtour elimination, first and last jobs, setup times |
| Location choice for each item | Assignment counts per type | Whether the type captures every individual difference |
| Selection variable for every possible route | Flow on each edge | Connectivity, cycles, resource and visit constraints |
| A variable for every edge–customer pair | Selection of feasible routes or assignment patterns | Whether the subproblem that generates needed patterns can be solved |

### Case 1. Scheduling over a Long Time Horizon

- **Source of size.** With 2,000 jobs and 10⁶ candidate start times, using all pairs gives up to two billion binary variables.
- **Change.** Define start and end times and an interval for each job. Express machine nonoverlap and precedence directly.
- **Remaining decisions.** You still have to assign jobs to machines and order them. Introducing an ordering variable for every job pair gives up to 1,999,000 pairs.
- **Guarantee.** This is exact when it preserves the original integer times, processing lengths, and whether preemption is allowed. Discretizing continuous times on an arbitrary integer grid creates a restriction.

The [official OR-Tools job shop example](https://developers.google.com/optimization/scheduling/job_shop) uses intervals, machine-specific NoOverlap constraints, and job precedence. Add the corresponding constraints if setup time depends on the order or jobs share multiple resources.

A smaller model can still be slower. The time-indexed model may have a stronger relaxation, so compare bounds and runtimes for both formulations on small instances.

In an edge formulation, enforcing only equal indegree and outdegree can admit cycles disconnected from the destination. Determine whether a simple path is required or flow can split among multiple routes.

## 4. Aggregate Interchangeable Items by Count

### Case 2. Aggregating Many Items into a Few Types

- **Source of size.** Assigning a million items to five warehouses gives five million item-level binary variables.
- **Aggregation.** If the items fall into 20 types with identical costs, weights, shipping conditions, and allowed warehouses within each type, use 100 integer counts indexed by `type × warehouse`.
- **Remaining decisions.** Enforce conservation of each type, warehouse capacities, and integrality. Reconstruct assignments of item IDs using the counts.
- **Guarantee.** The reformulation is exact if exchanging items of a type leaves all constraints and costs unchanged and any feasible counts can be reconstructed.

Check a small case by hand. There are three A items with weight 2 and warehouse unit costs `(1,3)`, and two B items with weight 1 and unit costs `(2,1)`. Both warehouses have capacity 4.

Send `(2,1)` A items and `(0,2)` B items to the two warehouses. This uses capacity `(4,4)` and costs `2×1+1×3+2×1=7`. The minimum cost of individual assignments is also 7.

Only group equal-weight items with the same deadlines and permitted warehouses. Account for forbidden item combinations, individual tracking, and fixed costs when defining types.

Aggregation that preserves an optimal value may change the number of solutions. If solutions with different item IDs count separately, reconstruct the combinatorial counts.

If you want to eliminate symmetry among machine names, prove that at least one representative of each equivalence class survives. Imposing an arbitrary order on machines with different costs can exclude an optimal solution.

## 5. Use Sparsity, Events, and Small Separators

1. Remove impossible item–location combinations before generating variables. Justify the removal using input conditions or a proven preprocessing rule.
2. Store only existing edges and nonzero coefficients. Generate sparse structures directly.
3. Store time points where values change and retain the original time differences. Use those differences for travel times and costs.
4. Before splitting a graph into connected components, check for hidden coupling constraints such as an overall budget, the total number of choices, or shared resources.
5. Check whether fixing a small boundary set makes the parts independent. If so, enumerate every boundary state and combine the optimal values of the parts.

**Counterexample to event compression.** Two jobs of length 3 must start at or after time 0 and finish by time 10 on the same machine. Scheduling them in `[0,3)` and `[3,6)` is feasible. If starts are restricted to the input times `{0,10}`, the instance becomes infeasible.

Prove that a fixed event list suffices or define a procedure that generates new completion times. A coarser grouping of time intervals alone does not establish exactness.

If a shared budget B couples connected components, compute each component's `optimal value for each budget` and combine the tables as in knapsack. The DP itself can be large when B is large.

A tree decomposition splits a problem into parts with small overlaps. If each variable has domain size q and a bag has size w+1, the value assignments alone can number up to `q^(w+1)`.

Check every constraint in an appropriate bag. The bags containing any one variable must form a connected subtree. Tracking connectivity or resource amounts can increase the number of states. Derive the state count from the parameters you actually track, beyond the width alone.

For concrete combinations, see the tree and profile DP sections in [dynamic-programming.md](dynamic-programming.md). For routes and connectivity, see [graphs.md](graphs.md).

## 6. Decompose by Time Window and Level

Consider splitting a long plan from months to weeks to days, or repeatedly solving the near term with a rolling horizon. First list the state that must pass from one window to the next.

| Often omitted at the boundary | Consequence of omitting it |
|---|---|
| Inventory, remaining orders, and backlog | The next window assumes goods it needs appear on their own |
| Jobs in progress and remaining processing times | The same machine can be scheduled in both windows at once |
| Previous job type and machine state | Setup times and switching costs are omitted |
| Cumulative budget, use counts, and fatigue | The same allowance resets in every window |
| Revealed and unobserved information | Decisions use advance knowledge of the future |

1. Decide capacities and totals at the larger time scale, then solve for concrete sequences and placements at the smaller scale.
2. If a smaller window is infeasible, revise the larger-scale decision. Add a cut for certification only if you can derive a valid exclusion.
3. With a rolling window, commit the first portion and solve the remainder again in the next window. Carry executed decisions into the new plan.
4. If the boundary state is sufficient and you include the exact optimal future cost at the end, DP can combine windows exactly. An estimated future cost or a fixed higher-level plan requires a separate guarantee.

For a counterexample, suppose demand is 0 today and 1 tomorrow. Unit production costs are 1 today and 10 tomorrow, and holding cost is 0. A one-day view can produce zero units today, leading to total cost 10. Producing one unit today and carrying it forward costs 1.

A high-level plan can meet all totals while admitting no feasible detailed schedule. Measure how cost, infeasibility rate, and inventory at the boundary change as the window grows. Always keep a full plan that passes the original constraints.

## 7. Use Benders Decomposition When Fixing Shared Decisions Simplifies the Problem

### Case 3. Facility Opening under Several Demand Scenarios

- **Source of size.** Multiplying 100 facilities, 1,000 customers, and 100 scenarios gives ten million transportation variables.
- **Decomposition.** Put the facility-opening decisions x in a shared master problem. For fixed x, solve each scenario's transportation LP separately.
- **Remaining decisions.** The master includes the opening costs, a lower bound θ for each scenario's cost, and valid inequalities returned by the transportation subproblems.
- **Guarantee.** Valid cuts derived from dual solutions and infeasibility certificates of continuous LP subproblems yield an exact answer when the global gap closes.

The master is the smaller problem that chooses the shared decisions. A cut is an inequality derived from a subproblem and added to the master. Use the following sequence.

```text
Give each θ an initial lower bound valid for the corresponding subproblem cost at every feasible x
Solve the master to obtain shared decisions x and a certified master lower bound LB
Solve all subproblems with x fixed
Combine feasible subproblem solutions into an original feasible solution and an upper-bound candidate UB
For any underestimated cost, use a dual solution to add an optimality cut
For an infeasible subproblem, use its infeasibility certificate to add a feasibility cut
Repeat until the gap between the best LB and UB is small enough
```

Use a certified bound for the master as a global lower bound. The objective of a **master incumbent before optimization is complete** does not justify that claim. Once you have a complete solution feasible for the original problem, its actual cost is an upper bound.

For expected cost, use scenario probabilities p_s and minimize `opening cost + Σp_sθ_s`. For worst-case cost, aggregate the costs with an appropriate maximum.

If all demand must be met, `Σfacility_capacity_i×x_i≥total_demand` is a simple necessary condition. Adding valid conditions like this at the start can eliminate infeasible opening decisions.

Customers who share capacity yield coupled subproblems if you split by customer. Even when splitting by scenario, opening decisions x must be shared. Enforce nonanticipativity for decisions made before observations.

For an integer subproblem, LP dual cuts alone may leave integer optimality unresolved. Use an applicable method with a proven guarantee, such as integer Benders or logic-based Benders. See the [official SCIP guide](https://www.scipopt.org/doc/html/BENDDECF.php) for the conditions on continuous subproblems and extensions.

## 8. Use Column Generation When You Cannot Enumerate All Routes or Patterns

### Case 4. Cutting Stock with Many Patterns

- **Source of size.** Creating a variable for every combination of pieces that fits in one stock piece produces a large number of patterns.
- **Representation.** Use one column per pattern. The restricted master LP chooses usage counts for the patterns available so far.
- **Remaining decisions.** The master meets demand. A separate pricing problem uses the dual prices to search for useful new patterns.
- **Guarantee.** Showing that every omitted column has nonnegative reduced cost proves optimality of the full pattern LP. Integer optimality requires a separate check.

Consider stock of width 10, piece lengths `(6,4,3)`, and demands `(2,2,2)`. With only the patterns `6`, `4+4`, and `3+3+3`, the restricted LP value is `2+1+2/3=11/3`.

Two copies of `6+4` and one of `3+3` give a feasible integer solution using 3 stock pieces. The pieces have total length 26, so at least 3 stock pieces are necessary and the solution is optimal. Thus the initial restricted LP value of 11/3 exceeds the integer optimum and cannot be a lower bound for the original integer problem.

The full LP value in this example is 8/3. Using `6+4` twice and `3+3+3` 2/3 times achieves the same value as the dual prices `(2/3,1/3,1/3)`, which are valid for all patterns.

```text
Prepare initial patterns that can satisfy the original demand and optimize the restricted master LP
Obtain the dual price y_i for demand i
Minimize reduced_cost = stock cost − Σ y_i a_i over feasible patterns a
If you find a pattern with negative reduced cost, add it and solve the master LP again
If the proven minimum or a valid lower bound from pricing is at least 0, certify LP optimality
Construct an integer candidate and validate it against the original constraints
```

The initial dual prices are `(1,1/2,1/3)`, so `6+4` has reduced cost `1−1−1/2=−1/2`. Even a high dual price cannot make an overlong pattern feasible.

Pricing for a cutting pattern can be a knapsack problem. Route pricing can be a shortest-path problem or a resource-constrained routing problem. Estimate the state count and runtime budget for pricing itself.

Failure to find a pattern by heuristic pricing leaves the stopping condition unresolved. An objective that stays constant over several iterations may still require a different optimal dual solution or additional columns. If the initial restricted LP is infeasible, check the initial columns, artificial variables, or Farkas pricing. Accept only candidates without artificial variables as feasible for the original problem.

Solving an integer problem over the final columns generates a candidate. For example, consider width 10, lengths `(5,4)`, and demands `(1,1)`. If the current columns are `(2,0)` and `(0,2)`, the restricted and full LPs both have value 1. The restricted integer problem needs 2 stock pieces, while the missing column `(1,1)` uses only one. That column has reduced cost 0 at dual prices `(1/2,1/2)`. Columns necessary for the integer optimum can be absent even after LP optimality has been proved.

To prove full integer optimality, match the candidate to an integer lower bound, use branch-and-price with branching constraints reflected in pricing, or prove a separate theorem. See the [SCIP pricer documentation](https://www.scipopt.org/doc/html/PRICER.php) and the [cutting stock explanation](https://scipbook.readthedocs.io/en/latest/bpp.html).

## 9. Use Lagrangian Decomposition to Price Shared Constraints

For minimization, write a coupling constraint as `g(x)≤0` and form `L(x,λ)=f(x)+λg(x)` for `λ≥0`. Keep the other feasibility conditions in the domain.

For any original feasible solution, `L(x,λ)≤f(x)`. Therefore **the infimum of L over all x satisfying the remaining conditions** gives a lower bound on the original optimal cost. If separate parts can be minimized independently, this splits a large computation into smaller ones.

1. Decide which inequality or equality will encode shared capacity or balance between supply and demand. The multiplier of an equality has no sign restriction.
2. Fix λ and solve each part. To claim a lower bound, sum the certified minima or valid lower bounds of the parts.
3. Adjust λ to raise the lower bound. The best bound may remain below the original optimum for a discrete or integer problem.
4. Reconcile conflicting partial solutions to construct an original feasible solution, and save its cost as an upper bound.

Check an example by hand. With `x,y∈{0,1}` and `x+y≥1`, the minimum of `x+y` is 1. For λ=1/2, the minimum of `L=1/2+(x+y)/2` is 1/2, giving a lower bound.

At the same λ, the arbitrary candidate `x=y=1` gives L=3/2, which exceeds the original optimum of 1. This illustrates the error of reporting a **subproblem candidate value** as a lower bound on the original minimization problem.

For separable structure, see [Boyd et al. on dual decomposition, §2.2](https://web.stanford.edu/~boyd/papers/pdf/admm_distr_stats.pdf). When applying ADMM or nonconvex alternating optimization, verify the convergence assumptions and any guarantee for the original integer problem separately.

## 10. Generate Constraints as Needed

If connectivity or robustness creates too many constraints, start with a subset. A **separation oracle** finds an original constraint violated by the current candidate.

```text
Build a relaxation with a subset of the original constraints
Solve the current model to obtain a candidate and a certified lower bound
Look for an original constraint that the candidate violates
If found, add it and solve again
If you prove there is no violation, check the candidate with the original verifier
If the candidate cost equals the valid lower bound, certify global optimality
```

An integral tour solution that satisfies only degree constraints may split into several cycles. Find the connected components and add constraints to eliminate disconnected cycles. Fractional LP solutions require a separate separation algorithm.

Sampling can fail to find a violation even when one exists. For a robust model, solve for the worst violation over all allowed uncertainty.

Each added cut must preserve every original feasible solution. If using a callback, consult the official API documentation for when to check mandatory constraints and the conditions under which the solver guarantees callback execution.

## 11. Use Best Responses and Abstractions for Large Games

### Case 5. A Game Whose Payoff Table Cannot Fit All Strategies

- **Source of size.** Enumerating full policies as pure strategies gives a payoff table with one entry for every pair of player strategies.
- **Reduction.** For a finite two-player zero-sum game, solve a restricted game with a few strategies and add each side's best response in the full game to the resulting mixture.
- **Remaining decisions.** Solve for equilibrium in the restricted game, compute full best responses, and evaluate payoffs between new and existing strategies.
- **Guarantee.** Closing the gap with exact full best responses yields an equilibrium of the original game. Double oracle terminates with a finite set of strategies and exact computations.

Let the row player maximize, the column player minimize, and U be the payoff. For the current mixed strategies p,q, compute `L=min_τ U(p,τ)` and `H=max_σ U(σ,q)` over the **full strategy sets**. This gives `L≤game value≤H`.

The gap `H−L` is the sum of both players' possible unilateral gains. In rock–paper–scissors, when both players always play rock, the restricted game has value 0. The full best responses give `L=−1`, `H=1`, and a gap of 2. With both players mixing uniformly, the gap is 0.

An approximate response supplies an upper bound on the minimum or a lower bound on the maximum. The resulting gap can underestimate the true gap. Use certified oracle errors or solver bounds to obtain an outer interval.

Restricting both players' strategies need not yield either an upper or a lower bound on the original game value. See the [original double-oracle paper, §4.2](https://cdn.aaai.org/ICML/2003/ICML03-071.pdf) and [games.md](games.md).

For abstractions that group states, cards, or actions, check whether they preserve legal actions, rewards, observations, transition distributions, and the memory needed. Without an exact correspondence or an error theorem, qualify the result as applying to the abstract game.

Evaluate the recovered strategy in the original game and test it again against full best responses. During reconstruction, ensure the strategy uses only information available to the original player.

## 12. Estimate Resources and Compare Small Models First

1. Count variables, constraints, nonzero coefficients, search states, and reconstruction data. An array of two billion 8-byte entries alone takes 16 GB, before adding solver objects and indices.
2. Solve the original and new models on small inputs. Compare values, feasibility, and reconstruction. If possible, enumerate every small solution to check correspondence.
3. Increase the scale in two or three stages and record generation time, peak memory, time to the first feasible solution, and the bound gap. Treat sample trends as empirical measurements, with worst-case guarantees requiring a proof.
4. Compare the models on the same data and budget. Check whether a smaller variable count comes with harder pricing or subproblems.
5. If computation stops early, retain the best candidate that passes the original checker, the certified bound, and a record of unfinished oracle calls. Report the certified results independently of elapsed runtime.

## 13. Carry the Proof Back to the Original Problem

In the final record, write `original model → transformed model → computation result → recovered answer`. For each arrow, state the proposition that must hold. See [proof.md](proof.md) and [lean.md](lean.md) for the formal proof outline.

| Claim | Key proof obligation |
|---|---|
| Exact reformulation | Represent every original solution, recover a feasible original solution from every new one, and preserve the objective |
| Lower bound from decomposition | Each cut, dual solution, and subproblem bound is valid for every original feasible solution |
| Upper bound from a candidate | The candidate satisfies every original constraint and the cost is recomputed in the original units |
| ε guarantee for a game | The strategy is executable with the original observations and the gain of a full best response is at most ε |
| Global optimality | The original candidate cost c equals a valid lower bound b, so `c=b≤f(x)` for every feasible x |

Agreement within a floating-point tolerance establishes approximate equality. For a mathematical equality, state the actual evidence, such as an exact rational certificate, a rigorous interval, or the spacing of admissible integer objective values.
