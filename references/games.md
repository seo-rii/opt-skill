# Solving deterministic games exactly

## Contents

- Use Section 1 to specify the rules and objective.
- Use Section 2 to find the outcome and a move in a terminating game.
- Use Section 3 for misère play.
- Use Section 4 for cycles and draws.
- Use Section 5 to compute Grundy numbers and sums of games.
- Use Section 6 to check the conditions for periodicity, symmetry, and strategy stealing.
- Use Section 7 for partizan games and scoring games.
- Use Section 8 to reduce search while preserving correctness.
- Use Section 9 to test proposed reductions with counterexamples.

For randomness, hidden information, and expected rewards from recurring states, see [Stochastic games and imperfect information](stochastic-games.md). For simultaneous moves and general-sum equilibria, see [Computing equilibria](equilibria.md). Use the rule checklist below for those games as well.

## 1. Specify the rules in six lines

1. **State.** Include the board, player to move, remaining turns, shared resources, reusable rights, and any history needed to detect repetition. If identical states allow different next moves or produce different rewards, the state representation is missing information.
2. **Move.** State what a player can choose and what changes. Account for extra turns, passes, forced moves, simultaneous choices, and moves that affect several boards at once.
3. **Ending.** Check whether the winner is the player with no legal move, the last player to move, or the first to reach a goal. Check inputs that start in a terminal state separately.
4. **Information.** Distinguish the referee's full state from the player's observations. Specify when the result of each random choice becomes visible.
5. **Preferences.** State what the players compare, such as the ordering of wins, draws, and losses, the number of moves to a win, the final score, or the overall score difference.
6. **Opponent.** Check whether the opponent responds optimally or follows a fixed bot policy. With three or more players, specify each player's payoff and any alliances.

| Clue | Method | Condition to check first |
|---|---|---|
| Two players alternate and play always ends | Work backward with win/loss analysis or minimax | A quantity that decreases on every move |
| A state can recur | Retrograde outcome analysis | How the rules score infinite play and repetition |
| Each move affects one independent board | XOR of Grundy numbers | Impartial play, normal play, and independence |
| Legal moves differ by player | Search with the turn in the state, using combinatorial game algebra if needed | Whose perspective the value uses |
| Few states but potentially long play | State graph and repetition rules | Whether the state includes enough history |
| The search is too deep to reach every terminal state | Alpha-beta, iterative deepening, and an evaluation function | Where the values become estimates |

## 2. Win/loss tables for terminating games

If turns always alternate and draws are impossible, write W when the player to move can win and L when that player loses under optimal play. Find a nonnegative integer that always decreases, such as the number of stones, empty squares, or remaining turns.

1. Under the rule that having no move loses, label states with no successors L.
2. If any successor is L, label the current state W and record the move to it.
3. If every successor is W, label the current state L.
4. Store each result to avoid solving the same state repeatedly. Compute smaller states first or prove the order of termination before making recursive calls.
5. At W, use the recorded move to hand the opponent an L state. At L, inducing a mistake can be a separate objective. Report the result against optimal play as a loss.

If a player can take one or two stones and taking the last stone wins, the outcomes from 0 through 7 stones are L,W,W,L,W,W,L,W. From a multiple of 3, both available moves lead to W. From any other size, a move leads to a multiple of 3.

**Verify the outcome and the optimal move together.** Check that the reported move is legal and actually gives the opponent an L state. When several moves work, apply the requested tie-breaking rule.

**If termination is hard to prove,** check whether the recurrence can revisit the current state. For example, unlimited passes create edges that leave the stone count unchanged. Naive memoized recursion can then revisit an unfinished value.

## 3. Misère play, where the last move loses

If the player with no legal move wins, label empty states W and use the same win/loss recurrence for the other states. Follow any separate rule for an initially empty state.

Apply the following rule to **misère Nim**, where two players alternate and remove a positive number of stones from just one heap per move.

- If all nonempty heaps have size 1, an odd number of heaps is L. With one heap, you take the last stone and lose. With two heaps, the opponent takes the last stone.
- If at least one heap has size 2 or more, the position is L exactly when the XOR of all heap sizes is 0.
- When exactly one large heap remains, reduce it to 0 or 1 so the opponent faces an odd number of heaps of size 1.
- When there are at least two large heaps, find a move that sets the XOR to 0 as in normal-play Nim. Check the special transition to a position with only heaps of size 1 as well.

Other sums of misère games require their own analysis. Changing the terminal rule invalidates a direct XOR of normal-play Grundy numbers as a test for the outcome. Solve small sums directly. Consider the specialized theory of misère quotients if you need to handle every subgame in the same family. Check the scope of the result in [Siegel's third lecture](https://library.slmath.org/books/Book70/files/1006.pdf#page=13).

## 4. Resolve cycles with retrograde analysis

This method assumes a finite state space, fixed terminal outcomes, alternating turns, draws for infinite play, and both players preferring W>D>L. If the rules end the game after a certain number of repetitions of a position, include the count in the state.

1. Build the list of successors and the list of incoming edges for each state.
2. Enqueue the terminal W and L states. For each unresolved state, keep a count of its unprocessed successors.
3. When you dequeue an L state, label any unresolved predecessor that can reach it W.
4. When you dequeue a W state, decrement the remaining count of each predecessor. If every successor has been resolved as W, label the predecessor L.
5. Enqueue each state when it is resolved and repeat. States that remain unresolved are D.
6. At W, record a move to L. At D, record a move to D. Distinguish avoiding defeat from forcing a win.

Suppose A has moves to itself and to a blocked B, and having no legal move loses. Then A is W. Encountering A again during DFS is insufficient evidence for a draw, since a cycle can have a winning exit.

The `solve_graph` function in [exact.py](../scripts/exact.py) implements these assumptions. Supply all successors. Either count duplicate edges consistently in the reverse lists and counters or remove them from both. Time and space are proportional to the sum of the numbers of vertices and edges.

**If you need a certificate that play ends even when the opponent delays,** give a rank that decreases on the selected move in each W state and on every successor in each L state. Checking just the outcome equations can incorrectly accept an infinite cycle with alternating W and L labels. The order of resolution in retrograde analysis can supply a decreasing rank.

**If you also need the fastest winning move,** first resolve the outcomes and then compute distances. At W, add 1 to the smallest distance among L children. At L, add 1 to the largest distance among W children, assuming the opponent delays as long as possible. Check that simple FIFO processing gives the required distance order, or compute ranks separately.

Extra turns, reaching specific goals, and scoring at regular intervals call for an objective that accounts for the turn and accumulated reward. The alternating W/L convention above assumes a turn change on every move.

## 5. Grundy numbers and sums of independent games

Use this method for games with no chance or hidden information, identical moves available to both players from the same position, alternating turns, guaranteed termination, and a loss for the player with no move. Identical legal moves for both players make these impartial games.

1. Assign Grundy number 0 to a terminal state.
2. Collect the successor Grundy numbers and find their mex, the smallest missing nonnegative integer. The mex of {0,1,3} is 2.
3. Every successor value differs from the current value. Every nonnegative integer smaller than the mex occurs in the successor list.
4. A current value of 0 is L and a positive value is W. A winning move leads to a successor with Grundy number 0.

XOR the component Grundy numbers if each move affects one component, the legal moves of each component are independent of the others, and play ends when every component runs out of moves. Shared coupons, a global turn limit, or moves that affect two boards at once require first solving the joint state.

**Recover a move from the XOR.** Let X be the total XOR. If X≠0, find a component whose Grundy number g has a 1 at the highest set bit of X. The target `g XOR X` is less than g, so by the definition of mex some move reaches that target. After the move, the total XOR is 0.

**When a row splits,** first XOR the values of the two remaining rows for each move, then take the mex over those results. Examine every possible split. Keeping only the larger value or only the win/loss status of each piece loses information needed to compute the outcome of the sum.

The smallest counterexample to independence has two boards with one stone each. If a move affects only one board, 1 XOR 1=0, so the first player loses. Allowing a move that takes both stones makes it an immediate win for the first player.

**To reduce the work,** use the fact that mex is at most d when there are d possible successors. An array of d+1 markers is enough. If you reuse the array across states, use visit numbers and check their range. For large sequences, compare all computed values and the reconstructed winning moves with a reference solver.

## 6. Prove periodicity, symmetry, and strategy stealing

**If you find periodicity in a subtraction game,** state what determines the next value. When the amounts you can subtract form a fixed set of positive integers with maximum k, the preceding k values determine the next value once the sequence is long enough.

1. Check that the same block of k values occurs twice, p positions apart. The same transition rule must apply to both occurrences.
2. Use the recurrence to show that the next value is equal in the two positions, then use induction as the blocks move one position at a time.
3. If parity or turn count affects the legal moves, include it in the block. To prove periodicity of the Grundy sequence, check Grundy values themselves.

**Periodicity in splitting games** may depend on distant values. For finite octal rules, see [Theorem 2.4 of Guy and Smith](https://library.slmath.org/books/Book70/files/1006.pdf#page=12). With last nonzero rule position k, starting index a>0, and period p>0, it suffices to check `g(n)=g(n+p)` for every n such that `a ≤ n < 2a+p+k`. First show that the rules have the form required by the theorem.

In Kayles, a move removes one pin or two adjacent pins from a row. With k=2, a=71, and p=12, compare each value from 71 through 155 with the value 12 positions later, computing through 167. Reproduce this with `verify_kayles()`. Even if a long prefix looks periodic, report only the observed range until you have checked the required interval or supplied another induction argument.

**For symmetry reduction,** check that the transformation preserves legal moves, transitions, turns, goals, observations, and rewards. For example, an exit available only in the original orientation makes the rotated board a different state. Store the map between the representative and original states and use its inverse to recover the recommended move.

**For a mirroring strategy,** show that after every opponent move a corresponding legal reply remains, that the reply restores symmetry, and that the moves do not interfere. The strategy can fail if a single center square remains or a move touches both regions.

**Consider strategy stealing** to show that the first player can avoid losing. Explain why the first player's extra piece or choice is harmless and how to adapt the assumed second-player strategy if it calls for a square the first player already used. When draws are possible, ruling out a loss still allows a draw. An existence proof leaves the actual winning move to be computed.

## 7. Partizan games and scoring games

When legal moves differ by player, put the turn in the state and generate each player's own moves. To analyze a sum, use more than the information that the second player wins each component independently.

In Domineering, suppose Left places vertical dominoes and Right places horizontal ones. Right wins a 1×2 board regardless of who moves first. Left wins a 2×1 board. In the independent sum of these two boards, the first player loses. For systematic treatment of these sums, see the partizan game algebra and ordering in [CGSuite](https://github.com/aaron-siegel/cgsuite). Compare the game values using that ordering. Ordinary real-number comparison and Nim XOR do not generally apply.

In scoring games, evaluate everything from the viewpoint of the player whose reward was chosen at the start. Maximize the value of successors on that player's turn and minimize it on the opponent's turn. If each move gives an immediate reward, add it once and check for overlap with the final score.

On an extra turn, the same maximizing player keeps choosing the maximum. The usual negamax sign flip at each move assumes that the turn changes and the game is zero-sum.

In a finite perfect-information general-sum tree with three or more players, propagate the payoff vector of each leaf and choose the child maximizing the current player's component at each node. Tied options can affect choices earlier in the tree by giving other players different payoffs. Fix the required tie-breaking rule or retain all possible outcomes. Model the other players as an alliance against you only when the rules support that assumption.

## 8. Reduce search while preserving correctness

### Alpha-beta and move ordering

1. Pass along the current lower bound α for the maximizing player and the current upper bound β for the minimizing player.
2. At a max node, raise α with the value found. At a min node, lower β. When α ≥ β, searching the remaining moves cannot improve the choice at an ancestor.
3. Order moves so promising ones come first. Changing the order alone preserves the result of a complete minimax search. A pruned move can still tie the best move. If you need every optimal move, check each root move again with a sufficiently thorough search.
4. Start at depth 1 and increase the limit, trying good moves from the previous depth first. If time expires, return the result of the last completed depth. Secure at least one legal move before searching.

Distinguish exact minimax pruning in [Knuth and Moore's original paper](https://webdocs.cs.ualberta.ca/~mmueller/courses/657-Fall2025/readings/1975-AIJ-Knuth-Moore-alphabeta.pdf) from move selection based on an evaluation function.

### Store exact values and bounds separately in the transposition table

- Include the full rule-relevant state, turn, repetition history, and remaining turns in the key. Store the search depth, evaluation criteria, entry type (exact value, lower bound, or upper bound), and a good move along with the value.
- When solving an exact depth-limited problem, reuse entries directly only at the same remaining depth and under the same evaluation conditions. A deeper result is not necessarily an upper or lower bound on a shallower evaluation. Mark the value of a game solved through the end separately.
- Record the actual starting window used for this search as α₀, β₀. A conservative rule is to store a return value v≤α₀ as an upper bound, v≥β₀ as a lower bound, and a completed value inside the window as exact. Check for consistency when combining the result with existing bounds.
- A stored lower bound L≥β or upper bound U≤α permits a cutoff in that direction. Otherwise, tighten the search window and continue. If L=U, the value is exact.
- For proofs, compare the actual states when hashes match. If scores depend on distance to a win, adjust consistently for the depth from the root. Cache canceled searches only with a value type they justify.

### Threat search and pruning

Check immediate wins and moves that block the opponent's immediate win first. Before removing every other move, show that each excluded move really loses or cannot exceed the current upper bound. A move's appearance alone is insufficient justification for pruning it.

When a finite tree only asks whether you can force a win, treat your choices as OR nodes and the opponent's choices as AND nodes. On your turn, proving a single winning child suffices. On the opponent's turn, prove all children winning. Consider [proof-number search](https://research.tilburguniversity.edu/en/publications/proof-number-search-2/) for choosing the search order. Count shared children in a DAG appropriately and handle repeated positions under the game's termination rules.

Null-move pruning, late-move reductions, futility pruning, and beam-width limits are heuristics unless justified by a separate proof. The null-move assumption fails when passing is illegal or a required move makes the position worse, as in zugzwang. For quiescence search that continues to a quiet position, state the stopping rule and evaluation criteria and identify whether the result establishes a full proof.

## 9. Checks before accepting the result

- On small states, compare against a solver with transposition tables, symmetry reductions, and pruning turned off. Verify that reordering moves preserves the exact value.
- For a nonterminal W state, verify that the recommended move is legal and leads to L. For D, check that it leads to D. Keep states with different terminal conditions distinct.
- After making and undoing a move, verify that the board, turn, hash, score, and repetition history return to their original values.
- In a small-game W/L proof, distinguish your existential choice (∃) from all opponent responses (∀). For machine verification, use the recurrence and termination conditions in [Formal proofs](proof.md).
