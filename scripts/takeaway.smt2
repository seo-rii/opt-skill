; Start with n >= 0 stones. Take 1, 3, or 4. No legal move loses.
; P(n) means the player to move loses under perfect play.
; A counterexample must violate P(n) iff no legal successor is P.
(set-logic QF_LIA)
(define-fun P ((n Int)) Bool
  (or (= (mod n 7) 0) (= (mod n 7) 2)))
(declare-const n Int)
(assert (>= n 0))
(define-fun has-winning-move ((x Int)) Bool
  (or (and (>= x 1) (P (- x 1)))
      (and (>= x 3) (P (- x 3)))
      (and (>= x 4) (P (- x 4)))))
(assert (not (= (P n) (not (has-winning-move n)))))
(check-sat)
