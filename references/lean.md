# Completing an optimality proof in Lean

## Contents

1. Choose what to check
2. Translate the problem into types and propositions
3. Run the optimality example
4. Solve small goals first
5. Connect induction to the implementation
6. Check the proof and its axioms
7. Choose the environment and libraries
8. Diagnose failures and report results

For mixed Nash equilibria in finite games, start with [game theory in Lean](lean-games.md). It includes a Lake project importing `GameTheory` alongside the standalone Std example below.

## 1. Start with the most important proposition

Read the [mathematical proof guide](proof.md) and write down an argument you can explain by hand. Choose one of the following statements to formalize in Lean.

| What to check first | Form of the theorem | Additional checks |
|---|---|---|
| Optimal value for one input | This candidate is feasible and at least as good as every feasible solution | Does the full feasible space match the problem statement? |
| Correctness on an arbitrary input | For every input I, solve I satisfies the specification | Does the specification cover termination and infeasibility? |
| A key step in a complex solution | The state compression, recurrence, exchange, or upper bound always holds | Which other steps have been verified? |

If time is limited, prove the lemma most likely to contain an error. When you check one theorem, identify that theorem as the scope of the machine verification.
Defining states and strategies can take longer than doing the calculations. Verify that the library formalizes the rules you need and use the relevant theorems.
If Lean is unavailable, continue with the mathematical argument. If you write a formal file without running it, mark its output as expected.

## 2. Map the wording of the problem to Lean definitions

1. Choose types first. Use `Nat` for natural-number counts and `Int` for integers that can be negative. Choose structures that fit fractions, real numbers, and probabilities.
2. Define feasibility as a function into `Prop`, such as `Feasible`. Define the scoring function separately, for example as `Score`.
3. Include the turn, remaining resources, past observations, and any other information affecting the future in the state. If two situations mapped to the same state allow different moves, revise the definition.
4. Split the theorem into feasibility, the candidate's score, and a bound that applies to every other solution. Check the direction of the inequality for maximization or minimization.
5. To prove a claim for arbitrary inputs, make the input a theorem parameter. Constants restrict the proof to a specific case.
6. Use assumptions justified by the statement. Keep the candidate's optimality in the conclusion of the theorem.

In `Nat`, n−k is zero when n<k. When modeling removal of k stones, state the condition n≥k separately. Check how negative values and overflow are handled when choosing between `Int` and `Nat`.
For randomized strategies, define nonnegative probabilities that sum to 1 and require the same action distribution throughout each information set.
A strategy executable under the original rules takes only observable information as input.

## 3. Run the bundled example

[Optimality.lean](../scripts/Optimality.lean) is a standalone file that imports only Std. Run this command from the skill directory.

```bash
lean scripts/Optimality.lean
```

Inside an existing Lake project, use its `lean-toolchain` and run `lake env lean path/to/file.lean`. Quote the path if it contains spaces.
Both theorems in this file were compiled successfully with **Lean 4.37.1**. If you use a different version, check the diagnostics from your run.

### Put the candidate and global upper bound in one theorem

```lean
import Std

def Feasible (x y : Nat) : Prop := x + y ≤ 4 ∧ x ≤ 2
def Score (x y : Nat) : Nat := 3 * x + 2 * y

theorem packingOptimal :
    Feasible 2 2 ∧ Score 2 2 = 10 ∧
    ∀ x y : Nat, Feasible x y → Score x y ≤ 10 := by
  constructor
  · unfold Feasible
    decide
  constructor
  · rfl
  intro x y h
  unfold Feasible at h
  unfold Score
  omega

#print axioms packingOptimal
```

The bundled file uses the `OptSkill` namespace to avoid naming collisions. The statement and proof follow the same pattern.
The first `constructor` makes feasibility a separate goal. The second separates the score of 10 from the upper bound on every solution. The `intro` tactic introduces arbitrary x and y and their feasibility assumption. The `omega` tactic proves the bound from the unfolded linear inequalities over natural numbers.
The theorem covers every pair of natural numbers that satisfies the definition, including values beyond any finite test range such as x,y≤100.

### Reuse an upper-bound certificate

The `optimalFromBound` theorem in the same file combines three proofs.

- `feasible` proves that the candidate is feasible.
- `attained` proves that the candidate's score equals `bound`.
- `upper` proves that every feasible solution scores at most `bound`.

Together they establish optimality. When applying this general theorem to a new problem, prove all three premises for that problem.
In the verified run, `packingOptimal` depended on `propext`, `Classical.choice`, and `Quot.sound`, while `optimalFromBound` had an empty axiom list. Both proofs passed without `sorryAx`.

## 4. Read the current goal and proceed one step at a time

The statement next to `⊢` is the goal to prove. The names above it are available variables and hypotheses. When an error occurs, fix the first cause and rerun the file.

| Shape of the goal or hypothesis | First action | What to check |
|---|---|---|
| ∀x, P x | `intro x` | x enters the context and the goal becomes P x |
| P → Q | `intro h` | h proves P and the goal becomes Q |
| P ∧ Q | `constructor` | Two goals appear, P and Q |
| ∃x, P x | Supply a concrete witness x | The remaining goal shows that x satisfies P |
| A named definition hides the expression | Use `unfold` or pass the definition to `simp` | The underlying expression becomes visible |
| An equality can replace an expression | Pass the equality to `rw` | The relevant part changes to an equal expression |
| A theorem already has the needed conclusion | `exact` or `apply` | Check that the hypotheses match |
| Linear integer equalities or inequalities | `omega` | Check whether nonlinear products or hidden functions remain |
| The result depends on cases in the data | `cases` or `by_cases` | Discharge every branch |
| The property for smaller values yields the property for larger ones | `induction` | Prove the base case and the induction step |

Explain in one sentence how the goal follows from the hypotheses before choosing tactics.
When a tactic is absent from the standard library, check the packages imported in the file. For Mathlib tactics such as `linarith`, `nlinarith`, and `ring`, check the required imports and applicable expressions.
Search the library by the shape of the goal and its hypotheses. Similar theorem names can refer to different domains or directions.
If the full proof fails, isolate the difficult step in a small `example` or lemma. Once that step works, connect it to the main proof.

## 5. Connect induction, termination, and the algorithm

### Termination of recursive functions

1. Explain algebraically how the arguments get smaller in each recursive call.
2. Check whether structural recursion suffices. Otherwise, give a decreasing measure with `termination_by`.
3. Prove the required inequalities in `decreasing_by`. If the decrease fails, revisit the termination argument.
4. After proving termination, prove separately that the function's result satisfies the specification.

### Algorithm correctness

1. Define an independent `Spec(I,answer)`. State the required properties of an answer independently of the function that produces it.
2. First prove that the function returns an answer satisfying the original constraints.
3. Take an arbitrary other feasible answer and show that it cannot improve on the output.
4. If the problem allows infeasible inputs, prove the meaning of `None` or the separate result variant.
5. If you optimized the list or array implementation, prove that it produces the same result as the simpler mathematical function.

For loops, write an invariant on paper covering initialization, preservation, and the conclusion at termination. For memoization, define what each stored value means. Recursive cycles require their own termination argument even with a memo table.
A proof of a mathematical function in Lean covers that function. Check the numeric types, parser, update order, and output of a separate C++ implementation by compiling and comparing on small inputs.
Even when you execute the verified implementation, explain how the proved function connects to actual I/O and external code.

## 6. Inspect the assumptions of the final theorem

- Run `#print axioms theoremName` for the final theorem. This also shows axiom dependencies inherited through lemmas.
- Treat a proof as complete only after eliminating `sorry`, `admit`, `sorryAx`, and any added axioms that stand in for the conclusion.
- Distinguish standard mathematical axioms such as `propext`, `Classical.choice`, and `Quot.sound` from placeholders for incomplete proofs. Check which axioms the problem or project permits.
- Reread the specification even when the file compiles and closes every goal. An impossible hypothesis can imply a conclusion unrelated to the intended problem.
- `#eval` on many inputs checks those cases. A proof for every input requires a complete enumeration of the domain or a general theorem.
- Use `decide` for decidable closed propositions. Native evaluation, such as `native_decide`, can introduce trust in compiler evaluation and an additional axiom dependency. Check the reference for your project's version and report the axiom list. [Lean Axioms](https://lean-lang.org/doc/reference/latest/Axioms/)
- Understand the effect of options such as `trustEvalAsAxioms` before enabling them in newer versions. Choose a proof method that matches the required level of trust.

### When the specification must be compared independently

If you need to compare an AI-written theorem against an independent statement set by the problem author, consider the Lake comparator in a version that supports it.
A trusted specification should fix the required theorem names, statements, and permitted axioms. Protect that comparison specification from edits by the same agent so it can serve as an independent check.
Use this extra tool when the task calls for independent comparison. Check support and configuration for the project's version using `lake --help` and the [official Lake documentation](https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Lake/).
The `lake check` command adds project proof and axiom checks. You still need to establish that the specification matches the original problem. Report the optional checks you actually ran.

## 7. Choose the environment and game theory libraries

- In an existing project, inspect `lean-toolchain` and the dependency versions first. Diagnose failures against the intended versions before considering a version change.
- A small standalone integer proof may need only Std. If you need a theorem from Mathlib, pick a version compatible with the project.
- Check whether the combinatorial game library's assumptions match the rules, such as eventual termination and a loss when a player has no legal moves. Verify support for misère play and repetition rules separately.
- Use `noncomputable` for mathematical definitions or existence proofs when appropriate. Supply a separate executable algorithm when the task requires evaluating many states.
- Use the language server to read goals and errors when available. Otherwise, run the file on the command line and work through its diagnostics.
- Check the actual declarations and assumptions of proved theorems. Treat blueprints and goal lists as descriptions of planned work.

## 8. Continue after a failure

| Problem | Action to try first |
|---|---|
| Unknown theorem name | Check the actual declarations in the current imports and search results |
| Type mismatch | Check `Nat`, `Int`, and `Real`, the point where values are converted, and function argument order |
| An automatic tactic fails | Unfold definitions and extract intermediate equalities or inequalities as lemmas |
| The induction hypothesis is too weak | Generalize parameters that can vary and recheck the theorem statement |
| The termination proof is stuck | Look for calls that fail to decrease, extra turns, or cycles |
| The assumptions and goal appear inconsistent | Plug in a small original input and look for a specification or algorithm error |
| The tools cannot run | Save the mathematical proof and files, and report that machine verification is pending |

Report the exact proposition proved, the Lean and library versions, execution results, axiom dependencies, and the scope of the connection to the verbal specification and submitted code. If the user wants a short answer, give the main result and keep detailed evidence in the files.

## Primary sources

- For the roles of the intended proposition, kernel checking, and axiom inspection, see [Validating Lean Proofs](https://lean-lang.org/doc/reference/latest/ValidatingProofs/).
- For termination measures and conditions for partial correctness, see [Recursive Definitions](https://lean-lang.org/doc/reference/latest/Definitions/Recursive-Definitions/).
- For tactic behavior and version support, see the [Lean Tactic Reference](https://lean-lang.org/doc/reference/latest/Tactic-Proofs/Tactic-Reference/).
