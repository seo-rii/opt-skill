# Proving Nash equilibria for finite games in Lean 4

## Contents

1. Identify the question
2. Check the project and theorem
3. Map the original problem to FinGame
4. Use the existence theorem
5. Reduce unilateral deviations to finitely many cases
6. Prove a specific equilibrium, its payoffs, and a counterexample
7. Apply the method to other problems
8. Diagnose failures and report the scope of verification

## 1. Choose the proposition that answers the question

| Question | Lean goal or procedure |
|---|---|
| Does this finite game have a mixed Nash equilibrium? | Apply `ExistsNashEq G` to `∃ σ : G.mixedS, G.mixedNashEquilibrium σ`. |
| Is this particular profile σ an equilibrium? | Prove `G.mixedNashEquilibrium σ` directly. The equivalence in section 5 reduces this to finitely many inequalities. |
| Can this candidate be ruled out? | Prove `¬ G.mixedNashEquilibrium σ`. Hold the other players fixed and find an action that strictly improves one player's payoff. |
| Can any one player gain at most ε by changing strategy alone? | Prove `OptSkill.IsApproxNash G σ ε`. Check that ε is nonnegative and bound each player's maximum deviation gain. |
| What are the specific probabilities and expected payoffs? | Find a candidate and verify the probability constraints, expected payoff equalities, and equilibrium conditions separately. |
| Is there a pure equilibrium? Is it unique? Does a strategy win against the worst opponent? | These are separate propositions. Exhibit a pure strategy profile, classify all equilibria, or prove a guarantee against all opponents, as required by the question. |

If the request concerns the theorem name or its axioms, use the short file in section 2. To verify a specific game or strategy, continue with sections 3–7.

## 2. Check the declaration in the GameTheory project

This skill uses [math-xmum/Brouwer](https://github.com/math-xmum/Brouwer/tree/0733484a2d5abc562d22dadd403e8a9006730448) as a Lake dependency. Install it through the Lake project in addition to the standard Lean distribution.
Keep the [project configuration](../scripts/lean-game/lakefile.toml), [toolchain](../scripts/lean-game/lean-toolchain), and [dependency lockfile](../scripts/lean-game/lake-manifest.json) together.
The project pins Lean and Mathlib at v4.35.0 and Brouwer at commit `0733484a2d5abc562d22dadd403e8a9006730448`.

Start in an environment with Git and [elan](https://github.com/leanprover/elan). If the installed skill is read-only or you need to modify an example, copy the entire `scripts/lean-game` folder into a writable working directory. The `.lake` build cache can be regenerated. Run these commands in the project folder.

```sh
lake --version
lake exe cache get
lake build
lake env lean CheckNash.lean
lake env lean NashCertificate.lean
```

The first run downloads external source code and the Mathlib cache, which requires a network connection and disk space. The cache speeds up compilation. The `lake build` command checks the example files. Use the existing lockfile to reproduce the pinned versions.
To check only the existence theorem, run `lake build CheckNash` and `lake env lean CheckNash.lean`. If a user project already builds the same library, try running the short file in that project with its existing toolchain.

The first commands in [CheckNash.lean](../scripts/lean-game/CheckNash.lean) are as follows.

```lean
import GameTheory

#check ExistsNashEq
#print axioms ExistsNashEq
```

Use `#check` to read the declaration's type and `#print axioms` to identify its axiom dependencies. Verify that the imported theorem applies to the proposition for your input. When you claim a specific strategy, inspect your own final theorem too.

This is the output of `lake build` in the bundled project with Lean 4.35.0, with file names and positions omitted.

```text
ExistsNashEq.{u_1} (G : FinGame) : ∃ σ, FinGame.mixedNashEquilibrium σ
'ExistsNashEq' depends on axioms: [propext, Classical.choice, Quot.sound]
```

Here σ has type `G.mixedS`. The example in section 4 compiles with this type made explicit. The symbol ∃ states that at least one such σ exists.

Read each axiom in the list according to its meaning. In a file using `open Classical`, Lean may print `choice` as a shortened form of `Classical.choice`.

- `propext` lets Lean treat logically equivalent propositions as equal.
- `Classical.choice` lets you select an element of a nonempty type. Computing that element numerically requires a separate procedure.
- `Quot.sound` identifies elements related by the given relation in the quotient.

## 3. Map the game rules to FinGame

Check how the problem maps onto the [Game and FinGame declarations](https://github.com/math-xmum/Brouwer/blob/0733484a2d5abc562d22dadd403e8a9006730448/Gametheory/Nash.lean#L15-L63) and the [definition of probability distributions](https://github.com/math-xmum/Brouwer/blob/0733484a2d5abc562d22dadd403e8a9006730448/Gametheory/Simplex.lean#L6-L8).

| Field | What to take from the problem | What to check |
|---|---|---|
| `I`, `HI`, `FinI` | The players, a default player, and finite enumeration | Is there at least one player, and does the enumeration include them all? |
| `SS i`, `HSS i`, `FinSS i` | Player i's pure strategies, a default strategy, and finite enumeration | Does every player have at least one strategy? Are all permitted strategies present? |
| `g i s` | Player i's real-valued payoff at pure strategy profile s | Does a larger value favor the player? If the problem gives costs, did you negate them? |
| `G.mixedS` | A distribution over each player's own strategies | Are all weights nonnegative, with each distribution summing to 1? |
| `G.mixed_g i σ` | Player i's expected payoff under independent mixing | During a unilateral deviation, do the other players' strategies stay fixed? Does the model permit a product distribution? |

In a sequential game, a pure strategy is a complete plan specifying an action at each information set. Include actions at information sets that play never reaches. The plan must use the same action at histories the player cannot distinguish. After reducing to a finite set of plans, check any extra requirements such as subgame perfection separately.
Games with joint recommendations such as CE and CCE, infinite action spaces, and general stochastic games require checking additional assumptions before using this theorem. See [equilibrium concepts](equilibria.md) and [information restrictions](stochastic-games.md).

## 4. Use the theorem when the goal is existence

```lean
example (G : FinGame) : ∃ σ : G.mixedS, G.mixedNashEquilibrium σ :=
  ExistsNashEq G
```

Compile this example with the type made explicit and check that the conclusion has the intended meaning. To fix an equilibrium within a proof and derive an additional property, use `obtain ⟨σ, hσ⟩ := ExistsNashEq G`. This provides some σ that satisfies the equilibrium condition. Proving it equals a specified numerical distribution would require a separate argument.
Using `Classical.choose` can select a witness from the existence proof. To compute values, find a candidate using [equilibrium methods](equilibria.md), then check the candidate as shown in the next section.

## 5. Reduce mixed deviations to pure deviations

The general theorem `OptSkill.nash_iff_pure` is in [NashCertificate.lean](../scripts/lean-game/NashCertificate.lean). To reuse it in another file, build this project and use `import NashCertificate`.

1. Choose a player i and hold all other players' distributions fixed.
2. Let D(a) be player i's payoff when playing pure action a with probability 1. In Lean, this deviation is `update σ i (stdSimplex.pure a)`.
3. Let u be the candidate's current expected payoff. Prove D(a) ≤ u for every a, including actions with probability zero in the candidate.
4. For any replacement distribution y, `FinGame.mixed_g_linear` expands the deviating payoff as Σ y(a)D(a). Since every y(a) is nonnegative, the sum is at most Σ y(a)u = u.
5. For the converse, choose the mixed deviation that assigns probability 1 to a single action.

To prove the equilibrium, use `apply (OptSkill.nash_iff_pure G σ).mpr` and introduce a player and an action. To refute it, obtain `(OptSkill.nash_iff_pure G σ).mp h i a` from the equilibrium hypothesis h and contradict it with the strictly higher payoff you calculated.
The equivalence holds for any number of players covered by `FinGame`. The four-term payoff expansion below applies to two players with two actions each.

### Approximate equilibrium

Use `OptSkill.payoff_bound_iff_pure G σ i U` to choose the upper bound U directly. Setting U to the current expected payoff checks exact equilibrium. Adding ε gives the check for an approximate equilibrium with additive error ε.

1. Specify ε in the units allowed by the problem. For example, “0.01 points” differs from “1%.” If you scale a player's payoffs by k > 0, scale that player's additive tolerance by k.
2. Prove `hε : 0 ≤ ε` and use `apply (OptSkill.approx_iff_pure G σ hε).mpr`. The goal becomes D(a) ≤ u + ε for every player i and action a.
3. If each of two players can gain at most 1/4 and both attain that gain, the smallest ε under this definition is 1/4. The sum of the gains, NashConv, is 1/2. Compare the individual entries in the checker's `deviation_gains`.
4. If you check only some actions, prove an upper bound for the missing actions separately. The best deviation found by a heuristic gives a lower bound on the possible gain. Certification requires an upper bound.

## 6. Check an equilibrium and a counterexample in the same game

Use the following payoff pairs in row-player, column-player order. Boolean `false` denotes the row player or the first action. Boolean `true` denotes the column player or the second action.

| Row / column | First action | Second action |
|---|---|---|
| First action | (3, 2) | (0, 0) |
| Second action | (0, 0) | (2, 3) |

Use row distribution (3/5, 2/5) and column distribution (2/5, 3/5) as the candidate. Against the column distribution, the row player's pure actions pay 3×2/5 and 2×3/5. Against the row distribution, the column player's pure actions pay 2×3/5 and 3×2/5. All four values are 6/5, so any unilateral mixture gives the same payoff.

If both players mix uniformly, each has a current expected payoff of 5/4. By always taking the first action, the row player gains 1/4 and reaches 3/2. This one deviation rules out an exact equilibrium.
Now set ε to 1/4. The row player's pure deviation payoffs are 3/2 and 1, and the column player's are 1 and 3/2. All are at most 5/4 + 1/4, so uniform play is a 1/4-Nash equilibrium. The earlier deviation attains that bound, so any smaller tolerance fails.

| Theorem to inspect | Conclusion |
|---|---|
| `some_equilibrium` | An equilibrium exists for the game |
| `binary_payoff` | For any 2×2 payoff table, the library's expectation expands into four terms |
| `candidate_payoff` | Each player's expected payoff for the candidate is 6/5 |
| `candidate_nash` | No unilateral mixed deviation improves a player's payoff for the candidate |
| `uniform_not_nash` | Uniform mixing fails the exact equilibrium condition |
| `uniform_quarter_nash` | Under the same uniform profile, every unilateral deviation gains at most 1/4 |

Prefix these theorem names with `OptSkill.`. This payoff matrix also appears in the [Python nash example](tools.md). Check the table first with simple rational arithmetic, then confirm that Lean uses the same table and distributions. This comparison checks the shared example. Automatic conversion between the programs and correctness of the Python implementation each require their own proof.

The same build checked the six theorems above and the three general theorems `payoff_bound_iff_pure`, `nash_iff_pure`, and `approx_iff_pure`. All nine depend only on `[propext, choice, Quot.sound]`. If you change the payoff table or candidate, rebuild that version and check the conclusions and axiom lists.

## 7. Apply the method to another problem

- For a 2×2 game, reuse `binary` and `binary_payoff`. Define the payoff table and candidate under new names, then update the theorem's values and assumptions. Include every nonzero off-diagonal payoff.
- For a larger game, declare `I` and `SS` as finite types and connect `g` to the original table or formula. For large instances, write lemmas bounding the payoff from each pure action. Expanding every profile can make the expressions prohibitively large.
- Give rational expressions the intended type, as in `(3/5 : ℝ)`. Dividing in the natural numbers before casting to reals produces a different value. If a candidate came from rounding floating-point results, check the rounded candidate again.
- For an ε-equilibrium, use `IsApproxNash` and report both the tolerance and the payoff units. Use a zero deviation tolerance when the task requires exact equilibrium.
- To prove existence of a pure equilibrium, inspect `Game.NashEquilibrium`. Pure equilibrium and uniqueness each require a proof of their own.

## 8. Diagnose failures and report the scope

| Symptom | Next step |
|---|---|
| `unknown module prefix 'GameTheory'` | Check the current folder's Lake configuration, toolchain, dependency downloads, and build completion. The top-level module is `GameTheory`, and a submodule is `Gametheory.Nash`. |
| `unknown identifier` | Check that you have the intended package. At the pinned commit, `ExistsNashEq` is a top-level declaration. |
| Domain or type-class errors | Check whether the action type varies by player, whether a finite enumeration and default value exist, and whether the probability weights are real numbers. |
| The expression looks right but the tactic fails | Establish the expected-payoff identity as a separate lemma and check one deviation at a time. Verify the deviating player index and the orientation of the payoff table. |
| The build runs out of resources | Check that the Mathlib cache is for the pinned version and reduce build concurrency. Preserve the lockfile and dependencies of any existing reference project. |

If the axiom list includes `sorryAx`, user-added assumptions, or a computational axiom the task disallows, report the dependency and what it affects. Read the output of `#print axioms` directly. See the [Lean checking procedure](lean.md) and the [official proof validation guide](https://lean-lang.org/doc/reference/latest/ValidatingProofs/).
Record the files and theorems checked, the assumptions, versions, and axiom list. Mark output from unexecuted code as **expected**. For background, see [Lyu and Li's paper](https://arxiv.org/abs/2607.05987) and the [upstream artifact validation procedure](https://github.com/math-xmum/Brouwer/blob/0733484a2d5abc562d22dadd403e8a9006730448/ARTIFACT.md).
