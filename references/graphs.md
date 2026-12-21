# Model the problem as a graph and verify the answer

## Contents

1. Define what vertices and edges mean
2. Shortest paths and certificates
3. Topological sorting, components, and logical constraints
4. Minimum spanning trees
5. Matching and assignment
6. Maximum flow and minimum cut
7. Flow with lower bounds
8. Minimum-cost flow
9. Tree and offline queries
10. Counterexamples and final checks

## 1. Define what vertices and edges mean

A vertex represents a situation with a given set of possible future actions. An edge represents one allowed change. Separate vertices at the same location if keys, remaining discount coupons, whose turn it is, or the current time modulo a period affect the future. Combining n locations with a remaining coupon count from 0 through k gives V=n(k+1).

- Check whether the graph is undirected or directed. One undirected edge in the input permits movement in both directions.
- Check whether a path may revisit a vertex. Restricting the problem to simple paths can change both the optimum and the complexity.
- Handle parallel edges, self-loops, disconnected graphs, negative costs, and zero capacities. Verify that removing duplicates preserves the answer before doing so.
- Count V and E in the expanded graph. If you cannot materialize all states, generate a state's neighbors when you visit it.
- Describe how to map solutions from the original problem to the graph and back. State how each transformation changes the cost.

| Input structure | First candidate |
|---|---|
| Minimize the number of edges, or all edges have the same nonnegative cost | BFS |
| Edge costs are 0 or 1 | 0–1 BFS |
| General nonnegative costs | Dijkstra |
| Directed acyclic graph | DP in topological order |
| Negative edges with repeated visits allowed | Bellman–Ford and negative-cycle checks |
| All-pairs distances for small V | Floyd–Warshall |
| Pairing across two distinct groups | Bipartite matching |
| Quantities, capacities, or multiple paths | Flow |
| Connect all vertices at minimum cost | Minimum spanning tree |
| Path and subtree queries on a tree | LCA, Euler tour order, HLD |

## 2. Shortest paths and certificates

### Choose a processing order that suits the edge costs

1. Initialize distances to +∞ except for the source, which starts at 0. For an edge u→v of cost w, update when d[u]+w<d[v]. Skip the addition if d[u] is infinite.
2. In BFS, the first discovered distance is shortest, so mark vertices visited when you enqueue them. In 0–1 BFS, check for an improvement and push cost-0 edges to the front of the deque and cost-1 edges to the back.
3. In Dijkstra's algorithm, pop the smallest distance first. Discard stale entries whose distance is greater than the current d. Nonnegative costs justify settling the popped distance.
4. On a DAG, relax each vertex's outgoing edges once in topological order. Negative costs are allowed, and reversing the comparisons gives longest paths.
5. In Floyd–Warshall, put the intermediate vertex k in the outermost loop. The invariant is that only the first k vertices can serve as intermediates.

BFS and 0–1 BFS take O(V+E). Dijkstra with a heap typically takes O((V+E)log V), Bellman–Ford takes O(VE), and Floyd–Warshall takes O(V³). Check whether you can store V² entries.

### Identify which negative cycles matter

If Bellman–Ford still finds an improvement after V−1 full relaxation passes, check for the influence of a negative cycle reachable from the source. Determine whether the target is reachable from the vertices that can still improve. If repeated visits are allowed and the cycle can reach the target, there is no finite minimum. A negative cycle unreachable from the source leaves the shortest paths from that source unchanged.

If you need to satisfy difference constraints on all vertices or optimize a circulation, check cycles unrelated to the original source as well. You can add a super-source with a zero-cost edge to every vertex.

### Provide both a path and a lower bound

Give an actual path from s to t with cost D. Form the subgraph of vertices reachable from s that can also reach t. Find vertex potentials h such that h(v)−h(u)≤w(u,v) for every edge u→v in that subgraph. Summing the inequalities along any path shows that its cost is at least h(t)−h(s). If this difference equals D, the path is optimal.

For example, with s→a=2, a→t=3, and s→t=7, the path s,a,t has length 5. The values h(s)=0, h(a)=2, and h(t)=5 satisfy 2≤2, 3≤3, and 5≤7 on the respective edges, certifying that 5 is the shortest length.

To certify that t is unreachable, compute the set R of vertices reachable from s. Verify that s∈R, t∉R, and no edge leads from R to its complement. A large integer used as infinity is insufficient evidence on its own.

Changing parents on distance ties can create a cycle in the recovered path when zero-cost edges exist. Update parents only on strict improvement or use a separate consistent reconstruction rule.

## 3. Topological sorting, components, and logical constraints

### Process precedence constraints

Pop and process vertices with indegree 0. When removing an edge lowers a vertex's indegree to 0, enqueue that vertex. If fewer than V vertices are processed, a directed cycle exists. Find it to show why the precedence constraints cannot all hold.

Suppose all ready jobs can start in parallel, there are no further resource or release-time constraints, and job v takes t[v]. Its completion time is t[v]+max(completion times of its predecessors), or t[v] if it has none. If machines or staffing are limited, account for those constraints separately. A shared processing order alone does not require adding all job durations.

### Contract strongly connected components

Group mutually reachable vertices into strongly connected components (SCCs). The condensation graph is a DAG. Use it for reachability, dependencies, and detecting logical contradictions. Before summing weights in a component, verify that a feasible traversal can collect every reward once. Constraints on visit counts or paths within a component may require more than one value to represent it.

In **2-SAT**, turn the clause (a∨b) into ¬a→b and ¬b→a. If x and ¬x share an SCC, the formula is infeasible. For satisfiable instances, select truth values according to how your algorithm orders SCC IDs. Check the assignment against all original clauses, since picking the larger ID is valid only for the appropriate ordering.

Represent a **difference constraint** xᵥ−xᵤ≤c as an edge u→v of cost c. To satisfy constraints at all vertices, connect a super-source and compute distances. A negative cycle certifies a contradiction because summing its constraints gives 0≤a negative number. Represent equality as two opposite inequalities.

## 4. Minimum spanning trees

Consider Kruskal's algorithm to connect all vertices of an undirected graph in a tree at minimum total edge cost. Consider edges in increasing cost order and select only those joining distinct DSU components. Negative edges are allowed. If cycles are permitted, negative edges can change the minimum-cost connected subgraph problem. If you cannot connect all vertices, check whether the original problem is infeasible or asks for a minimum spanning forest.

- A connected set of n−1 edges is a tree. Self-loops do not contribute to connectivity.
- Inserting a non-tree edge e=(u,v) forms a cycle with the existing tree path from u to v. To certify optimality, check for every non-tree edge that the maximum cost along its tree path is at most w(e).
- An optimum can exist with equal weights. Strict inequality for every non-tree edge proves uniqueness of the given tree. The presence of tied weights alone does not imply multiple optimal trees.
- For a triangle with edge costs 1,2,3, the optimum is 1+2=3. The non-tree edge of cost 3 is more expensive than the maximum of 2 on its tree path.

Store path maxima alongside LCA binary lifting jumps to check a path in O(log V). Verify the spanning-tree objective directly, since the total cost of a shortest-path tree can differ from the minimum spanning-tree cost.

## 5. Matching and assignment

### Model one-to-one pairing

Place an edge between groups L and R for each allowed pair. A matching is a set of edges in which each vertex appears at most once. A maximal matching that permits no further greedy additions can still have less than the maximum cardinality.

With L={a,b}, R={x,y}, and edges {a−x,a−y,b−x}, picking a−x first leaves just one pair. Exchanging it for a−y,b−x yields two. An augmenting path represents this exchange by alternating between unmatched and matched edges.

1. Start at an unmatched left vertex.
2. Follow an edge outside the matching to the right. If that vertex is matched, follow the matched edge back to the left.
3. If you reach an unmatched right vertex, flip membership of the edges on the path to increase the number of pairs by one.
4. For large bipartite graphs, consider Hopcroft–Karp, which uses BFS to build layers and finds augmenting paths within one phase. Its typical time bound is O(V+E√V).

Odd cycles in general undirected graphs can make this procedure insufficient. Check bipartiteness with two-coloring. If the graph is non-bipartite, consider a blossom algorithm for general matching. A triangle leaves at least one of its three vertices unmatched.

### Certify maximum cardinality with a vertex cover of the same size

After finding a bipartite matching M, let Z be the vertices reachable from unmatched left vertices by the alternating traversal above. The set (L−Z)∪(R∩Z) covers every edge. If it has size |M|, no matching can be larger and M is maximum. Check the cover against every original edge.

### Add costs with an assignment model

For a square cost matrix C, use the Hungarian algorithm or minimum-cost flow to find a minimum-cost assignment that uses each row and column once. Remove forbidden pairs or give them a provably sufficient penalty. Picking each row's cheapest entry independently can select the same column twice.

In the matrix [[4,1,3],[2,0,5],[3,2,2]], choosing columns [1,0,2] gives cost 5. Row potentials α=[1,0,1] and column potentials β=[2,0,1] satisfy αᵢ+βⱼ≤Cᵢⱼ for every i,j and sum to 5. Every assignment costs at least 5, so the displayed assignment is optimal. For a rectangular matrix or optional assignment, choose dummy entries and costs to reflect the original problem.

## 6. Maximum flow and minimum cut

Store each edge's capacity and its current flow. The forward residual capacity is capacity−flow and the reverse residual capacity is flow. A reverse residual edge undoes a previous choice. Keep it separate from any original edge in the opposite direction.

- Edmonds–Karp uses BFS to find augmenting paths and runs in O(VE²). Dinic's algorithm uses a level graph and blocking flows, with a general bound of O(V²E). Choose an implementation that fits the instance.
- The amount you can send along a path is the minimum residual capacity on that path. Update forward and reverse residual capacities together.
- For a vertex capacity, split v into an entry and an exit with the vertex capacity on the connecting edge. Attach original incoming edges to the entry and outgoing edges to the exit.
- Justify any finite value used to represent unlimited capacity. In many cases a capacity greater than the total supply is sufficient. Watch for overflow in sums.

**To check optimality**, verify 0≤flow≤capacity on every edge and inflow=outflow at intermediate vertices. Find the set S of vertices reachable from s in the residual graph. When t∉S, the cut capacity is the sum of original edge capacities from S to its complement. Equality of the flow value and cut capacity proves maximality.

The graph with capacities s→a=3, s→b=2, a→b=1, a→t=2, and b→t=3 can send a total of 5. Sending 3,2,1,2,3 respectively satisfies conservation, and the cut {s} also has capacity 5. If you stop at a flow limit of 4, an augmenting path may remain. The reachable set then need not give a minimum cut.

Check the `flow_limit` and `min_cut` conditions in the [AtCoder maximum flow documentation](https://atcoder.github.io/ac-library/production/document_en/maxflow.html).

## 7. Flow with lower bounds

When the flow of edge e must satisfy ℓₑ≤fₑ≤uₑ, start by assigning its lower bound ℓ. The additional flow g=f−ℓ has capacity u−ℓ. If ℓ>u or a negative capacity results, the instance is infeasible.

1. Compute b(v)=the sum of incoming lower bounds−the sum of outgoing lower bounds.
2. If b(v)>0, v needs to send b(v) more. Add an edge SS→v of capacity b(v) from a super-source SS.
3. If b(v)<0, v needs to receive −b(v) more. Add an edge v→TT of capacity −b(v) to a super-sink TT.
4. Find a maximum flow from SS to TT and check whether it saturates every edge out of SS.
5. If feasible, recover f=ℓ+g on each original edge and recheck its bounds and the original conservation equations.

This procedure applies to a circulation, where every vertex has equal inflow and outflow. To send exactly F from s to t, add an auxiliary edge t→s with lower and upper bounds both equal to F. For a feasible flow of any value, use a t→s edge with sufficient capacity. To also maximize the value, keep the recovered flow and find additional s→t flow in the residual graph after removing the auxiliary edge and SS,TT.

With lower bounds, an original edge has forward residual capacity u−f and reverse residual capacity f−ℓ. A reverse capacity of f would let you cancel the mandatory lower bound. Add the augmentation to the recovered initial s→t flow value and check all lower bounds and conservation equations again.

For example, let a→b have lower bound 2 and upper bound 5, and b→a have upper bound 3. Then b(a)=−2 and b(b)=2. Send 2 along SS→b→a→TT to recover a flow of 2 on each original edge. If b→a has upper bound 1, the circulation is infeasible. Use this example to check the auxiliary edge directions.

## 8. Minimum-cost flow

First decide whether to fix a required flow F or minimize cost among maximum flows. With positive costs and no required volume, sending zero can be the cheapest solution. Verify the returned cost by summing flow×cost over the reconstructed original edges.

- For an original edge u→v of cost c, its reverse residual edge v→u has cost −c. The reverse sign accounts for undoing a previous choice.
- Successive shortest augmenting paths rely on maintaining a flow that is minimum-cost for its current value. Account for negative cycles in the initial graph before starting.
- Use potentials π to define the reduced residual cost c′(u,v)=c(u,v)+π(u)−π(v). Use Dijkstra when c′ is nonnegative on every residual edge the search can explore. Negative initial costs require a suitable shortest-distance initialization or a different algorithm.
- Updating potentials only on reachable vertices can be enough for search from one source. To use the potentials as a certificate of global optimality, check the condition on the entire residual graph.

**To certify optimality at a fixed value**, give potentials with c′≥0 on every residual edge. The difference between the current flow and any other flow of the same value decomposes into residual cycles. The potentials telescope on each cycle, so no such change can reduce the cost.

If a circulation can use vertices unreachable from the source, negative cycles there can still reduce the cost. For example, edges a→b of cost −3 and b→a of cost 1, each of capacity 1, have a cycle of cost −2. Include such components when verifying global optimality. See the [Stanford notes on minimum-cost flow](https://web.stanford.edu/class/cs361b/files/cs361b-notes.pdf#page=11) for the residual-cycle and potential conditions.

Check the assumptions of your library. The [AtCoder minimum-cost flow implementation](https://atcoder.github.io/ac-library/production/document_en/mincostflow.html) requires nonnegative costs when adding edges. For assignment, where every feasible solution uses the same number of edges, you can add a constant to the costs and subtract the resulting offset at the end. An offset can change the optimum when the number of edges used varies.

## 9. Tree and offline queries

- **Lowest common ancestor (LCA)** algorithms can equalize depths, then raise both vertices together to find the common ancestor. You can store path sums or maxima with binary lifting jumps. Use the correct identity for each operation.
- **Euler tour order** uses the fact that a subtree occupies a contiguous interval in DFS entry order. Distinguish an entry-only ordering from a sequence that records both entry and exit.
- **Heavy-light decomposition (HLD)** splits a tree path into O(log V) segments. If a segment query takes O(log V), the path query takes O(log²V). Order-sensitive operations such as concatenation or matrix multiplication also need reverse-direction summaries.
- **Centroid decomposition** splits the problem into components of at most half the size and processes their interactions with each separator. Order the computation to avoid counting pairs twice within the same child component. For distance constraints, check edge weights and whether they can be negative.
- **Offline connectivity** can put each edge's active time interval into a time segment tree and use a rollback DSU. Log the changes you need to undo and check that any path-compression scheme supports rollback. Reorder queries only when the problem permits offline answers.

For aggregating values on a tree and computing answers for every root, start with Section 5 of [dynamic programming](dynamic-programming.md).

## 10. Counterexamples and final checks

Include a single vertex, no edges, parallel edges, self-loops, zero-cost cycles, an unreachable target, negative cycles, tied costs, odd cycles, zero capacities, and equal lower and upper bounds. On large inputs, test both a deep path and a star.

Reconstruct the solution to the original problem before expansion. Run the path, matching, flow, or tree through an independent checker for the original constraints. Then look for a matching lower bound, upper bound, cut, or potential certificate. A single solver value is insufficient to verify the model transformation and implementation.
