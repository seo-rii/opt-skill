# Finding good solutions and strategies within a time limit

## Contents

1. Fix the feasibility rules and objective.
2. Choose a solution representation and move operators.
3. Check score updates and undo operations.
4. Use local search, tabu search, and iterated improvement.
5. Use simulated annealing.
6. Rebuild part of a solution.
7. Use beam search.
8. Apply MCTS and PUCT.
9. Evolve several candidates.
10. Tune parameters and code.
11. Combine algorithms and allocate time.
12. Use failures to choose the next approach.

## 1. Fix the feasibility rules and objective

1. Write down the official scoring formula exactly. For cost minimization, using `S = -cost` inside the search is fine. Report results in the original units. Distinguish total, mean, rank, and worst-case loss.
2. Start with the simplest feasible solution. If the order is unconstrained, use input order. For a bot, start with the first legal move. Verify it with the judge.
3. Keep separate copies of the current solution `cur` and the best feasible solution so far `best`. Make sure you can output `best` on search failure or timeout.
4. Distinguish the best single game in a randomized run from the policy's expected score. To compare candidate policies, evaluate each repeatedly and follow the [experiment design](experiments.md).
5. Compare with an exact solution on small instances. If an exactly evaluated score on the same objective is better than the proven optimum, inspect the feasibility check, scoring formula, and possible omissions in the exact solver. A single game's reward can exceed the optimal expected value.

With a total time limit of 2 seconds, measure and reserve time for input, copying the solution, final validation, and output. Use a monotonic clock to track elapsed time.

## 2. Choose a solution representation and move operators

| Solution type | Moves to try first | Constraints to maintain |
|---|---|---|
| Visit order or permutation | Swap two positions, remove and reinsert an item, or reverse a contiguous segment | Every item occurs exactly once. |
| Set of selected items | Add or remove an item, or swap one selected item for an unselected item | Check cardinality and capacity. Swaps alone preserve the selected count. |
| Assignment and ordering of jobs on machines | Relocate a job, swap two jobs, or reorder jobs | Check precedence, time overlap, and machine eligibility. |
| Grid or graph | Change a cell value, replace a path segment, or exchange edges | Recheck constraints such as connectivity, repeated visits, and fixed cells. |
| Real-valued weights | Adjust one coordinate or several coordinates together | Respect units and ranges, and keep probabilities normalized to sum to 1. |

- Check which feasible solutions can reach which others through your move operators. Restrictive neighborhoods can rule out different cardinalities or connectivity patterns.
- Use feasibility-preserving operators when possible. If you use repair, record whether it repeatedly fixes the same failures or makes all candidates look alike.
- If temporary violations are allowed, store their sizes separately from the original score. A large penalty weight alone does not ensure feasibility. Check the final `best` against the original rules.
- For prioritized objectives, compare tuples or optimize in priority order. To use a weighted sum, prove a bound showing that one unit of a higher-priority objective outweighs all possible variation in later objectives.

## 3. Check scoring and undo operations first

1. At first, recompute the entire score after every move. Switch to computing only the score change after checking against full recomputation.
2. Save the affected values before applying a move. If the move is rejected, restore the arrays, reverse indexes, cost, resource counts, and caches. Verify that applying and undoing a move restores the original state.
3. Compare full and incremental scoring at intermediate states after thousands of moves too. If floating-point error accumulates, periodically recompute the full value.
4. If copying states is a bottleneck, try a list of changes and an undo operation. Benchmark both methods. Slow output and logging can also cut the number of search iterations.

**Check a path reversal example.** For symmetric distances, a 2-opt move removes `(a,b)` and `(c,d)`, reverses the segment between them, and inserts `(a,c)` and `(b,d)`. Compute the cost change by subtracting the old edge total from the new one. If the old lengths are 7+6 and the new lengths are 3+4, the cost falls by 6. If costs depend on direction, every reversed internal edge can change cost too. Test adjacent cut points, wraparound edges, and lengths of 2 or less separately.

## 4. Start with local search and iterated improvement

- **First improvement** considers moves in order and applies the first improving move. It can complete iterations quickly and is sensitive to the order. Compare with randomized ordering as well.
- **Best improvement** examines the whole neighborhood at each step and applies the best move. If scanning the neighborhood is expensive, first improvement can make more moves in the same time.
- Allowing unlimited moves with zero improvement can lead to cycles. Limit the number of tie moves or track recent states. A neighborhood with no improving moves establishes only local optimality with respect to that neighborhood.

**For tabu search,** temporarily forbid a recent choice from being reversed. For example, after moving a job from machine A to B, forbid moving it back to A for several moves. Specify the tabu tenure and the attribute that becomes tabu. You can allow exceptions for moves that strictly improve the best feasible solution. Decide whether to shorten the tenure or restart when all moves are tabu.

**For iterated local search (ILS),** follow these steps.

1. Improve the initial solution to a local optimum.
2. Perturb the solution, for example with two or three large swaps. Increase the perturbation if the search immediately returns to the same local optimum.
3. Run local search again, then decide whether to keep the old solution or move to the new one. Save the best overall solution separately.

**For variable neighborhood search (VNS),** visit successively larger neighborhoods, such as one-item relocations, two-item swaps, and segment replacements. Return to a small neighborhood after an improvement. Sampling from a large neighborhood is an option. Limit the sample count and search time.

Start with a baseline using simple swaps. Add one technique at a time to see which inputs improve and which regress.

## 5. Accept a temporary score reduction with simulated annealing

For a score to maximize, compute `Δ = S(next) - S(cur)`. Accept a move if `Δ ≥ 0`. Otherwise, accept it with probability `exp(Δ/T)`, where `T` must be positive. For cost minimization, use the difference in the negative cost to preserve the sign convention.

1. Measure typical losses near the initial solution. For example, to accept a 5-point loss with probability 80% at the start and 1% at the end, use `T = -5 / ln(probability)`.
2. This gives an initial temperature of about 22.4071 and a final temperature of about 1.08574. At completion fraction t between 0 and 1, use `T(t) = T_start × (T_end/T_start)^t` to cool. The halfway temperature is about 4.93236.
3. Recalibrate the temperature when the score scale or type of move changes. Multiplying scores by 100 with the same temperature changes the rate of accepting worse moves.
4. Record the acceptance rate, number of improvements, and when the best score last changed. If moves are rejected from the start, the temperature may be too low or the neighborhood too large. If the solution keeps fluctuating until the end, lower the final temperature.
5. You can reheat after stalling or use several starts. Allocate actual time to each run. Report empirical performance within the time limit. A finite set of runs alone leaves global optimality unproved.

## 6. Rebuild part of a solution

In **large neighborhood search (LNS)**, free part of the solution and keep the rest fixed. For example, remove five delivery customers or unassign a group of jobs with frequent conflicts.

1. Select the items to remove in different ways, such as randomly, by high cost, or by proximity.
2. Reinsert items in the cheapest positions or solve a small subproblem using exhaustive search, DP, or CP-SAT. Put a time limit on each repair.
3. Try inserting items with the largest cost difference between the best and second-best positions first. This prioritizes items whose alternatives would become expensive if their best position were lost.
4. Revert to the previous solution if repair fails. Even an exact subproblem solution can improve further if you change the fixed parts.
5. In adaptive LNS, track the improvement and time for each removal and repair pair and adjust how often you choose it. Keep some budget for trying other pairs even if one was initially lucky.

See the [original LNS reference](https://orbit.dtu.dk/en/publications/large-neighborhood-search-2/). Larger subproblems increase both improvement potential and repair cost, so compare under the same total time budget.

## 7. Keep multiple futures with beam search

1. From the starting state, expand all legal next choices. Record complete solutions at their official scores.
2. Merge only states with equivalent continuations. Turns, resources, remaining items, and repetition records can affect the next moves. Store parent identifiers to reconstruct the path without copying it at every step.
3. Rank by cumulative score and estimated remaining score, keeping at most B candidates. If the top B are nearly identical, consider reserving some slots for different features.
4. If reaching the end is difficult, complete current candidates with a fast greedy method. Measure the maximum beam size per depth, memory use, and time for final completion.
5. Use estimates to order candidates. Permanent pruning based on an estimate requires proof that it bounds all descendant scores.

If a beam of width 8 misses a good solution, check the effect of width 16 under the same 2-second limit. The reachable depth might fall by half. Vary width, evaluation, and deduplication separately. To prune a dominated state, prove that each of its possible continuations can be matched by a retained candidate with no worse result.

## 8. Apply MCTS and PUCT to the right model

MCTS needs a simulator that quickly generates legal moves and computes successor states. Start with finite sequential games of perfect information. For chance, private information, and simultaneous choices, use the models in [Stochastic games](stochastic-games.md) and [Equilibria](equilibria.md).

**Repeat these four steps.**

1. During selection, prioritize unvisited legal moves. Once all have been visited, choose a move with high `Q + c√(ln N / n)`. N is the parent visit count, n is the edge visit count, and Q is the average reward from the point of view of the player choosing that move. Evaluate the formula only when N and n are positive.
2. Add the new edge and successor state. Sample chance outcomes at their specified probabilities. Picking a high-scoring chance outcome changes the game.
3. Roll out to the end with a fast policy or evaluate with a value function. Specify the cutoff and whose perspective the return value uses.
4. Update visits and rewards along the path. An extra turn keeps the player's reward perspective. When sharing state nodes, check edge statistics and loop handling.

For N=25 and c=1, suppose A has Q=0.6,n=20 and B has Q=0.4,n=5. The UCT scores are approximately 1.00118 and 1.20236. The search chooses the less-explored B. Use the exploration bonus for search priority. An actual win rate or payoff upper bound requires separate computation. Retune c when reward units change.

**PUCT**, used by [AlphaZero](https://arxiv.org/pdf/1712.01815), takes a policy prior P. A common selection formula is `Q + c P√N/(1+n)`. With priors 0.8 and 0.2 for the two moves above, the scores are about 0.79048 and 0.56667. Specify initialization of unvisited values, tie-breaking, illegal move removal, and probability renormalization. Check the implementation's exploration rule to ensure moves with zero prior probability still get considered.

- For the final decision, use the most visited move at the root as the default candidate. Specify separately the random selection rule for training self-play and the choice rule for evaluation.
- Set exploration noise appropriately for training and evaluation. To reuse a tree from a previous turn, follow the branch matching the actual state and observations.
- If simulations frequently miss a decisive opponent move, add threat checks, short exact search, or a tactically stronger rollout policy. Compare at equal time.
- If you sample several hidden states, the action distribution still has to agree whenever the player's action and observation history is the same. Averaging actions chosen with full knowledge of each hidden state can produce a strategy that cannot be executed under the actual information constraints.

See the [original UCT paper](https://aima.eecs.berkeley.edu/~russell/classes/cs294/s11/readings/Kocsis%2BSzepesvari%3A2006.pdf) and the [OpenSpiel implementation](https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/python/algorithms/mcts.py). Check the convergence assumptions and the implementation's departures from the paper. Report empirically good moves from finite search separately from proven game values.

## 9. Evolve several candidates

Try a **genetic algorithm** when keeping several solutions is useful and recombining their parts preserves valuable structure.

1. Initialize a population with several feasible solutions from different methods. A population of clones explores little.
2. Favor strong candidates during selection while retaining some diversity. Copy the parents before applying crossover and mutation.
3. For permutations, use a permutation-specific crossover operator. Concatenating halves of `[1,2,3,4]` and `[4,3,2,1]` can yield `[1,2,2,1]`. Account for any repair of duplicates and omissions when evaluating the approach.
4. For mutation, try bit flips on selection sets, swaps and insertions on permutations, and noise on real values. Invalidate the score cache for a changed solution.
5. Keep the best feasible solution from each generation and measure diversity. Compare adding a short local search after crossover. Check data types and copying behavior when using the [DEAP operators](https://deap.readthedocs.io/en/master/api/tools.html).

Consider **CMA-ES** for correlated real-valued parameters. It samples vectors from a distribution described by a mean and covariance and updates the distribution toward better directions. Set compatible units and initial step sizes and specify boundary handling. Treating an assignment permutation as a real vector and rounding can break feasibility and neighborhood structure. Consult the [authors' tutorial](https://arxiv.org/abs/1604.00772) and verify the continuous and mixed-integer support of the chosen implementation.

For multiple objectives, determine how much one objective can be sacrificed to improve another according to the original problem. A Pareto set still needs a decision rule for which solution to output.

## 10. Tune parameters and code systematically

| What to change | Initial approach | Considerations |
|---|---|---|
| Integer and categorical parameters with few choices | Small grid or random search | Exclude combinations that do not apply using conditional parameter definitions. |
| Several types of parameters | Consider Optuna's TPE | Align the score direction, search ranges, and invalid combinations first. |
| Correlated continuous weights | Consider CMA-ES | Set variables to similar scales. |
| Evaluation formulas and strategy code | Define what ShinkaEvolve may change | Keep the official judge and validation data outside the candidate code's change scope. |

- Sample positive parameters with large scale differences, such as temperature or learning rate, on a logarithmic scale. Check how performance changes with beam width and time budget before assuming monotonic improvement.
- A cheap evaluation can narrow the field before spending a larger budget on survivors. Verify that rankings on small inputs or short runs agree with the final ranking.
- Some strategies start with low scores and improve later. For early stopping, compare candidates at equivalent progress and check for delayed improvement. See the [Optuna sampler and pruner documentation](https://optuna.readthedocs.io/en/stable/tutorial/10_key_features/003_efficient_optimization_algorithms.html).
- Use [Pahcer](https://github.com/terry-u16/pahcer) to batch AHC-style seeded tests or [ShinkaEvolve](https://github.com/SakanaAI/ShinkaEvolve) to generate code candidates. If the tools are unavailable, run each version and record the results directly.
- Finalize the candidate before using a private final evaluation in [ALE-Bench MCP](https://github.com/SakanaAI/ALE-Bench/blob/main/docs/mcp_server.md). Check the applicable budget rules for each contest.

## 11. Combine algorithms and allocate the time budget

1. Compare baselines with different structures under the same budget, such as greedy search, local search, and beam search. Keep candidates with different failure modes.
2. Check which method works better according to input size, density, and tightness of constraints. Build a selection rule from tuning data and evaluate it on fresh inputs.
3. A quick method can find a feasible solution first, and another method can improve it in the remaining time. When passing a solution between methods, check that their constraints and scoring definitions agree.
4. You can allocate time to later attempts based on improvement and time spent during short periods. Leave room for methods that improve late, even if their early rate is low.
5. When taking the best solution from several runs, include the time and memory of all runs in the budget. Running many searches in parallel on one CPU core slows each of them.

## 12. Choose the next step based on what you observe

| Observation | What to check first | Possible change |
|---|---|---|
| No improvement | Sign of the score change, move legality, repair errors | Larger neighborhood, different initial solution, annealing |
| A high score but a failed submission | Final legality, output, time, and memory | Reserve final validation time and copy the best solution |
| Weak results despite many search steps | Objective alignment and tactical failures | Evaluation function, short exact search, rollout policy |
| Large regressions on particular inputs | Per-input changes and reproduction logs | Select a method by input conditions or use a neighborhood targeting that weakness |
| Combined methods are slower | Copying, validation, threading, and memory bottlenecks | Remove unhelpful combinations and reallocate the budget |
| Optimality is also required | Global lower and upper bounds or a proof covering all responses | Continue with [Proof methods](proof.md). |

In the final report, include the actual budget, score aggregation, number of failures, and results on new inputs. Use [Experiment design](experiments.md) to choose a conclusion supported by the scope of validation.
