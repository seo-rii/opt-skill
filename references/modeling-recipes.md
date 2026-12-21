# Modeling Recipes for Large Problems

## Contents

1. Schedule jobs with a smaller time grid
2. Group a million identical items by type
3. Expand a route state, then reduce it safely
4. Add connectivity constraints as needed
5. Generate cutting patterns as needed
6. Separate facility selection from customer assignment
7. Reduce a large game to a smaller game

If the problem is too large, write down two or three possible representations in the order outlined in [Modeling Large Problems](large-problems.md). In these examples, look for both the reason the variable count falls and the conditions under which the proof still holds. You can recompute the small examples from the equations below. Check the assumptions again before applying the same approach to a new problem.

## 1. Schedule Jobs with a Smaller Time Grid

### Why the Initial Model Grows

Let xⱼₜ=1 when job j starts at integer time t. With n jobs and a time horizon T, this can create nT variables. Scheduling 1,000 jobs over a day at millisecond resolution yields 86,400,000,000 candidate slots alone. Far fewer time points mark an actual start or finish.

### Choose a Different Representation

| Representation | Main variables | When it fits |
|---|---|---|
| Start indicator for each time point | xⱼₜ | The horizon is short, and time-dependent costs or resource constraints matter |
| Start and end intervals | sⱼ, eⱼ=sⱼ+pⱼ | Avoiding overlap is the main issue on a long timeline |
| Relative job order | zᵢⱼ=1 if i precedes j | Sequence-dependent setup costs or precedence constraints matter |
| Job permutation on each machine | The next job on each machine | You improve the objective by modifying a complete sequence |

1. Define the processing time pⱼ, release time rⱼ, and deadline dⱼ.
2. For an interval model, add sⱼ≥rⱼ, eⱼ=sⱼ+pⱼ, and eⱼ≤dⱼ.
3. Prevent overlap between intervals assigned to the same machine. Consider a global constraint such as CP-SAT's NoOverlap.
4. If a job can run on one of several machines, create an optional interval per machine and require exactly one to be present.
5. For a capacity resource that several jobs can use simultaneously, consider a constraint such as Cumulative.
6. If setup, cleaning, or travel time depends on the preceding job, model the order and setup time explicitly. NoOverlap alone handles overlap.

With 2,000 jobs, there are already roughly two million pairs whose order you could model. First exclude pairs that cannot share a machine and pairs whose order is fixed. If start and end times are flexible, compressing coordinates using only event times given in the input can discard legal start times between those events.

**A small check.** Run two jobs of lengths 3 and 2 on one machine from time 0 onward. Their total length gives a lower bound of 5 on the completion time. Schedule the jobs in [0,3) and [3,5) to attain that bound. If release times or setup times are present, recheck the feasibility of this schedule.

See the official model in the [OR-Tools job shop scheduling example](https://developers.google.com/optimization/scheduling/job_shop).

## 2. Group a Million Identical Items by Type

### Ask Whether Item Labels Affect the Answer

If all items of type t share the same cost, resource usage, allowed destinations, and deadline conditions, drop the individual IDs and count the items. With k types and m destinations, this reduces the model to km integer variables xₜₘ.

Count the assignments per type and destination to obtain x from an original solution. Given integral x, assign individual items of each type to the destinations in those counts to reconstruct a concrete assignment. To establish the correspondence in both directions, verify that costs and all constraints depend only on the counts.

### Solve a Small Example

There are three items of type A and two of type B. Factory 0 can handle two items and factory 1 can handle three. Use these unit costs.

| Type | Factory 0 | Factory 1 |
|---|---:|---:|
| A | 1 | 4 |
| B | 3 | 1 |

The constraints are xₐ₀+xₐ₁=3, xᵦ₀+xᵦ₁=2, xₐ₀+xᵦ₀≤2, and xₐ₁+xᵦ₁≤3. All variables are nonnegative integers.

- Assign two A items to factory 0, and one A item and two B items to factory 1. The cost is 2+4+2=8.
- Adding each type's cheapest unit costs over all items gives a lower bound of 5. At least one of the three A items must go to factory 1, which adds at least 3. This raises the lower bound to 8.
- The two values agree, so the assignment is optimal. You can also model this as a minimum-cost flow from demand nodes to factories.

**Look for reasons to keep items separate.** If A items have different deadlines, particular customer–factory pairs have different compatibility, or individual IDs carry a nonreusable entitlement, split the items into additional types or retain individual variables. Grouping by average cost can change the original problem.

## 3. Expand a Route State, Then Reduce It Safely

In a shortest-path problem with a discount coupon, battery, or visit limit, location alone is insufficient to determine the future. First include all necessary information in the state, then discard dominated states.

### Is a Cheaper Arrival Always Better?

The tolls on s→v and v→t are 2 and 100, respectively. A single coupon can waive either toll.

| State upon arrival at v | Cost so far | Coupon | Lowest total cost to finish |
|---|---:|---|---:|
| Waive the toll on the first edge | 0 | Spent | 100 |
| Pay the first toll | 2 | Available | 2 |

Keeping only the cheapest arrival at each vertex discards the solution with cost 2. Use `(location, coupon remaining)` as the state to preserve both arrivals. Apply a nonnegative-weight shortest-path algorithm to the expanded graph.

For a resource with a large range, such as battery charge, keep several `(cost so far, remaining resources)` labels at each vertex. Discard a label if a label at the same vertex has no greater cost, at least as much of every resource, and the same rules for future choices. This argument fails if having more resources incurs extra penalties or changes the future rules.

In the worst case, many labels can survive. Rounding resource values into buckets or limiting the number of labels gives an approximation or a heuristic. If you round in a safe direction, state whether the model yields an upper or lower bound and recheck the candidate against the actual resource values.

## 4. Add Connectivity Constraints as Needed

A routing model can grow too large if you include constraints for all subsets up front. Start with a few simple constraints and add missing conditions that the returned solution violates.

### Check Whether the Selected Edges Form a Single Tour

Split six cities into {0,1,2} and {3,4,5}. Travel within a group costs 1, and travel between groups costs 5. Choosing undirected edges under a degree-two constraint at every city admits these two solutions.

- Two triangles, one per group, use six edges for a cost of 6. The resulting graph contains two disconnected tours.
- The tour 0→1→2→3→4→5→0 is feasible and costs 14.

1. Solve for an integral solution in which every city has degree two.
2. Find the connected components S in the selected edges. If a component is a proper subset of the cities, add a constraint requiring at least two selected edges to leave it.
3. Solve again and check the components. Keep every constraint valid for the original optimum.
4. If a solution meets all original conditions and attains the current relaxation's optimal value, it is also optimal for the original problem.

Every tour in this example crosses between the groups at least twice. Two of its six edges cost at least 5 and the rest cost at least 1, so 14 is a lower bound. The feasible tour achieves it.

For a fractional solution, connected components of the positive-edge support can miss violations. Consider a separation procedure that checks the cut with a minimum-cut computation. Adding constraints as integer candidates require them and strengthening the LP relaxation are distinct operations.

## 5. Generate Cutting Patterns as Needed

Cut stock of width 10 into pieces of lengths 6, 4, and 3. Produce two pieces of each length while minimizing the number of stock pieces. Represent cuts from one stock piece by a pattern a=(a₆,a₄,a₃) with 6a₆+4a₄+3a₃≤10 and all entries nonnegative integers.

Enumerating all patterns can produce a large model. Give each pattern a usage variable xₐ, start with a small set of patterns, impose Σₐaᵢxₐ≥2 for each demand, and minimize Σₐxₐ.

### Distinguish the LP and Integer Stages

1. First allow continuous values for the pattern variables x. Obtain the dual weights λᵢ on the demand constraints.
2. Find the pattern that fits within one stock piece and maximizes λ₆a₆+λ₄a₄+λ₃a₃. This is a small integer knapsack problem.
3. If the maximum exceeds 1, a pattern has dual value above its unit cost. Add its variable and solve again.
4. If **exact pricing** shows that the maximum is at most 1, the dual constraints hold for all patterns. The resulting bound applies to the LP with the full set of patterns.
5. Requiring integral x is a separate step. Verify that any rounded pattern counts meet demand and combine branching with column generation when needed.

### Certify Optimality for This Example

For λ=(2/3,1/3,1/3), every legal pattern has weight at most 1, so the LP lower bound is 2×(2/3+1/3+1/3)=8/3.

An LP solution using 4/3 copies of (6+4), 2/3 copies of (6+3), and 2/3 copies of (4+3+3) meets demand exactly and uses 8/3 stock pieces. Stock pieces come in integer quantities, so the original optimum is at least 3. Three patterns, (6+4), (6+4), and (3+3), suffice, so the integer optimum is 3.

An integer optimum over a restricted set of patterns is an upper bound for the original problem. Failure to find a missing pattern with a heuristic does not certify that no better pattern exists.

For the classical method, see the [Gilmore–Gomory paper on cutting stock](https://doi.org/10.1287/opre.9.6.849) and the [SCIP guide to column generation](https://scipbook.readthedocs.io/en/latest/bpp.html).

## 6. Separate Facility Selection from Customer Assignment

Consider Benders decomposition if it is hard to solve the binary facility-opening decisions and the continuous shipment decisions together. First check whether fixing the facility decisions y leaves an easy assignment LP.

Facilities A and B cost 4 and 5 to open, respectively. Each has capacity 3, and each of the three customers has demand 1.

| Facility | Customer 0 | Customer 1 | Customer 2 |
|---|---:|---:|---:|
| A | 1 | 2 | 8 |
| B | 5 | 3 | 1 |

Shipment quantities xᵢⱼ are nonnegative. Each customer satisfies Σᵢxᵢⱼ=1 and each facility satisfies Σⱼxᵢⱼ≤3yᵢ. The master problem minimizes the opening costs 4yₐ+5yᵦ plus an estimate θ of the assignment cost.

1. Choose a value of y. Closing both facilities is infeasible, so add the feasibility constraint yₐ+yᵦ≥1 for this example.
2. With only A open, the assignment cost is 11. Use α=(1,2,8) and β=(0,7). For every customer and facility, αⱼ−βᵢ≤cᵢⱼ and β≥0.
3. This bounds the assignment cost below by Σα−3Σβᵢyᵢ for other opening decisions as well. Add θ≥11−21yᵦ.
4. With only B open, α=(5,3,1) and β=(4,0) give θ≥9−12yₐ.
5. With both facilities open, assign customers to their cheapest facilities for a cost of 4. Use α=(1,2,1) and β=(0,0) to add θ≥4.
6. Verify that each cut is valid for every y by dual feasibility, even though it was derived at a particular y.

The final master model gives 15 with only A open, 14 with only B open, and 13 with both open. Opening both and assigning customers 0 and 1 to A and customer 2 to B gives a feasible solution of cost 13. The lower and upper bounds agree.

If the subproblem is integer, LP dual cuts alone may fail to express its integer optimum exactly. Additional conditions, such as those for logic-based Benders decomposition, are needed. If a subproblem is infeasible, derive a certificate identifying which values of y you can rule out. Assigning an arbitrary large value to θ does not establish such a certificate.

## 7. Reduce a Large Game to a Smaller Game

### Do the State Features Preserve the Future?

In Kayles, two adjacent pins can be removed in a single turn to win. If the two pins are isolated, each turn removes just one pin and the first player loses. Merging the positions under the feature “2 pins remaining” loses the win–loss distinction.

To merge states exactly, verify that originals mapped to the same representative have corresponding legal actions, equal rewards, equal distributions over next representatives, and the same information constraints. Otherwise, treat the result as a feature-based policy or an approximate model and evaluate it in the original environment.

### Did You Restrict the Strategy Set?

In a zero-sum game with payoff matrix [[1,−1],[0,0]], keeping only the first column lets the first row guarantee 1. Adding the omitted second column gives the first row a possible payoff of −1, while the second row gives the original game's best guaranteed payoff of 0.

1. Solve the smaller game with the current list of strategies.
2. Find a best response to the resulting mixed strategy over every strategy allowed in the original game.
3. Add the new response to the list and solve again. Repeating this process for both sides is the double-oracle method.
4. When the lower and upper bounds from full best responses for both sides agree, the guarantee holds in the original game. If you searched only some opponent strategies, the result applies to that list.
5. Record what each reduction discards, whether it uses macro-actions to reduce the move count, larger terrain regions, clusters of cards, or a shorter horizon. Report measured performance and global proofs separately.

When composing several reductions, correctness at one layer provides no guarantee for a heuristic decision at a later layer. Keep a final validation step that checks the candidate on the original input under the original rules.
