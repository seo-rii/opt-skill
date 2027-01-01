# opt-skill

An agent skill for game theory, algorithmic contests, and large-scale optimization. It models the problem, finds candidate solutions, and either proves optimality or reports experimentally verified performance and the remaining gap.

## Usage

To use the skill with Codex, run this command from the root of your project.

```sh
git clone https://github.com/seo-rii/opt-skill.git .agents/skills/opt-skill
```

Select `$opt-skill` in Codex and give it a task.

> Use $opt-skill to compare candidate models and check them against exhaustive search on small inputs. If you cannot prove optimality, report the verified solution and its lower and upper bounds.

For other agents, put the entire repository somewhere the agent can read it and point the agent to [SKILL.md](SKILL.md). Keep the relative paths intact so the references and scripts stay connected.

## Main references

- [Modeling large problems](references/large-problems.md) and [seven worked examples](references/modeling-recipes.md)
- [Game search](references/games.md), [equilibria](references/equilibria.md), and [stochastic games](references/stochastic-games.md)
- [Algorithms](references/algorithms.md), [score improvement](references/search.md), and [experimental design](references/experiments.md)
- [Exact answers and optimality claims](references/exact-solutions.md) with the full procedure for comparing models and proving a result
- [Optimality proofs](references/proof.md), [Lean](references/lean.md), and [verification tools](references/tools.md)
- [Game theory in Lean](references/lean-games.md) and the [Nash equilibrium verification example](scripts/lean-game/NashCertificate.lean)

## Using GameTheory in Lean

Install Git and [elan](https://github.com/leanprover/elan), then run the commands from the `opt-skill` directory. The first run needs a network connection and sufficient disk space. The project pins Lean 4.35.0 and its library dependencies. The toolchain and build caches are downloaded separately.

```sh
cd scripts/lean-game
lake exe cache get
lake build
```

[CheckNash.lean](scripts/lean-game/CheckNash.lean) starts with `import GameTheory` and prints the type and axiom dependencies of `ExistsNashEq`. [NashCertificate.lean](scripts/lean-game/NashCertificate.lean) uses one 2×2 game to prove an exact equilibrium, exhibit a deviation that rules out another candidate, and prove a 1/4-approximate equilibrium. After the build, run `lake env lean CheckNash.lean` from the same directory to inspect the theorem's type and axioms again.

## Quick verification

Run this from the repository root with Python 3.10 or later.

```sh
echo '{"cost":[[4,1],[2,3]],"matching":[1,0],"u":[1,2],"v":[0,0]}' | python3 scripts/certificates.py assignment --require-exact
```

This checks that the candidate assignment costs 3 and that its dual lower bound is also 3. Exact rational verification uses the Python standard library. Install SciPy to solve matrix games automatically, Z3 to run the SMT examples, and Lean 4 to check the formal proofs.
