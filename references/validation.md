# Validate Solutions, Models, and Implementations as Needed

Write down one claim that could be wrong in this change and choose the smallest check that would expose the error. An independent reference is useful for new optimizations, pruning rules, and model transformations.
A few relevant inputs may suffice for a wording or simple output-format change. Write checks that exercise the behavior independently and install a new tool only when the check calls for it.

## Contents

1. Record actual runs and results
2. Build a small independent reference solver
3. Validate the mapping between the original problem and the model
4. Differential, property-based, and metamorphic testing
5. Shrink counterexamples and connect stress.py
6. Observations and information leaks in games
7. Alpha–beta search and transposition tables
8. Incremental scoring and rollback in heuristics
9. Numerical bounds and certificates
10. Order regression checks by relevance
11. Report experiments and proofs

## 1. Record What You Actually Ran

- Record the input, executed code version, compilation options, random seed, time limit, output, and exit code together. Confirm that the changed code was rerun.
- For a C++ submission, compile the actual source with an allowed language standard and run the binary. A Python translation exercises a separate implementation.
- Label results for code you did not run as **expected results**. Distinguish launch failures, timeouts, invalid output, and wrong answers. Include failed runs in the record.
- For external programs, check how to pass an argument list, capture output, inspect `returncode`, and set `timeout`. Set a time limit explicitly when needed. See the [official Python subprocess documentation](https://docs.python.org/3/library/subprocess.html).
- Use [tools.md](tools.md) for commands and JSON formats. Record whether a computation finished for an input and whether you proved optimality for that input.

## 2. Build a Small Independent Reference Solver

An oracle is a function that gives a reference answer for comparison. Verify the oracle itself on boundary cases you can decide by hand.

1. On small inputs, enumerate legal choices directly and recompute their scores under the original rules. Explain why the generator covers all possible solutions.
2. Keep the reference solver independent of the candidate's recurrence, symmetry reduction, pruning, and incremental scoring code. A shared erroneous assumption can make both solvers produce the same wrong answer.
3. For games, check terminal rules and turns first. In a cyclic game, the reference needs a rule for cycles beyond labeling any state on the recursion stack a loss.
4. Limit the comparison scope up front. If you enumerated all cases for n≤6, record that scope and check larger numeric ranges, deeper recursion, and overflow separately.
5. Agreement alone leaves independence unverified. For ambiguous cases, check by hand, use a different representation, or obtain an optimality certificate. A solver also gives an invalid reference if its model misrepresents the problem statement.

If the reference solver is too expensive for large inputs, use exact answers on small inputs and check feasibility, bounds, and problem-specific invariants on large ones.

## 3. Validate the Mapping Between the Original Problem and the Model

If you claim an exact reformulation, check both directions. See [solver-modeling.md](solver-modeling.md) and [proof.md](proof.md) for the conditions.

| Direction | What to verify on a small input | Errors this exposes |
|---|---|---|
| Feasible original solution → model variables | Do they satisfy every constraint and preserve the objective value? | Omitted choices, overly restrictive variable bounds, invalid symmetry breaking |
| Model solution → original answer | Can you reconstruct a real assignment, route, or strategy? | Fractional items, disconnected subtours, use of hidden information |
| Reconstructed answer → independent checker | Does it recompute feasibility and score in the original units? | Errors in coordinates, edge indices, rounding, or duplicate use |

Matching every small solution provides evidence within the tested scope. A general equivalence claim needs a proof. A relaxation can admit model solutions that are invalid in the original problem. A restriction can exclude original solutions. Identify which transformation you used.

If there are several optima, accept a reconstructed answer that differs from the reference when it is feasible and has the optimal value. Check the actual choices as well as the objective value.

## 4. Use Differential, Property-Based, and Metamorphic Testing

**Differential testing** compares the reference and candidate results on the same input. If they disagree, use the original problem to decide whether the fault lies in the candidate, reference, parser, or checker.

**Property-based testing** checks conditions that must hold, such as conservation of capacity, uniqueness of permutation entries, or probabilities summing to 1. Include small invalid outputs to check that the checker rejects them.

**Metamorphic testing** checks a relationship that should hold after transforming an input, even without knowing the exact answer. Prove the conditions under which the relationship applies first.

| Transformation | Relationship when its conditions hold | Common misapplication |
|---|---|---|
| Rename vertices or items bijectively | The corresponding optimal values are equal | Costs, rights, or observations tied to IDs are left behind |
| Enlarge the feasible set without changing the objective | The minimization optimum cannot increase, and the maximization optimum cannot decrease | Requiring monotonicity from a time-limited heuristic's candidate score |
| Multiply the entire objective by k>0 without changing the feasible set | The optimal value is also multiplied by k | Rescaling only some costs or changing the rounding or penalty rules |

Adding a constant to every edge can change a shortest path when paths use different numbers of edges. Passing a few properties leaves optimality to be established separately.

For background, see the [original QuickCheck paper](https://research.chalmers.se/en/publication/237427) and the [original metamorphic testing paper](https://arxiv.org/abs/2002.12543). The methods can be applied without a specific package.

## 5. Shrink Counterexamples and Use the Right API

Save the original counterexample, then try removing vertices, jobs, or edges and simplifying numbers toward 0, 1, or a relevant boundary. At each step, recheck that the input remains legal and preserves **the same kind of failure**.
A smaller input can make a timeout disappear or expose a different error. Include the environment, seed, and initial state in the reproduction instructions.

[stress.py](../scripts/stress.py) exposes a Python API for comparing two deterministic functions. Import it from the skill root and define the callbacks for the problem before using the following pattern.

```python
from scripts.stress import find

tested, failure = find(cases, oracle, candidate,
    valid=valid, smaller=smaller, size=size,
    equivalent=equivalent, budget=500)
```

- `cases` is the initial finite collection of inputs. Ensure neither solver mutates the inputs. The API passes the objects without copying them.
- `valid(case)` checks whether the input is legal. An invalid generated initial input or an empty collection raises `ValueError`.
- `smaller(case)` produces a finite collection of shrink candidates. `size` should return a measure that cannot decrease indefinitely, such as a nonnegative integer or a fixed-length tuple of nonnegative integers.
- `equivalent(case, expected, actual)` tests equivalence. If omitted, the API uses `==`. When several answers can be correct, check the candidate's feasibility and objective value.
- `budget` limits **only the number of shrink candidates attempted**, counting invalid candidates and candidates with no decrease in size. Limit the number of original inputs and each solver's runtime separately.
- The API stops at the first discrepancy and returns after attempting to shrink it. `tested` counts checked original inputs. `failure=None` means those inputs produced no discrepancy.
- In `Failure`, `index` starts at zero, `original` is the first counterexample, `reduced` is the shrunken counterexample, `expected` and `actual` are the **results for the shrunken counterexample**, and `checks` counts shrink attempts.
- By default, shrinking preserves a difference in results. To preserve a particular failure mode, distinguish it in the equivalence callback or confirm the cause again on the shrunken case.
- Exceptions and timeouts propagate without automatic shrinking. If the discrepancy disappears on the final rerun, the API raises `ValueError`. Check the seed and how global state and caches are initialized.

The built-in demo runs with `python3 -B scripts/stress.py`. In the observed run, it shrank the first input, 8, to the counterexample 1 and reported `expected=False`, `actual=True`, and `checks=8`. This result is for the tool's example.

The value of `reduced` depends on the reduction order and budget. A smaller counterexample may exist. For background on failure-preserving reduction, see the [original Zeller and Hildebrandt paper](https://www.st.cs.uni-saarland.de/publications/details/zeller-tse-2002/).

## 6. Check Observations and Information Leaks in Games

- Construct two legal worlds with the same **permitted observation history** and the same allowed policy memory. A matching current view with a different history can still represent different information.
- Change only hidden cards or private opponent information. Fix the observation, policy memory, and random state. If the policy changes its action, check whether prohibited information entered an input, cache, or global variable.
- If you cannot fix the random state, compare action distributions and account for sampling variation. Inspect the paths by which the code reads information too.
- Give the reference solver the same information restrictions. Averaging the best action chosen separately for each true hidden state can overstate what an executable policy can achieve.
- Check that chance transition probabilities sum to 1, that reward units match, and that the signs of scores are consistent on your turn and on an opponent's turn. Check information flow and equilibrium conditions directly even if win rates are high.

For the Bellman equations and information-set conditions, see [stochastic-games.md](stochastic-games.md). For the scope of a best response, see [equilibria.md](equilibria.md).

## 7. Test Alpha–Beta Search and Transposition Tables in Stages

First compare unpruned minimax and alpha–beta on the same small game, then enable the transposition table (TT), which caches search results for states.

1. Use the same legal moves, terminal rewards, evaluation function, and depth definition. Change the move-processing order and verify that a completed search returns the same value.
2. Treat `EXACT` as an exact value, `LOWER` as a lower bound, and `UPPER` as an upper bound. Record a cutoff outside the search window with the appropriate bound.
3. If the TT narrowed the window, preserve the source of the bound and the actual window searched. Mark results from an interrupted or timed-out search as incomplete.
4. Include the turn, resources, and repetition history needed for termination in the key. Verify collision handling, such as comparing the original states, before treating two states with the same hash as equal.
5. When validating a depth-h search, use the same depth h and evaluation conditions. A deeper search may return a different value from the shallower depth-limited search.
6. Include transpositions reached by different paths or move orders, ties, forced losses, repetitions, and narrow windows. Check that stored bounds bracket the independent minimax value.

For alpha–beta correctness, see the [original Knuth and Moore paper](https://doi.org/10.1016/0004-3702(75)90019-3). For implementation structure, see [games.md](games.md).

## 8. Compare Incremental Scoring and Rollback with Full Recalculation

1. For a small feasible solution s and a move m, compute f(s′)−f(s) by full rescoring and compare it with the implementation's delta. Check the sign convention for score increases and cost decreases.
2. Apply a move then undo it. Verify that the assignment, resource use, cache, and score all return to their previous states.
3. Check sequences of moves, repeated visits to an item, rejected moves, and invalid moves. Reversing a segment can change costs on its internal edges if the costs depend on direction.
4. Ensure your saved best solution is a separate object from the current solution. You must be able to reconstruct it under the original rules after the current solution changes.
5. Start with the modified delta, move, and rollback paths. Extend to longer sequences if state corruption could still accumulate.

For search techniques and how to retain the best solution when stopping, see [search.md](search.md). Record legality errors separately from regressions in score quality.

## 9. Check Numerical Comparisons and Bound Directions

Use exact arithmetic when practical for integer and rational problems. Converting measured inputs to fractions preserves their underlying uncertainty.

Minimization has `valid lower bound ≤ true optimum ≤ feasible candidate value`. Maximization has `feasible candidate value ≤ true optimum ≤ valid upper bound`. To claim optimality, verify both inequalities and equality of the bounds.

For reconstructed real-valued solutions, recheck the original constraint residuals, integrality conditions, and objective value. A tolerance-based equality test establishes closeness under that test. Mathematical equality requires stronger evidence.

For tolerances, units, and scales, see the [official Gurobi numerical guide](https://docs.gurobi.com/projects/optimizer/en/current/concepts/numericguide/tolerances_scaling.html). Record the settings of the solver actually used.

When using the certificate checks in `tools.md`, read `exact` and `gap` alongside the exit code. Round bounds exactly only after proving integrality of the objective value or a known objective lattice spacing.

## 10. Order Regression Checks by Relevance

- **First, the fixed counterexample.** Rerun the original and shrunken cases and verify that the same error is gone. Know which reintroduced defect would make the check fail.
- **Second, adjacent boundaries.** Cover both sides of the changed comparison, empty cases, ties, maxima, and any other conditions touched by the change.
- **Third, a small independent comparison.** Enumerate affected inputs or use a fixed-seed sample within the affected state or model scope. Keep checks focused on the change.
- **Fourth, reconstruct the actual output.** Feed the output or actions from the submitted binary or actual strategy interface to a checker for the original problem.
- **Fifth, residual risk.** Add representative large inputs or long runs if performance or accumulated state changed. Finish the checks and deliver once the remaining risk is adequately covered.

Keep the counterexample input with the reason it fails. Automatically updating an expected output to match an incorrect current result can make the test preserve the bug.

## 11. Report Experiments and Proofs

| Evidence obtained | Conclusion to report |
|---|---|
| Exhaustive agreement on particular small inputs | No discrepancies within the stated generation scope, including the assumptions of the generator and reference solver |
| Random inputs or bot matches | Performance on the tested inputs, seeds, and opponents, including timeouts and regressions |
| A valid bound that matches a feasible candidate | Optimality for that original instance, including the model correspondence and the scope of the certificate verification |
| An argument or machine-checked proof for arbitrary inputs | The proposition actually proved and its conditions, with the extent of implementation coverage |

For random samples, keep independent units and separate evaluation as described in [experiments.md](experiments.md). A failed search for a better response leaves open the possibility that one exists.

In the final answer, briefly state what you changed, what you ran, and how any remaining unverified points limit the conclusion.
