# Games with chance and hidden information

## Contents

- Use Section 1 to specify the sequence of rewards, chance events, and observations.
- Use Section 2 to compute expected values over a finite horizon.
- Use Section 3 to evaluate fixed policies and Markov processes.
- Use Section 4 to certify optimality and bound errors for discounted MDPs.
- Use Section 5 to solve discounted stochastic games.
- Use Section 6 to check the pitfalls of undiscounted problems.
- Use Section 7 to define information sets and belief states.
- Use Section 8 to choose between sequence form and CFR.
- Use Section 9 to check best responses and equilibrium error.

## 1. Specify how randomness works

Fill in the six items below. The same random event can call for different policies depending on when its outcome becomes public.

| Item | What to specify | Error if omitted |
|---|---|---|
| Order of events | The actual order of decisions, transitions, observations, and rewards | Acting on a result that is still hidden |
| Probabilities | The exact distribution or estimation method for each state and action | Modeling a die roll as an adversarial choice |
| Information | What each player can observe and remember | Giving a policy access to an opponent's cards |
| Horizon | H turns, random termination, or infinite play | Adding future rewards that the game never pays |
| Objective | Expected sum, discounted sum, success probability, or risk criterion | Treating a large mean as a guarantee in the worst case |
| Opponent | A fixed policy, a learning opponent, or a best response | Mistaking a weakness of one fixed opponent for a general strategic result |

For example, a guaranteed 3 points and a 50/50 chance of 0 or 8 points have expected values 3 and 4, respectively. Their worst-case rewards are 3 and 0. If the task requires a minimum probability of success, check that probability separately. Model risk constraints, variance, and worst-case loss according to their own definitions.

Check that probabilities are nonnegative and sum to 1. Count a terminal reward only once across the final transition and terminal state. Check whether the discount factor γ applies every step or every two turns.

## 2. A game ending after H turns

Suppose that when action a is chosen in state s, the mean immediate reward is r(s,a) and the probability of next state s′ is P(s′|s,a). If one person optimizes and observes every state, model this as a finite-horizon MDP.

1. Specify the terminal reward g(s) after H turns and set V₀(s)=g(s).
2. With t turns left, compute `Qₜ(s,a)=r(s,a)+γΣ P(s′|s,a)Vₜ₋₁(s′)` for each action.
3. Set Vₜ(s) to the maximum of Qₜ, or the minimum for a cost objective. Record the chosen action too.
4. The best action in a state can change with the time remaining. Include t in the policy.
5. In a two-player alternating perfect-information zero-sum game, maximize at your nodes, minimize at the opponent's nodes, and take a probability-weighted average at chance nodes. At simultaneous-move nodes, solve for the value of the payoff matrix.

**Prove the result by induction on the number of remaining turns.** Once the terminal reward is correct and all states after the current action have been evaluated exactly, their weighted sum gives the value of that action together with the immediate reward. Comparing every legal action gives the optimal current value.

**To skip some children of a chance node,** find the remaining probability mass m and lower and upper bounds l,u on the values of those children. If the weighted sum already computed is z, the full value lies in [z+ml,z+mu]. For a valid cutoff, show that no value in that interval changes the upstream choice. Ordinary alpha-beta limits alone do not justify pruning an incomplete weighted average.

**When truncating an infinite discounted problem to H turns,** if the absolute reward per step is at most R, the absolute value of the remainder is at most `R·γᴴ/(1−γ)`. For γ=1/2, R=1, and H=10, the bound is 1/512. Use this result for 0≤γ<1.

## 3. Fix a policy and evaluate it precisely

Choose a stationary Markov policy π with a fixed action distribution for each state. Marginalize over actions to build the mean reward rπ and the transition matrix Pπ. The cumulative discounted reward obeys `Vπ=rπ+γPπVπ`, so solve `(I−γPπ)Vπ=rπ`. If the policy depends on time or memory, augment the state with the required time or memory, or use an evaluation formula appropriate to the policy.

- With finitely many states and 0≤γ<1, the solution is unique. For small models with integer or rational inputs, check it by solving the linear system in exact fractions.
- Use a linear system solver directly. After solving, measure the error by substituting the result into the original equation.
- For an undiscounted evaluation until termination, use the transition submatrix Q over nonterminal states to write `(I−Q)V=r`. First verify that the policy terminates and that its expected sum is defined.
- Evaluate the contribution of recurrent states under the actual rewards. For example, cost can diverge in an infinite cycle that charges a cost every step.

**In a one-state example,** let action A earn 1 and return to the same state, and let B earn 4 and terminate. For γ=0.9, always using A gives V=1+0.9V, so V=10. The value of B is 4. In this example, checking that A is better than B in the one state establishes optimality.

To find the probability of success, set terminal success to 1 and terminal failure to 0, then average successor probabilities at intermediate states. For expected time to termination, set terminal values to 0 and use `1+mean successor time` at intermediate states. The two quantities use distinct reward formulas.

## 4. Exact optimality certificates for discounted MDPs

Verify finite state and action sets, bounded rewards, and 0≤γ<1. Define `T(V)(s)=maxₐ[r(s,a)+γΣP(s′|s,a)V(s′)]`. Applying T to two value functions reduces their distance in the maximum absolute norm by a factor of at most γ.

**Value iteration** replaces V by T(V) across all states. Specify whether the updates use the previous iterate or update values in place. For the error check below, recompute T(V) from the final V.

1. Compute the candidate value V and Q for all states and actions.
2. Compute the residual `ρ=maxₛ |T(V)(s)−V(s)|`.
3. The error relative to the optimal value V* satisfies `maxₛ|V*(s)−V(s)| ≤ ρ/(1−γ)`.
4. This follows by rearranging `error ≤ γ·error+ρ`. When γ is close to 1, a small residual can still allow a large value error.
5. Include rounding errors and linear system solver errors in an **upper bound** on ρ. Certifying exact zero requires more than the observed floating-point difference.

In the one-state example above, V=9 gives T(V)=9.1 and ρ=0.1, so the error bound is 1. The true optimum is 10 and the actual error is 1. A residual of 0.1 alone gives no guarantee that the value is within 0.1.

**To prove policy optimality directly,** evaluate Vπ for the candidate π exactly. For every state and every action, check `r(s,a)+γΣP(s′|s,a)Vπ(s′) ≤ Vπ(s)`. Actions chosen by π must satisfy equality. Then Vπ is a fixed point of T and π is optimal.

If an inequality is violated by ε, recompute the residual using the largest actual violation. To bound the policy loss, include any error in evaluating Vπ. Greedy actions for a candidate V need this separate optimality check.

**Policy iteration** alternates policy evaluation and action improvement. Keeping the existing action at a tie can reduce unnecessary switching. With approximate evaluation, check the final Bellman inequalities before stopping on an unchanged policy.

Review the model and iteration procedures in [MIT's lecture on Bellman equations](https://gradml.mit.edu/reinforcement/value_bellman/). The residual guarantee in this section can be verified directly from the contraction inequality above.

## 5. Two players with stochastic state transitions

Consider a zero-sum game in which both players observe the current state and simultaneously choose i,j in each state, giving reward r(s,i,j) and transition P(s′|s,i,j). Check finite state and action sets, bounded rewards, and 0≤γ<1. Giving a player different choices for distinct hidden states that the player cannot tell apart would violate the information constraint.

1. From candidate value V, build the matrix `Mₛ(i,j)=r(s,i,j)+γΣP(s′|s,i,j)V(s′)` at each state.
2. Compute the largest payoff the row player can guarantee in each matrix and use it as the new value T(V)(s).
3. This operator is also a contraction with factor γ, so the residual error check from the previous section applies.
4. If the matrix is solved approximately, record the gap between the lower and upper bounds at each state and include it in the error bound for T(V).
5. If the model includes only some states, include all states reachable through the relevant transitions or provide bounds on their omitted values.

**Both players' policies together with V form a certificate.** At every state, show that your mixture pₛ satisfies `mean reward+γ·mean successor V ≥ V(s)` against every opponent pure action. The opponent's mixture qₛ must satisfy the reverse inequality `≤ V(s)` against every one of your pure actions.

Discount these inequalities over time and add them so that the intermediate V terms cancel. With bounded V, the final term tends to 0. Your policy guarantees at least V and the opponent's policy guarantees at most V. This proves the game value and both policies' optimality against all opposing policies. See the finite stochastic game model in [Shapley's original paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC1063912/).

In general-sum stochastic games, choosing one Nash equilibrium per state and iterating in the same way requires a separate guarantee of convergence to a global equilibrium. Establish the relevant equilibrium concept and convergence theorem before making that claim.

## 6. Recheck termination and fixed points at γ=1

Without discounting, the residual bound with denominator 1−γ requires replacement. Finite-horizon play, certain termination, random termination, and infinite-horizon average rewards are distinct problems.

**Start with a counterexample involving a zero-cost loop.** At state s, either stay there or try once and terminate with success probability 1/2 and failure probability 1/2. If the objective is eventual success, the optimal value is 1/2. Yet every value at least 1/2 solves the Bellman equation `V(s)=max(V(s),1/2)`.

- Substituting V=1 satisfies the equation while leaving the guarantee of success unproved.
- At V=1/2, breaking the tie in favor of staying yields actual success probability 0. Choosing actions from a fixed point still requires reachability and termination checks.
- For reachability probabilities, examine the least fixed point obtained from the boundary conditions, policies that guarantee termination, and nonterminating closed sets. If upper-bound iteration stalls, an algorithm that handles end components may be required.

For a stochastic shortest-path problem, first check the termination properties and cost conditions of admissible policies. State whether there is at least one good terminating policy and how the cost of a nonterminating policy is defined. Prove that deleting zero-cost cycles preserves the objective and optimal policies before using that reduction.

For average reward, long-run visitation frequencies matter more than the outcomes of the first few turns. Check recurrent classes, stationary distributions, and dependence on the initial state. An optimal policy for a small discount factor γ requires a separate average-reward optimality check.

## 7. Enforce the constraints on hidden information

Place two histories in the same **information set** if a player cannot distinguish them even when remembering all their own actions and public and private observations. The available moves and the choice distribution must agree throughout each information set.

**To test for information leakage,** hold your observation history fixed and change only hidden cards or random draws. A change in the policy distribution reveals that it used information outside the observation history. Legitimate inference can update the probability of hidden information in response to an observed signal.

When guessing a fair coin toss whose outcome is hidden, the best success probability is 1/2. Choosing the best move separately for each hidden outcome and then averaging yields 1. Distinguish the `maximum expected value of a decision made before observing` from the `average of maxima after full observation`.

A **belief state** b(s) is the conditional probability of the hidden state given the observations so far. A POMDP can model one decision-maker or a game with a fixed, known opponent policy.

1. After taking action a and receiving observation o, update by `b′(s′) ∝ O(o|s′,a)ΣₛP(s′|s,a)b(s)`.
2. Normalize by the sum over all s′. If the sum is 0, check whether the observation is impossible under the model or the model is wrong.
3. Base the subsequent policy on the belief and relevant observation history. The true hidden state remains unavailable.
4. For a symmetric binary signal that matches each true state with probability 0.8 and a 50/50 prior, the posterior probability that the signal matches the state is 0.8. In a game paying 1 point for a correct guess with signal cost 0.1, the net expected value is 0.7. An asymmetric signal with only 0.8 overall accuracy requires a fresh Bayesian calculation from the state-conditional observation probabilities.

When an adapting opponent has private information, modeling the entire game as a fully observable MDP from one player's belief alone can omit relevant information. Model the opponent's strategy and the signals it conveys.

## 8. Sequence form for small games and CFR for large games

### Solve a small game tree exactly

Consider sequence form for a finite two-player zero-sum game with **perfect recall**, meaning that players remember their own past actions and observations. Enumerating every contingent plan can cause the strategy count to grow rapidly.

- Use variables for the realization weight of each sequence of a player's actions. The empty sequence has weight 1.
- At each information set, require the sum of the weights of its action extensions to equal the player's own sequence weight just before that set.
- Use only the player's own probabilities in their flow constraints. Chance and opponent reach probabilities enter the payoff calculation separately.
- When using [PyGambit's LP solver](https://gambitproject.readthedocs.io/en/stable/api/pygambit.nash.lp_solve.html), check that the game is constant-sum and that its information sets have perfect recall. Once you have a numerical candidate, recheck information constraints and payoff gaps.

### Improve a large tree iteratively

Counterfactual regret minimization (CFR) accumulates the gain you would have earned by choosing a different action at each information set. The basic guarantee applies to the **average policy** in finite two-player zero-sum games with perfect recall.

1. For each information set I and action a, initialize cumulative regret R(I,a)=0 and prepare an accumulator for the average policy.
2. Set the action probabilities proportional to positive R values. If none is positive, use a uniform distribution.
3. Evaluate the full tree or a valid sample under the current strategy. Compute the difference between choosing action a alone and using the current mixture.
4. Weight this regret difference by the opponent and chance reach probabilities of I. The basic CFR regret update excludes the player's own reach probability.
5. Weight the average strategy by the player's own reach probability. That is, `average(I,a)=Σₜ πᵢᵗ(I)σᵢᵗ(I,a) / Σₜ πᵢᵗ(I)`. If the denominator is 0, specify a valid action distribution for that information set separately.
6. After updating both players, periodically compute best responses to the average policies. An apparently stable strategy on the last iteration provides insufficient evidence on its own.

If the action values are 2 and 0 and the current mixture gives each action probability 1/2, the current value is 1. With opponent and chance reach probability 1/4, the regret increments are 1/4 and −1/4. The next choice concentrates on the first action, which has positive regret. For how this calculation combines with other information sets in the tree, consult the average-strategy definition in the [original CFR paper](https://papers.neurips.cc/paper_files/paper/2007/file/08d98638c6fcd194a4b1e6992063e944-Paper.pdf).

MCCFR reduces the cost of traversing the full tree. Account for sampling probabilities, importance weighting, and the requirement that all relevant paths have positive probability. Report sample-mean variance and convergence error. For CFR+, use a validated implementation of regret truncation and weighted averaging with a compatible update. See the [original MCCFR paper](https://proceedings.neurips.cc/paper/2009/hash/00411460f7c92d2124a67ea0f4cb5f85-Abstract.html).

## 9. Check what counts as a best response

A best response chooses the best of all strategies available to a player with the opponent strategy fixed. A player must act consistently across states in the same information set. Combine each action's value over the relevant states in that set before choosing a single move or distribution.

- A player's Nash deviation gain is the largest gain from a unilateral change in strategy. NashConv sums those gains. A value of 0 establishes a Nash equilibrium for the modeled information and strategy constraints.
- [OpenSpiel's exploitability measure](https://github.com/google-deepmind/open_spiel/blob/master/open_spiel/python/algorithms/exploitability.py) uses half of NashConv for sequential two-player constant-sum games. Validate the input policies against the game's information constraints before passing them to the function.
- An approximate best response demonstrates the gain of the deviation found. A failed search does not upper-bound the gains of stronger responses. Guaranteeing the equilibrium error requires an exact best response or an upper bound on the best available deviation.
- An equilibrium in a game with aggregated states or actions applies to that abstraction. Check that the abstraction preserves perfect recall and payoffs, and evaluate against the larger response set in the original game too.
- For continuously changing learning opponents, first specify what the fixed-policy evaluation measures. Record games against fixed versions separately from self-play results during training.
