---
name: opt-skill
description: >-
  Model game theory, algorithmic contest, combinatorial optimization, and numerical
  optimization problems. Find exact solutions, winning strategies, and equilibria,
  prove correctness or optimality, and improve score-based strategies through
  experiments. Use for large-scale state and variable design, aggregation,
  decomposition, column generation, Nim, Grundy numbers, minimax, Nash equilibria,
  imperfect information, MDPs, greedy algorithms, dynamic programming, graph
  algorithms, LP, MILP, CP-SAT, Z3, Lean 4 proofs with GameTheory and ExistsNashEq,
  axiom checks for mixed Nash equilibria, counterexamples, bounds and approximation
  ratios, AHC, or bot matches.
---

# opt-skill

Start by stating in one sentence what counts as a correct answer. When asked to solve, implement, or verify, deliver the result itself. Answer in the user's language.

## 1. Read the statement

Write down the following. Ask only when an open interpretation would change the answer.

1. **Output.** A value, the choices that attain it, a proof, or a program that acts each turn.
2. **Limits.** Input sizes, legal choices, ties, numeric tolerance, time and memory.
3. **Information.** Who knows what and when, and which events are random.
4. **Objective.** The exact scoring formula and what you are compared against.
5. **Decisions.** Every choice the program makes: when it is made, what it costs, what it is allowed to see. Section 3 tests each of these rows.

## 2. Open the matching reference

List a reference's headings with `grep -n '^## ' FILE`, then read only the section you need.

| Situation | Reference |
|---|---|
| The score is an average over random inputs or matches | Section 3 below, then [experiments](references/experiments.md) |
| The score is for a fixed input under a time limit | [score improvement](references/search.md) |
| The answer must be exact or proven optimal | [exact answers](references/exact-solutions.md), [proofs](references/proof.md) |
| State, variables, or constraints are unclear, or the model is too large | [modeling](references/modeling.md), [large models](references/large-problems.md), [worked models](references/modeling-recipes.md) |
| Exhaustive search, greedy, data structures | [algorithms](references/algorithms.md) |
| Earlier choices and remaining resources matter | [dynamic programming](references/dynamic-programming.md) |
| Paths, matching, flow | [graphs](references/graphs.md) |
| Alternating moves, Grundy numbers, minimax | [games](references/games.md) |
| Mixed strategies, Nash, CE, Stackelberg | [equilibria](references/equilibria.md) |
| Random transitions or hidden state | [stochastic games](references/stochastic-games.md) |
| SAT, SMT, LP, MILP, CP-SAT | [solver modeling](references/solver-modeling.md) |
| Derivatives, convexity, KKT conditions | [numerical optimization](references/numerical.md) |
| A bug, a counterexample, or a suspicious abstraction | [validation](references/validation.md) |
| Commands and certificate formats | [tools](references/tools.md) |
| A machine-checked proof (see section 4 first) | [Lean](references/lean.md), [Lean games](references/lean-games.md) |

## 3. Improve an average score

1. **Submit a legal baseline first.** Count invalid output and timeouts at their official score.
2. **Make evaluation cheap.** Run the policy in-process on thousands of inputs per minute, with random events drawn independently of the policy's choices. Check the simulator's mean against the official judge.
3. **Size the experiment before running it.** Pair candidates on the same inputs. With `sd` the standard deviation of the per-input difference and `d` the smallest gain worth having, run `n = 7.85 * (sd/d)^2` inputs (80% power, two-sided 5%). For sd 90 and d 20, n is 159.
4. **Value every decision from section 1.** Fill in one ledger row per decision:

   | Decision | Off | Simple threshold | Always | Ceiling: free and perfect | n | Verdict |
   |---|---|---|---|---|---|---|

   Reject a decision when its ceiling is below `d`. A difference within noise is `undecided`, so add inputs or keep the row open.
5. **Tune the surviving decisions together.** After a change in how much the policy spends or commits, rerun the rejected rows once with the new settings.
6. **Confirm one winner on fresh seeds.** The best of many candidates looks better than it is. Then run it through the official judge.

## 4. Decide whether a proof is needed

- The answer itself is a proof, a forced win, or an exact optimum: follow [exact answers](references/exact-solutions.md). Use Lean when the task requires a machine-checked proof.
- The task is to rank programs by average score: use section 3. A theorem about a simplified model does not rank programs on the official score. If the user asks for Lean here, say this in one sentence with the expected cost, then follow their choice.

## 5. Report

Give the answer first, then the evidence and its limits. Label each claim as a **completed proof**, an **exhaustive check within a stated range**, an **experimental result**, or an **untested hypothesis**. One feasible counterexample refutes an optimality claim. For experiments, state the baseline, inputs, paired difference with its standard error, and failures. Submit or change external systems only when asked.
