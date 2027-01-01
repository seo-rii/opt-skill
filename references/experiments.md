# Testing fairly whether scores improved

## Contents

1. Define the scope of the conclusion.
2. Set up an experiment log and budget.
3. Separate tuning from final validation.
4. Pair comparisons by input and random events.
5. Balance move order and opponent weights.
6. Compute averages and the official score.
7. Interpret uncertainty and confidence intervals.
8. Handle multiple candidates and interim checks.
9. Account for large losses, failures, and run time.
10. Isolate the causes of improvements, check for leakage and [test the value of an observation](#test-the-value-of-an-observation).
11. Evaluate self-play and best responses.
12. Report the results.

## 1. Define the scope of the conclusion

- For **performance on a specified list of inputs**, evaluate the entire list and aggregate the results directly. A fixed deterministic program evaluated on the whole list has no random error on that list.
- For **mean performance on future inputs**, specify the distribution that will generate new inputs. Sample sizes, densities, and instance types according to that distribution.
- For **performance of the learning method itself**, consider multiple runs with independent training. Playing 10,000 games with the same model still represents one training run.
- For **worst-case performance or optimality**, use bounds or arguments covering all cases from [Proof methods](proof.md). A statistical interval does not give a bound over all untested adversarial inputs.

Identify the independent sampling unit first. Four rotations of the same map, both move orders from the same starting position, and checkpoints from the same training run are related. Counting each row as an independent sample overstates how much information the data contains.

## 2. Set up an experiment log and budget

| What to record | Details |
|---|---|
| Change | Baseline version, candidate version, one change, and identifiers for code or settings |
| Input | Source ID, generator version, size and category, environment seed, and bot seed |
| Opponent | Opponent version, move order, rules and rewards, and weight for each opponent |
| Resources | CPU and GPU, threads, memory, compiler options, and time limit |
| Outcome | Raw cost, official score, legality, exit code, and observed time |
| Evaluation timing | Tuning, selection, or final evaluation, plus run order and repetition number |

1. Before running the experiment, specify the official aggregation formula, the smallest improvement worth caring about, and the total budget. Decide whether a 0.01-point difference warrants the added complexity and time.
2. Run a small pilot to estimate cost and variability per run. Use it to set the number of inputs and repetitions. If very few runs give an unclear difference, qualify the conclusion accordingly.
3. Check that the baseline and candidate consume the same total budget. Include preprocessing, neural network inference, and time spent choosing among candidate solutions.
4. Alternate or randomize the run order. Spread the effects of CPU load, caching, GPU warm-up, and other workloads across versions.
5. If the referee or input generator changes during the experiment, recompute the affected results under consistent conditions. Keep results with unknown versions out of the aggregate.

## 3. Separate tuning from final validation

1. Use tuning inputs to fix errors and change parameters. Use selection inputs to choose among candidates.
2. Evaluate final validation inputs after choosing the candidate. Group small variations of the same source input in one split.
3. If you make further changes after seeing the final results, that data has served as selection data. Obtain fresh independent data or disclose the reuse and its limitations.
4. With limited data, consider cross-validation or multiple splits. Use different folds for parameter selection and final performance estimation. For a strict estimate, reserve the outer split for final evaluation.
5. If contest rules expose only a public score, run experiments within that constraint. Record the number of submissions and the role of the public score in selecting the result. Report private performance only when it has actually been measured.

Splitting seed numbers into disjoint ranges does not ensure representative inputs. If the generator produces particular types at specific seeds, match the distribution across those types. Test any new type separately before claiming generalization to it.

## 4. Pair comparisons by input and random events

For maximization use `D = candidate score - baseline score`, and for minimization use `D = baseline cost - candidate cost`. Positive D means improvement. Compute D for each input and then average. Subtract before rounding two large, similar means so the small difference is preserved.

When using **common random numbers (CRN)**, follow these checks.

- Separate the environment seed from the bot's internal seed. An extra random draw by the candidate should leave the next environment die roll unchanged.
- When possible, assign the same random number to events with the same meaning, keyed by turn, event type, or entity ID. Each program, viewed individually, must still follow the original game's probability distribution.
- Different decisions can produce different events. Couple only events that correspond. Starting from the same seed does not guarantee event-by-event pairing.
- Use fresh random streams for independent repetitions. Record within-input repetitions separately from distinct inputs.

`Var(candidate−baseline) = Var(candidate)+Var(baseline)−2Cov(candidate,baseline)`. Positive covariance therefore reduces the variance of the difference. Check the variability of paired differences in the pilot, since sharing seeds can also be unhelpful. See the [original paper on conditions for common random numbers](https://business.columbia.edu/sites/default/files-efs/pubfiles/4261/glasserman_yao_guidelines.pdf).

## 5. Balance move order and opponent weights

1. Play both the baseline and candidate against the same opponent from the same starting state, swapping first and second players. First check that swapping players respects the rules.
2. Store the two move orders as one group. To measure improvement over the old version, include that version in the comparison as well as any self-play among new agents.
3. Include a simple bot, a previous version, a strong bot, and bots with different styles. Freeze the opponent versions during final comparison.
4. Record per-opponent differences and expected frequencies. Use the relevant population weights to avoid inflating the overall win rate by oversampling weaker opponents.

| Opponent | Candidate's improvement in match points | Actual opponent share |
|---|---:|---:|
| A | +15 pp | 20% |
| B | −5 pp | 80% |

The unweighted average is +5 percentage points. With the actual shares, `0.2×15+0.8×(−5) = −1 pp`. Distinguish the number of matches used to evaluate an opponent from the probability of facing that opponent. If the weights are unknown, show whether the conclusion changes across plausible weights.

The `compare` routine in [arena.py](../scripts/arena.py) aggregates a fixed list of opponents with **equal weights** in two-player games where higher scores are better. For each seed it first averages the two move orders per opponent. With 3 opponents and 200 seeds, comparing baseline and candidate takes 2,400 games. The referee must reset the bots each game and handle timeouts and illegal moves according to the official rules.

- Read `baseline`, `candidate`, `delta`, and `rows`, and check differences by opponent with `by_opponent`. The `worst_seed` is the seed with the smallest improvement. A negative value denotes a regression.
- Fraction arithmetic in the tool helps retain small differences when aggregating. A fractional `ci95` still represents a statistical approximation from a bootstrap.
- If you change the opponent weights, switch to minimizing cost, or use a nonlinear aggregate score, recompute the aggregate and interval together. Round to the requested precision only when formatting decimal output.

## 6. Compute averages and the official score

Compute the official aggregation formula first. Report the mean, median, and lower-tail performance as supplementary measures, since they answer different questions.

**In a six-input example,** the baseline costs are `[35,30,40,33,27,29]` and the candidate costs are `[21,20,35,39,26,20]`. The savings per input are `[14,10,5,−6,1,9]`, total cost falls from 194 to 161, and mean savings are 5.5. The reduction in total cost is about 17.01%. For input 4, the baseline cost 33 is below the candidate cost 39. If both are feasible, the baseline is a witness that the candidate falls short of optimality on that input.

**Check how ratios are combined.** For baseline costs `[100,10]` and candidate costs `[50,9]`, the savings as a fraction of total cost are 46.36%. Averaging the per-input savings rates with equal weights gives 30%. The two calculations use different denominators. If the official score is based on a ratio to the optimum for each input, implement that exact formula.

If the optimum is unknown, you can use the best known result as the denominator and disclose that choice. Check whether the ratio is defined for zero-cost inputs, negative rewards, and penalties for failures. If a relative score uses a denominator that depends on other contestants' scores, explain what the fixed-denominator experiment can measure.

## 7. Interpret confidence intervals correctly

**To bootstrap paired differences by input,** proceed as follows.

1. Prepare n independently sampled groups of inputs. Keep the baseline results, candidate results, and related repetitions together for each input.
2. Draw n groups with replacement. Some groups can occur more than once and others can be omitted.
3. Apply the original aggregation formula to the resampled data, keeping both results for a given input paired in each draw.
4. Repeat and compute the interval from the resulting distribution of improvements. If the official score is a ratio, aggregate the numerator and denominator again before dividing on each draw.
5. Record the sample size, resampling unit, number of resamples, and method. With very few observations or identical outcomes, intervals can be too narrow or undefined.

[The skill's match comparison tool](../scripts/arena.py) uses a percentile bootstrap over independently seeded groups with a fixed list of opponents. Preserve the sampling structure for other methods as well, such as `paired` resampling and BCa intervals in [SciPy bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html). Increasing the number of resamples still leaves limitations from scarce or biased source inputs.

If variation between training runs matters, resample training runs first and then handle evaluation inputs within each run. When averaging fixed game titles with equal weights, preserve the grouping by title. Generalizing to new titles requires accounting for variation in which titles are selected. See the [study on evaluating learning algorithms](https://proceedings.neurips.cc/paper_files/paper/2021/file/f514cec81cb148559cf475e7426eed5e-Paper.pdf).

**If the results are binary win/loss outcomes and the matches are independent,** consider a Wilson interval for the binomial proportion. For observed win rate p̂, match count n, and z≈1.96 for a 95% interval, use `d=1+z²/n`, center `(p̂+z²/(2n))/d`, and half-width `z√(p̂(1−p̂)/n+z²/(4n²))/d`. With 60 wins out of 100 independent matches, the interval is about 50.20% to 69.06%. Check the assumptions in the [NIST reference](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm).

A point score with 0.5 for a draw requires a different treatment from a binomial success count. Record wins, draws, and losses separately and bootstrap the point totals by match group. Excluding draws changes the quantity to the win rate among decisive games. For paired move orders and matches that share starting states, account for that dependence before using an interval that assumes independence.

## 8. Handle multiple candidates and interim checks

- Testing 20 candidates separately at 5% significance and selecting the luckiest increases the risk of a false claim of improvement. If all differences are zero and the tests are independent, the chance of at least one false rejection is `1−0.95²⁰ ≈ 64.15%`. Real candidates can be related, so this numerical example only applies under the stated assumptions.
- Use tuning and selection data to compare candidates, then evaluate the chosen one on fresh data. If simultaneous claims on the same data are needed, consider a multiple-comparison correction such as Bonferroni or Holm. Consider effect sizes and actual costs as well.
- Adding games until the result looks favorable and checking an ordinary 95% interval each time changes the guarantees of the final conclusion. Fix the evaluation count in advance or use a method that allows interim checks, such as a time-uniform confidence sequence. Check the assumptions in the [original confidence sequence paper](https://arxiv.org/abs/1810.08240).
- You can change the budget or inspect interim results. After selective stopping, report interval guarantees consistent with that stopping rule. A fixed-sample interval need not retain its original coverage.
- If the interval for improvement includes zero, report that the data cannot distinguish the difference at the stated precision. Equality requires different evidence. If δ is the smallest practically important difference, define it in advance and compare the interval with that threshold.

Use a statistical test only when its assumptions fit. For a paired t-test, check the distribution of the differences and the sample size. For a permutation or sign-flip test, check conditions such as exchangeability or symmetry as applicable. A p-value alone does not explain the mechanism behind an improvement.

## 9. Account for large losses and run failures

1. Include timeouts, out-of-memory errors, and illegal outputs at their official scores and report their counts separately. Averaging only successful runs can favor a candidate that fails frequently.
2. Check whether a few inputs produce extremely high costs. In addition to the mean, report the median, upper cost quantiles, the worst input, and its type.
3. If the official objective uses the mean, keep the official mean even when the median or trimmed mean is more stable. Determine whether extreme values are valid inputs or recording errors before deciding how to handle them.
4. A run stopped at a time limit has an unobserved completion time. Report the solve rate, cutoff, and run times for the successful cases separately. Treat a cutoff as a censored observation when estimating completion time.
5. If a strategy occasionally collapses because of random choices, run several independent internal seeds on the same input to estimate the failure rate and severity of losses. This experiment serves a different purpose from increasing the number of distinct inputs.
6. Generate additional hard cases to expose weaknesses. Estimating the real distribution's mean from that sample requires weights based on known sampling probabilities and a corresponding variance calculation.

If average run time decreases, check whether the worst cases still exceed the time limit. Measure timing on the same environment for long enough to separate startup and warm-up costs. A one-off difference in a small run does not establish a large speedup.

## 10. Isolate what caused the improvement

Use an **ablation** to remove the evaluation function, neighborhood, cache, search width, or learned policy one at a time. An ablation that weakens the full candidate establishes the component's contribution in that setting. If two components may interact, compare all four combinations of turning them on and off with the same budget.

- Check whether the gain comes from doing more computation or making better choices with the same amount. Results under a fixed time budget matter in the contest, and results under a fixed expansion budget help isolate the reason.
- Compare the state representation, move generator, reward calculation, and transitions against a small reference implementation. Verify that a faster simulator preserves the game rules.
- Check each player's actual observations. Fix a player's own action and observation history and vary only compatible private opponent cards. Check whether this changes the player's action distribution, and trace any path that passes the referee's full state to the policy.
- Check whether the candidate can read private seeds, future events, test answers, or internal values from the opponent's code. It may use information legitimately inferred from its actions and the public history.
- Independently verify the scoring code used by a generative model and the official judge. A high number in a score file written directly by the candidate leaves the quality of its solution unverified.

### Test the value of an observation

Hold the public history and random events fixed. Compare skipping the observation, using it for free in the simulator, and buying it under the real rules. Keep the free variant out of the submission. Apply the actual fee, timing and resource constraints in the paid variant.

1. Trace one purchase through the observation, updated estimate, action and score. Count purchases and changed actions separately. With the same fee and policy randomness, try two possible observations near a decision boundary. If only the remaining budget changes, the experiment has measured the fee alone.
2. Compare a simple rule with one that uses the signal's reliability and prior history. Make the purchase decision using only information available before paying. Recheck it when the policy, stakes or resource constraints change.
3. A weak policy can ignore even perfect information. To claim an upper bound for maximization, show that the relaxation admits every original strategy and bound its optimum from above. A single simulated policy only demonstrates its own performance.

For example, a hidden target is equally likely to be left or right. A correct guess earns 10 and a miss earns 0. Guessing left always earns 5 in expectation. Following an 80% accurate hint earns 8 for free and 6 after a fee of 2. Buying the hint but always guessing left earns 3. That loss says nothing about a policy that uses the hint.

## 11. Distinguish self-play win rate from best-response performance

A can beat B, B can beat C, and C can beat A. A win against one previous version or one Elo number provides limited evidence about the full opponent population. Keep the matchup payoff matrix and inspect the weak pairings. If you use Elo, examine per-opponent differences the model leaves unexplained.

1. Freeze the strategy list and evaluate possible matchups evenly. A strategy that keeps learning under the same name mixes multiple policies in the results.
2. To beat a specified opponent distribution, optimize its weighted average. If opponents can change, also evaluate against different distributions and strategies that target weaknesses.
3. A mixed equilibrium over a strategy list covers only responses in that list. Consider searching the original game for a policy that exploits the mixture and adding it to the list.
4. A profitable response from approximate training establishes a weakness. If the search finds no gain, stronger responses remain possible.
5. If you have lower and upper bounds on a best response, compute the range of possible deviation gains. Giving an imperfect-information opponent extra observations expands its permitted responses. Before using the value of the relaxed problem as a bound, prove that the bound holds in the required direction.

With payoffs evaluated exactly, your payoff against a discovered opponent τ₀ is at least the minimum payoff over all opponents. Surviving that response does not certify a lower bound on worst-case payoff. A worst-case guarantee requires a proof covering all permitted opponents or valid solver bounds.

## 12. Report enough for readers to recompute the result

- Start by stating what improved and by how much. For example, “Across 200 independent validation inputs, total cost fell by 3%, performance got worse on 17 inputs, and there were zero timeouts.”
- Include the baseline and candidate versions, official score formula, input distribution, independent group count, internal repetition count, move orders, opponent weights, and actual budget.
- Report statistical intervals with the statistic and sampling method. State whether the evaluation was prespecified, followed a candidate selection, or stopped early.
- Record the largest regression and how to reproduce it. Report mathematical optimality, per-input gaps to optimality, and empirical performance separately.
- Label figures as measured only when you actually compiled and ran the relevant code. Label unexecuted figures and behaviors as expected results.

The numerical examples in this document illustrate how to interpret the quantities. To claim an actual improvement, use the problem's raw data and scoring system.
