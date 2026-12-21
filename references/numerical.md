# Solve continuous optimization problems and account for error

## Contents

1. Check whether the problem is continuous
2. Establish convexity
3. Choose gradient, coordinate, or projected methods
4. Bound the optimum with a tangent
5. KKT conditions and boundary solutions
6. Nondifferentiable objectives
7. Nonconvex problems and interval bounds
8. Noise, scaling, and exact checks

## 1. State the variable domains and objective first

The following procedures minimize f(x). For maximization, minimize −f(x) and check the convexity conditions for that negated function.

1. Identify which components of x are continuous quantities and which are integer choices. Before treating a rounded continuous solution as an integer solution, verify that rounding preserves the constraints.
2. Specify the feasible region C. Distinguish intervals, simplices, balls, linear constraints, and nonlinear constraints.
3. Establish how to evaluate the function and its derivatives, and what one evaluation costs. If evaluating an average from simulations, record the randomness and the number of repetitions as well.
4. Check whether the boundary is included. Maximizing x subject to x<1 lets you approach 1 without attaining it.
5. State whether the task requires an exact optimum, a value within a tolerance, or the best point observed within the time limit.

Even if f is a sum of terms, shared constraints between variables can prevent you from optimizing each term independently. Check separability first.
Alongside the solver status, check the candidate's feasibility, objective value, bounds, and remaining error. Follow the general procedure in [optimality proofs](proof.md).

## 2. Establish convexity and what it guarantees

A set C is convex if the entire line segment between any two feasible points is feasible. A function is convex if, along that segment, its value is at most the corresponding weighted average of the endpoint values.

| Expression or feasible region | Property to use first | Condition to check |
|---|---|---|
| Linear objective with linear equalities and inequalities | LP | Check the domain, inequality directions, and variable bounds. |
| Sum of squares or positive semidefinite quadratic form | Convex quadratic objective | Check matrix symmetry and positive semidefiniteness. |
| Nonnegative weighted sum of convex functions | Convexity is preserved | Check that every weight is nonnegative. |
| Maximum of convex functions | Convexity is preserved | Handle transitions where the maximum is nondifferentiable. |
| Region defined by f(x) ≤ c | A convex set when f is convex | Check that the inequality is in the ≤ direction. |
| Region defined by g(x)=0 | A convex set when g is affine | Check whether any nonlinear equalities are present. |
| Region with integer or discrete choices | Convexity cannot be assumed | Distinguish the continuous relaxation's bound from an actual feasible candidate. |

For a twice-differentiable function on an open convex region, show that its Hessian is positive semidefinite everywhere in the region. This means dᵀH(x)d ≥ 0 for every direction d.
Check continuity at closed boundaries as well. If equalities confine the problem to a lower-dimensional space, express it in free variables or restrict the condition to feasible directions.
Positive eigenvalues at a finite sample of points cannot establish convexity over the whole domain. For a quadratic with a constant matrix, consider an exact factorization or a rigorous error check.
A local minimum of a convex function is global. Strict convexity gives uniqueness if a minimizer exists. Establish existence separately.

**Check a counterexample.** For f(x)=x⁴−x², f′(0)=0 and f(0)=0, while f(1/2)=−3/16 is smaller. A zero derivative establishes stationarity only.

## 3. Choose gradient, coordinate, or projected methods

### Gradient descent

1. Evaluate f and the gradient g=∇f(x) at the current x.
2. Move to x′=x−ηg, where the step size η is positive.
3. Recheck the objective value and constraints. If the value worsens, consider a line search that decreases η.
4. At termination, examine changes in the objective and the gradient, and check whether you can bound the objective as in Section 4.

For a smooth convex problem with a verified Lipschitz constant L for the gradient, you can use conditions such as η≤1/L. An unverified estimate of L does not establish the same guarantee.
For example, f(x)=(x−3)² has L=2. With η=1.1, the error x−3 is multiplied by −1.2 at every step and grows in magnitude. Check convergence independently of whether the iterates keep moving.
Newton and BFGS methods can improve a solution quickly using curvature information. On nonconvex problems, check that the direction is a descent direction and that the Hessian is well behaved. Use safeguards such as a line search or trust region.

### Coordinate descent

Reduce the objective along one coordinate at a time with the others fixed. Consider this method when optimizing a single coordinate is cheap.
Check shared constraints after each coordinate change. If feasibility requires changes to two coordinates together, single-coordinate steps can stall.
For a general nondifferentiable objective, verify the convergence theorem's assumptions on smoothness, separability, and cyclic visitation before treating coordinatewise stationarity as global optimality.

### Projected gradient descent

If you can compute the Euclidean projection Π_C onto the feasible region C, use x′=Π_C(x−η∇f(x)).
For box constraints lᵢ≤xᵢ≤uᵢ, clip each coordinate to its allowed range. General linear constraints may require a projection that couples coordinates.
A nonempty closed convex feasible region has a unique Euclidean projection. Establish separate convergence guarantees for nonconvex regions.
At a boundary optimum, the original gradient may be nonzero. Check whether projection leaves the point fixed and whether any feasible direction permits improvement.

**Run a small example.** With f(x)=(x−3)², C=[0,2], and η=1/4, starting at x=0 gives 0 → 3/2 → 2. The objective values are 9 → 9/4 → 1. The derivative at x=2 is −2, but movement farther right is infeasible.

## 4. Bound the optimum below with a tangent

For a differentiable convex function, f(y) ≥ f(x)+∇f(x)ᵀ(y−x) for every y in the domain. Minimizing the affine right-hand side over the feasible region gives a lower bound on the true optimum.
See Chapter 3 of [Boyd and Vandenberghe's textbook slides](https://web.stanford.edu/~boyd/cvxbook/bv_cvxslides.pdf) for the convexity tests and tangent inequality.

1. Choose a feasible candidate x and compute U=f(x).
2. Compute m as the exact value of minᵧ∈C ∇f(x)ᵀ(y−x) or a valid lower bound on it.
3. Set L=f(x)+m. Then L≤OPT≤U.
4. If U−L≤ε, the candidate has additive error at most ε on this instance. Account for numerical error in ∇f and the linear subproblem when establishing the bound.

For a box C, the linear expression is minimized at a coordinate's lower endpoint when its gradient component is positive and at its upper endpoint when the component is negative. For other constraints, use an LP solver or a linear optimizer suited to the structure.
On an unbounded domain, a tangent can have minimum −∞. This gives an uninformative lower bound and leaves boundedness of the original problem open.

**Check the quadratic example.** The tangent at x=1 is 8−4y. Its minimum over [0,2] is 0, leaving a gap to the candidate x=2 with value 1.
The tangent at x=2 is 5−2y, whose minimum over the same interval is 1. This lower bound equals the candidate value, certifying optimality.
This calculation uses only integers and fractions, so it can be checked without floating-point approximations.

## 5. Check boundary solutions with the KKT conditions

Consider minimizing a differentiable f(x) subject to inequalities gᵢ(x)≤0 and equalities Ax=b. Find multipliers λᵢ≥0 and unrestricted multipliers ν and check the following conditions.

1. The candidate satisfies every constraint.
2. The inequality multipliers are nonnegative.
3. λᵢgᵢ(x)=0. Every slack constraint has a zero multiplier.
4. ∇f(x)+Σᵢλᵢ∇gᵢ(x)+Aᵀν=0.

For convex f and gᵢ with affine equalities, a feasible candidate and multipliers satisfying these conditions certify global optimality.
To conclude that every optimizer admits these multipliers, check a constraint qualification such as Slater's condition. A typical condition is a point in the relative interior of the domain that satisfies the equalities and strictly satisfies the inequalities.
Keep necessity separate from sufficiency. If Slater's condition fails, you may still be able to prove optimality directly.

**Compute a boundary example.** For f(x)=(x−3)², let g₁=x−2 and g₂=−x. The point x=2 with λ₁=2 and λ₂=0 meets all four conditions. The stationarity equation is −2+2−0=0 and each complementary product is zero.
**Check a counterexample without a constraint qualification.** Minimizing f(x)=x subject to x²≤0 gives the only feasible point x=0. No λ satisfies 1+λ·2x=0 there. The optimum exists, but this formulation has no KKT multipliers.
Check the KKT and Slater sections in [Boyd and Vandenberghe's duality lectures](https://web.stanford.edu/~boyd/cvxbook/bv_cvxslides.pdf).

## 6. Handle nondifferentiable points

Absolute values, pointwise maxima, and piecewise linear functions may have corners where no derivative exists. Use a valid optimality condition for such points.
A subgradient g of a convex function satisfies f(y)≥f(x)+gᵀ(y−x) for every y. It therefore gives a lower bound by the method in Section 4.
For |x|, the subdifferential at x=0 is [−1,1]. It contains 0, certifying an unconstrained minimum.
With constraints, incorporate feasible directions and the normal cone condition. A point on the boundary can be optimal even if its subdifferential does not contain 0.

- For simple absolute values or maxima, check whether auxiliary variables yield an LP or suitable convex constraints.
- For f+h with smooth convex f and closed convex h, consider proximal gradient. Require h to be proper, meaning it never takes −∞ and is finite somewhere.
- Take a gradient step to obtain v, then find z minimizing h(z)+‖z−v‖²/(2η). Check whether this subproblem is cheap to solve.
- Subgradient iterates may fail to improve monotonically. Check the theorem for the allowed step sizes and whether you should use an average or the best iterate found.
- Smoothing with a small ε changes the objective. Establish a global bound on the difference from the original function to report error for the original problem.

See Section 4.2 of [Parikh and Boyd's *Proximal Algorithms*](https://web.stanford.edu/~boyd/papers/pdf/prox_algs.pdf) for step sizes, gradient Lipschitz conditions, and subproblem error.

## 7. Combine local improvement and global bounds for nonconvex problems

Run the method from multiple starting points to collect better local solutions. Agreement across several starts leaves global optimality open if some regions are unexplored.
Write f(x)=x⁴−x² as (x²−1/2)²−1/4. It is at least −1/4 everywhere and attains that value at x=±1/√2, proving that −1/4 is the global minimum. After finding a good numerical value, look for an identity or relaxation of this kind.

### Cover the whole region with intervals

If you have a feasible candidate, store its objective value as U. Report a finite incumbent upper bound and an optimality gap only once you have a feasible candidate.

1. Choose valid initial intervals or boxes containing every solution to the original problem. Justify any restriction of the search region.
2. Compute a lower bound for the function and check possible feasibility in each box. Use outward rounding for every operation so the interval contains the true value.
3. When finding one optimum, discard any box whose lower bound is at least the incumbent U. Discard boxes that cannot satisfy the constraints as well.
4. Split the remaining boxes and repeat. Take L to be the minimum of U and the lower bounds of all unprocessed and in-progress boxes. If all boxes have been validly discarded, L=U.
5. If U−L≤ε, you have a guarantee on the specified region. At timeout, report the unexplored region and the remaining gap.

Ordinary floating-point computations of bounds can miss the true value due to rounding. Use rational intervals or verified interval arithmetic. Confirm the library's supported functions and exact semantics before relying on its guarantees.
For x∈[0,1], naive interval arithmetic on x−x gives [−1,1], although the true value is 0. Repeated use of the same variable can loosen bounds. Simplify expressions or split intervals to improve them.
Higher precision reduces numerical error. A rigorous interval proof still requires an enclosure. See the [mpmath documentation](https://mpmath.org/doc/current/contexts.html) for how its ordinary high-precision and interval contexts differ.

## 8. Noise, scaling, and exact checks

- For an objective derived from simulation, evaluate the same x repeatedly to estimate the noise level. An improvement smaller than the noise needs more than one comparison.
- Compare two candidates on the same external scenarios and manage their internal randomness separately. See [experimental design](experiments.md) to define the independent unit of a repeated evaluation and choose final validation data.
- If derivatives are unavailable and each evaluation is expensive, consider Bayesian optimization. For relatively low-dimensional continuous problems, consider an appropriate derivative-free method. State the variable domains and evaluation budget.
- Finite differences can have large errors on discontinuous or noisy objectives. Try several step sizes and compare their stability.
- Check analytical or automatic derivatives on small cases and against directional derivatives. [SciPy's `check_grad`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.check_grad.html) compares with finite differences. A passing check is evidence at the points tested.
- Rescale variables with very different units. For example, setting z=1000x transforms 10⁶x²+y² into z²+y². Use the same transformation for the bounds on x and to reconstruct the reported answer.
- Convert tolerances into the original units. If you scale down the objective by 10⁶ and keep the same stopping tolerance, the allowed error in original units changes.
- If an exact rational certificate is possible, reconstruct the candidate and multipliers as fractions and recheck the original constraints and the KKT or dual inequalities. Require feasibility and the correct inequalities even when the fractions are close to the estimates.
- Report feasibility residuals, the objective value, justified lower bounds, the error interval, and the search budget. State separately which checks support normal numerical termination and which certify global optimality.

Check the selected method's support for derivatives, constraints, and bounds in the [official SciPy `minimize` documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.minimize.html). See [the tools reference](tools.md) for the included LP and matrix-game checks.

### Reproduce the small calculation

The following Python example was run with `fractions.Fraction` and printed `Checks passed`. It verifies the calculations shown here. Proving convexity of an arbitrary function or an identity over all reals requires a separate argument.

```python
from fractions import Fraction as Q
f = lambda x: (x - 3) ** 2
x = Q(0)
path = [x]
for _ in range(2):
    x = min(Q(2), max(Q(0), x - Q(1, 4) * 2 * (x - 3)))
    path.append(x)
assert path == [Q(0), Q(3, 2), Q(2)]
assert [f(x) for x in path] == [Q(9), Q(9, 4), Q(1)]
for x, expected in [(Q(1), Q(0)), (Q(2), Q(1))]:
    lower = min(f(x) + 2 * (x - 3) * (y - x) for y in [Q(0), Q(2)])
    assert lower == expected
assert 2 * (Q(2) - 3) + 2 == 0
print("Checks passed")
```
