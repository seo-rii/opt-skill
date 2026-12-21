import GameTheory

#check ExistsNashEq
#print axioms ExistsNashEq

-- Check the exact conclusion used by clients, not just the spelling of the name.
example (G : FinGame) : ∃ σ : G.mixedS, G.mixedNashEquilibrium σ :=
  ExistsNashEq G
