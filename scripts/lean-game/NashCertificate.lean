import GameTheory

/-! Exact candidate verification for the game in references/tools.md.
    false = row player / first action, true = column player / second action. -/

noncomputable section
open Classical Function FinGame
namespace OptSkill

-- One replacement at a time. Every mixed payoff is an average of pure payoffs.
theorem payoff_bound_iff_pure (G : FinGame) (σ : G.mixedS) (i : G.I) (U : ℝ) :
    (∀ y : Gametheory.finiteSimplex ℝ (G.SS i), G.mixed_g i (update σ i y) ≤ U) ↔
      ∀ a : G.SS i, G.mixed_g i (update σ i (stdSimplex.pure a)) ≤ U := by
  constructor
  · exact fun h a => h (stdSimplex.pure a)
  · intro h y
    rw [FinGame.mixed_g_linear]
    calc
      _ ≤ ∑ a : G.SS i, y a * U :=
        Finset.sum_le_sum fun a _ => mul_le_mul_of_nonneg_left (h a) (y.2.1 a)
      _ = U := by
        rw [← Finset.sum_mul, show (∑ a, y a) = 1 from y.2.2, one_mul]

theorem nash_iff_pure (G : FinGame) (σ : G.mixedS) :
    G.mixedNashEquilibrium σ ↔
      ∀ (i : G.I) (a : G.SS i),
        G.mixed_g i (update σ i (stdSimplex.pure a)) ≤ G.mixed_g i σ :=
  forall_congr' fun i => payoff_bound_iff_pure G σ i (G.mixed_g i σ)

-- Additive epsilon is measured in each player's own payoff units.
def IsApproxNash (G : FinGame) (σ : G.mixedS) (ε : ℝ) : Prop :=
  0 ≤ ε ∧ ∀ (i : G.I) (y : Gametheory.finiteSimplex ℝ (G.SS i)),
    G.mixed_g i (update σ i y) ≤ G.mixed_g i σ + ε

theorem approx_iff_pure (G : FinGame) (σ : G.mixedS) {ε : ℝ} (hε : 0 ≤ ε) :
    IsApproxNash G σ ε ↔
      ∀ (i : G.I) (a : G.SS i),
        G.mixed_g i (update σ i (stdSimplex.pure a)) ≤ G.mixed_g i σ + ε := by
  unfold IsApproxNash
  rw [and_iff_right hε]
  exact forall_congr' fun i => payoff_bound_iff_pure G σ i (G.mixed_g i σ + ε)

abbrev Table := Bool → Bool → Bool → ℝ

def binary (pay : Table) : FinGame where
  I := Bool
  HI := inferInstance
  SS := fun _ => Bool
  HSS := fun _ => inferInstance
  g := fun i s => pay i (s false) (s true)
  FinI := inferInstance
  FinSS := fun _ => inferInstance

-- Expand the sum over the four joint actions. No independence assumption
-- beyond the product distribution already in FinGame.mixed_g is needed.
theorem binary_payoff (pay : Table) (i : Bool) (σ : (binary pay).mixedS) :
    (binary pay).mixed_g i σ =
      (σ false).val false * (σ true).val false * pay i false false +
      (σ false).val false * (σ true).val true  * pay i false true  +
      (σ false).val true  * (σ true).val false * pay i true false  +
      (σ false).val true  * (σ true).val true  * pay i true true := by
  unfold FinGame.mixed_g
  let e : ((j : (binary pay).I) → (binary pay).SS j) ≃ Bool × Bool :=
    Equiv.boolArrowEquivProd Bool
  trans ∑ p : Bool × Bool, (σ false).val p.1 * (σ true).val p.2 * pay i p.1 p.2
  · refine Fintype.sum_equiv e _ _ fun s => ?_
    change (∏ j : Bool, (σ j).val (s j)) * pay i (s false) (s true) =
      (σ false).val (s false) * (σ true).val (s true) * pay i (s false) (s true)
    rw [Fintype.prod_bool, mul_comm ((σ true).val _)]
  · rw [Fintype.sum_prod_type]
    simp only [Fintype.sum_bool]
    ring

-- Rows of the payoff matrices are A = [[3,0],[0,2]], B = [[2,0],[0,3]].
def coord : Table
  | false, false, false => 3
  | false, true, true => 2
  | true, false, false => 2
  | true, true, true => 3
  | _, _, _ => 0

def dist (p : ℝ) (hp : 0 ≤ p) (hp' : p ≤ 1) : Gametheory.finiteSimplex ℝ Bool :=
  ⟨fun a => if a then 1 - p else p, by
    constructor
    · intro a
      cases a
      · exact hp
      · exact sub_nonneg.mpr hp'
    · rw [Fintype.sum_bool]
      simp⟩

def candidate : (binary coord).mixedS := fun i =>
  if (show Bool from i) then dist (2/5) (by norm_num) (by norm_num)
  else dist (3/5) (by norm_num) (by norm_num)

-- A direct use of the existence theorem. It does not identify candidate.
theorem some_equilibrium :
    ∃ σ : (binary coord).mixedS, (binary coord).mixedNashEquilibrium σ :=
  ExistsNashEq (binary coord)

theorem candidate_payoff (i : Bool) :
    (binary coord).mixed_g i candidate = 6/5 := by
  rw [binary_payoff]
  cases i <;> norm_num [candidate, dist, coord, binary]

theorem candidate_nash : (binary coord).mixedNashEquilibrium candidate := by
  apply (nash_iff_pure _ _).mpr
  intro i a
  change Bool at i
  change Bool at a
  rw [candidate_payoff, binary_payoff]
  cases i <;> cases a
  all_goals
    erw [Function.update_self]
    norm_num [candidate, dist, coord, binary, stdSimplex.pure, Function.update]
    split <;> norm_num

-- Uniform play fails: the row player gains 1/4 by always choosing the first action.
def uniform : (binary coord).mixedS := fun _ => dist (1/2) (by norm_num) (by norm_num)

theorem uniform_not_nash : ¬ (binary coord).mixedNashEquilibrium uniform := by
  intro h
  have bad := (nash_iff_pure _ _).mp h false false
  rw [binary_payoff, binary_payoff] at bad
  erw [Function.update_self] at bad
  norm_num [uniform, dist, coord, binary, stdSimplex.pure, Function.update] at bad
  split at bad
  · norm_num at bad
  · rename_i hne
    exact hne rfl

-- A profile can be an approximate equilibrium even when it fails exact Nash.
theorem uniform_quarter_nash : IsApproxNash (binary coord) uniform (1/4) := by
  apply (approx_iff_pure _ _ (by norm_num : (0 : ℝ) ≤ 1/4)).mpr
  intro i a
  change Bool at i
  change Bool at a
  rw [binary_payoff, binary_payoff]
  cases i <;> cases a
  all_goals
    erw [Function.update_self]
    norm_num [uniform, dist, coord, binary, stdSimplex.pure, Function.update]
    split <;> norm_num

#print axioms payoff_bound_iff_pure
#print axioms nash_iff_pure
#print axioms approx_iff_pure
#print axioms binary_payoff
#print axioms some_equilibrium
#print axioms candidate_payoff
#print axioms candidate_nash
#print axioms uniform_not_nash
#print axioms uniform_quarter_nash

end OptSkill
