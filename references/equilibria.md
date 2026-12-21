# Computing equilibria for simultaneous play, commitment, and cooperation

## Contents

- Use Section 1 to identify the result you need.
- Use Section 2 to certify the value of a two-player zero-sum game.
- Use Section 3 to check a general-sum Nash equilibrium and its approximation error.
- Use Section 4 to check credible responses in sequential games.
- Use Section 5 to distinguish CE and CCE and understand what learning guarantees.
- Use Section 6 for Stackelberg problems in which one player commits first.
- Use Section 7 to compute long-term incentives in repeated games.
- Use Section 8 to improve strategies by expanding the opponent pool.
- Use Section 9 for multiplayer cooperation and allocation problems.
- Use the checks in Section 10 to determine what claims to report.

## 1. Define what a good strategy means

| Question | What to compute | Evidence to provide |
|---|---|---|
| What payoff can I guarantee against the worst opponent? | The maximin value of a two-player zero-sum game | My lower-bound strategy and the opponent's upper-bound strategy |
| Can anyone profit by deviating unilaterally? | Nash equilibrium | The gain from every unilateral deviation |
| Is the continuation rational in every situation? | Subgame-perfect equilibrium | Responses in all subgames, including those off the equilibrium path |
| Will players follow recommendations drawn from a public distribution? | Correlated equilibrium (CE) or coarse correlated equilibrium (CCE) | Deviation constraints before or after receiving the recommendation, as applicable |
| Do I commit to a distribution first and let the opponent respond? | A Stackelberg solution | The opponent's best response and the tie-breaking rule |
| How do several people divide their joint gains? | The core, Shapley value, or another solution concept | Coalition values and allocation constraints |
| How well do I do against a particular bot? | A best response to that opponent or measured performance | The opponent version and evaluation scope |

When payoffs come as tables, write each player's table separately. Two points for one player can represent a different unit from two points for another. Mixed strategies compare expected utility. If given only a ranking, obtain a justified utility scale before doing arithmetic with it.

Check every action and constraint in the game. A strategy can be a single move or a plan covering all possible histories. Solving with a subset of the available actions gives a solution for that restricted set.

## 2. Match lower and upper bounds in two-player zero-sum games

Let Aᵢⱼ be the row player's payoff, which the opponent minimizes. If the payoffs always sum to the same constant K, the row player's payoff alone suffices. Verify that the sum is constant at every entry. Similar average totals are insufficient.

1. Find the minimum of each row, then take their maximum L.
2. Find the maximum of each column, then take their minimum U.
3. If L=U, the corresponding row and column are optimal pure strategies. If L<U, check whether the players may randomize.
4. If randomization is permitted, use variables pᵢ≥0, Σpᵢ=1, and a value v. Maximize v subject to ΣᵢpᵢAᵢⱼ≥v for every column j.
5. For the column player, use probabilities qⱼ≥0, Σqⱼ=1. Minimize w subject to ΣⱼAᵢⱼqⱼ≤w for every row i.

**Work through an example by hand** using A=[[2,−1],[−3,4]]. If p is the probability of choosing the first row, the payoffs against the two columns are 5p−3 and 4−5p. Equating the two gives p=7/10 and a guaranteed payoff of 1/2. If the column player chooses the first column with probability q=1/2, neither row earns more than 1/2.

Enter p=(7/10,3/10) and q=(1/2,1/2) in matrix mode from [Verification tools](tools.md). Check that the probabilities sum to 1, that they are nonnegative, and that the inequalities hold for **every original row and column**. If rows or columns were removed, verify the final result against the original table.

The worst expected payoff under your policy is `L=minⱼ(pᵀA)ⱼ`, and the largest payoff allowed by the opponent's policy is `U=maxᵢ(Aq)ᵢ`. The game value lies between L and U inclusive. If L=U, the strategies are exactly optimal. If a gap remains, record it. The payoff pᵀAq when a single pair of policies meets is insufficient to establish optimality.

For rational inputs, verify the candidate probabilities in exact fractions. For real-valued inputs, distinguish the measurement precision of the model from numerical error. If you report probabilities rounded to a few decimal places, recalculate the guaranteed payoffs from the output values.

**Check whether moves are simultaneous or an opponent can respond after observing a move.** For [[1,−1],[−1,1]], simultaneous mixed play has value 0. An opponent who observes the actual row before choosing a column can always impose a payoff of −1. Knowing the distribution and seeing this particular random draw also give the opponent different information.

## 3. Check every player's deviation in general-sum games

Use A for row payoffs and B for column payoffs. Given candidate distributions p,q, check them as follows.

1. Compute the current expected payoffs u=pᵀAq and w=pᵀBq.
2. For every row i, compute `(Aq)ᵢ`, the row player's payoff from switching unilaterally to i.
3. For every column j, compute `(pᵀB)ⱼ`, the column player's payoff from switching unilaterally to j.
4. Compute the maximum gains Δ_row=maxᵢ(Aq)ᵢ−u and Δ_column=maxⱼ(pᵀB)ⱼ−w. The profile is a Nash equilibrium if both are 0.
5. Every action played with positive probability must earn the player's best available payoff. Each zero-probability action must earn at most that payoff.

With the opponent's distribution fixed, the payoff from your mixed strategy is a weighted average of the pure-action payoffs. Checking all pure actions therefore also checks deviations to arbitrary mixtures. With three or more players, fix all other players' **independent** mixtures and check each of the current player's pure actions.

In Lean, apply this weighted-average argument with `OptSkill.nash_iff_pure` from the [game theory example](lean-games.md). The theorem `ExistsNashEq G` establishes existence. Checking deviations for a specified distribution requires a separate argument. First verify that the strategies, payoffs, and observations agree with the original game.

**To find a mixed candidate in a 2×2 game,** solve for q by making the row player indifferent between the two actions, and solve for p by making the column player indifferent. Verify that the solution lies in [0,1] and check for pure equilibria too. A 50/50 split requires its own justification.

**When enumerating supports,** choose the actions with positive probability and solve the equations that equalize their payoffs. Check the deviation inequalities for actions outside the support too. In degenerate games, the players can have supports of different sizes or a continuum of equilibria. Cover supports of different sizes before claiming a complete enumeration.

Consult the [PyGambit algorithm documentation](https://gambitproject.readthedocs.io/en/stable/algorithms.html). The `enummixed` tool handles extreme points of the equilibrium set. A single Lemke–Howson path comes with no guarantee of enumerating all equilibria. Specify whether the result is one equilibrium, all extreme points, or the entire equilibrium set.

**For an ε-Nash equilibrium,** check that each player's maximum deviation gain is at most ε. State whether the criterion is NashConv, which sums the gains, or the maximum over players. Multiplying payoffs by 100 also multiplies the absolute error by 100. Interpret a value such as ε=10⁻⁶ in its payoff units.

**Check total welfare separately.** With prisoner's dilemma payoffs (C,C)=(3,3), (D,C)=(5,0), (C,D)=(0,5), and (D,D)=(1,1), the Nash equilibrium is (D,D). The total payoff at (C,C) is 6, and each player has an incentive to switch unilaterally to D. A claim of equilibrium requires the deviation check even when total welfare is high.

### Eliminating actions

An action is strictly dominated if another action always does better against every combination of opponents' actions. A strictly dominated action receives zero probability in every Nash equilibrium. An LP can also test whether a mixture of several actions dominates a single action.

A **weakly dominating** action earns at least as much against all opponent actions and strictly more against some. Iterated deletion of weakly dominated actions can remove equilibria or produce order-dependent results. Retain these actions when completeness in the original game matters, unless the deletion is justified. Record why actions were removed and check deviations after lifting the candidate to the original action sets.

## 4. Sequential games and off-path situations

For a finite perfect-information tree, work backward from the terminal nodes and choose actions that maximize the current player's payoff. Two children that tie for one player can give different payoffs to an earlier player. Choosing one tied action can leave other equilibria unreported.

A subgame-perfect equilibrium requires equilibrium play in **every subgame**, including those off the path of play. If a player threatens costly retaliation, check whether following through is in that player's interest when the situation arises.

Cutting through an information set can reveal distinctions that a player cannot observe. Check that any proposed subgame contains whole information sets. If a sequential equilibrium or perfect Bayesian equilibrium is required, state the beliefs and rationality conditions at off-path information sets. Basic backward induction alone leaves those conditions unchecked.

## 5. CE and CCE with recommendations

In a mixed Nash equilibrium, the players randomize independently. In CE and CCE, their actions can be recommended from a joint distribution μ(a₁,…,aₙ). Check that the rules permit this recommendation device.

A **correlated equilibrium (CE)** requires that switching to another action after seeing one's own recommendation gives no gain. For player i, check the following for every recommended action aᵢ and alternative bᵢ.

`Σₐ₋ᵢ μ(aᵢ,a₋ᵢ)[uᵢ(aᵢ,a₋ᵢ)−uᵢ(bᵢ,a₋ᵢ)] ≥ 0`

This inequality already includes the probability of recommendation aᵢ as a factor. For a recommendation with probability 0, it reduces to 0≥0. For a positive-probability recommendation, the equivalent conditional form follows by division.

A **coarse correlated equilibrium (CCE)** requires that committing to a fixed action bᵢ before seeing the recommendation gives no gain. Check the following for every i,bᵢ.

`Σₐ μ(a)[uᵢ(a)−uᵢ(bᵢ,a₋ᵢ)] ≥ 0`

For an explicitly specified finite game, both sets of conditions are linear inequalities in μ. Add μ≥0 and Σμ=1 and solve an LP. If the original task permits it, add an objective such as maximizing total payoff or maximizing a specified player's minimum payoff.

**For a small example,** suppose (A,A) pays (2,1), (B,B) pays (1,2), and the other profiles pay (0,0). Recommending the two matched action profiles with equal probability gives a CE in which each player earns 1.5. Deviating from a recommendation yields 0.

Each marginal distribution is 50/50. Sampling independently from those marginals gives each player 0.75. The row player can earn 1 by committing to A, and the column player can earn 1 by committing to B, so that independent profile fails the Nash deviation check. Replacing a joint distribution with a product of marginals discards the correlation.

**Interpret learning results according to their guarantees.** In a general-sum game, low external regret for every player makes the empirical joint distribution of play close to a CCE. Internal or swap regret, which allows action-dependent substitutions, is linked to CE. Claims about the last strategy profile or convergence of the independent product of average strategies to Nash equilibrium need separate evidence. See the [MIT lectures on learning and equilibrium](https://www.mit.edu/~6.7980/learning_intro.html) and the [original Hart and Mas-Colell paper](https://math.huji.ac.il/~hart/papers/adapt.pdf).

## 6. Committing to a distribution first

In a Stackelberg problem, the follower observes the leader's commitment and chooses a response maximizing the follower's own payoff. Specify whether the follower sees the committed **distribution** or also the action drawn from it this time. Check what rule or mechanism makes the commitment binding.

1. Use the leader's distribution p as a variable.
2. Choose one candidate best response j for the follower.
3. Add linear inequalities requiring j's expected payoff to be at least as high as that of every other follower action.
4. Maximize the leader's payoff under those constraints. Compare the result over every candidate j.
5. Check whether ties are resolved in the leader's favor (strong or optimistic) or against the leader (weak or pessimistic). Adverse ties require checking the other tied responses in addition to the chosen candidate.

**Check an example where a maximum may fail to exist.** The leader chooses A or B and the follower chooses L or R. The payoff pairs are (A,L)=(0,1), (A,R)=(0,0), (B,L)=(1,0), and (B,R)=(0,1). Let p be the probability that the leader chooses A.

- The follower earns p from L and 1−p from R. L is the unique best response for p>1/2, and R is the unique best response for p<1/2.
- The leader earns 1−p against L and 0 against R.
- Under favorable tie-breaking, the leader gets L at p=1/2 and attains 1/2.
- Under adverse tie-breaking, the leader gets R at p=1/2 and earns 0. By choosing p slightly larger than 1/2 the leader can get arbitrarily close to 1/2. The supremum is 1/2 and it is unattained.

Check the model and response concept in the original paper [Leadership games with convex strategy sets](https://www.sciencedirect.com/science/article/pii/S0899825609002322). Observation errors, bounded rationality, and multiple followers each bring additional assumptions.

## 7. Incentives against a recurring opponent

Specify the number of rounds, the continuation probability or discount factor δ, the past actions that become public, and the payoff aggregation rule. Distinguish a stochastic game that can return to a state from a model that repeats the same stage game.

Suppose the prisoner's dilemma above is repeated indefinitely and all actions are observed accurately. Check a grim trigger strategy that cooperates until a defection is observed, then plays D forever.

- Continued cooperation earns `3/(1−δ)`.
- Defecting just now and then receiving punishment earns `5+δ/(1−δ)`.
- Cooperation is rational if `3/(1−δ) ≥ 5+δ/(1−δ)`, so δ≥1/2.
- In the punishment phase, (D,D) is a Nash equilibrium of the stage game. The players therefore still have an incentive to carry out the punishment after a defection.

If the finite number of rounds is known and the stage game has a unique Nash equilibrium, check the backward argument from the last round. In the example above, D is chosen in the final round and the incentive to cooperate unravels in earlier rounds. Games with multiple stage equilibria or additional rewards need their own analysis.

With noisy observations, a single mistake can be mistaken for defection and trigger permanent retaliation. Define cooperation, warning, and punishment modes in a finite-state policy, and recompute the expected values using transition probabilities. A high long-run tournament score alone leaves the equilibrium conditions at individual histories unverified.

## 8. Expand the strategy pool with repeated best responses

If the strategy space is too large, consider double oracle or policy-space response oracles (PSRO), starting with a small set. Track the restricted game built by the algorithm and the original game separately.

Use the stopping condition below, matching upper and lower bounds on a single game value, for two-player zero-sum or constant-sum games. In general-sum or multiplayer PSRO, check each player's maximum deviation gain in the original game separately. If the measured payoff table has estimation error, include it in the bounds.

1. Fix several strategies for each player and cross-play them to build a payoff table.
2. Find the equilibrium or the requested meta-strategy for that table. Picking only the bot with the highest average win rate can hide cyclic matchups.
3. Search the original game for a new best response to each mixture. When found, add it to the pool and solve the expanded game.
4. If exact best responses are available, compute your guaranteed lower bound and the upper bound allowed by the opponent in the original game. Stop when the bounds meet.
5. If the response search is approximate, a gain demonstrates that a profitable deviation exists. Failing to find a gain leaves other deviations unresolved. Without an independent upper bound, report the gap in the restricted pool and the experimental results.

In a matching pennies game with matrix [[1,−1],[−1,1]], keeping just the first action for each player gives the restricted game value 1. In the original game, the column player can add the second column and reduce the fixed row strategy's payoff to −1. A zero gap in the restricted pool only certifies its equilibrium.

## 9. Cooperation and allocation among three or more players

With at least three players, check whether a zero-sum model with the rest of the players acting together as opponents fits the problem. Players who each pursue their own payoffs and players who explicitly cooperate as a team have different incentives. Specify whether teammates can share information or coordinate their random choices ahead of time.

Consider a cooperative game if coalition S can obtain a specified gain v(S) on its own, and utility can be freely transferred. Set v(∅)=0 and identify the set N of all players.

**To compute the core,** check that allocation x sums to v(N) and that Σᵢ∈S xᵢ≥v(S) holds for every coalition S. Then no coalition can earn more by breaking away. An equal split still needs to pass these constraints.

For three players, suppose singleton coalitions are worth 0, each pair is worth 1, and the grand coalition is worth 1. The core is empty. Summing the three pair constraints requires twice the total allocation to be at least 3. The total allocation is 1, so twice that is only 2. Distinguish genuine infeasibility from a computational error.

The **Shapley value** averages each player's marginal gain from joining over all orders in which players can join. Use `Σₛ⊆N\{i} |S|!(n−|S|−1)!/n! · [v(S∪{i})−v(S)]` for an exact calculation. For small n, sum over subsets. For large n, report estimation error if using sampled permutations.

Check the assumptions about the characteristic function and transferable utility in [Shapley's original paper](https://www.rand.org/pubs/papers/P295.html).

For two players with v({1})=2, v({2})=1, and v({1,2})=5, the first player's marginal contribution is 2 or 4 depending on joining order, averaging 3. The second player's is 1 or 3, averaging 2. The allocation sums to 5. In another game, test core membership separately. Check fairness and stability against deviations independently.

If money or points cannot be transferred, a single coalition value can be insufficient. When bargaining, auctions, or mechanism design are involved, formulate participation, truthful reporting, budget, and individual rationality conditions to fit the problem.

## 10. Final checks

- Verify that the policy uses only the information and randomization allowed by the actual rules. Check whether the players randomize independently or receive joint recommendations.
- Recompute payoffs in their original units. Make clear whether you computed optimality, deviation gain, or average win rate.
- Separate the procedure for finding a candidate from the procedure for validating it. Use deviation inequalities over the full original action sets to verify the solver's result.
- Report exact fraction checks or numerical evidence with a stated tolerance. Rounded outputs, model reductions, approximate best responses, and unknown opponents all affect the scope of a guarantee.
