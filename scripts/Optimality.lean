import Std

namespace OptSkill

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

theorem optimalFromBound
    (F : Nat → Prop) (score : Nat → Nat) (candidate bound : Nat)
    (feasible : F candidate) (attained : score candidate = bound)
    (upper : ∀ x, F x → score x ≤ bound) :
    F candidate ∧ ∀ x, F x → score x ≤ score candidate := by
  constructor
  · exact feasible
  · intro x hx
    rw [attained]
    exact upper x hx

#print axioms packingOptimal
#print axioms optimalFromBound

end OptSkill
