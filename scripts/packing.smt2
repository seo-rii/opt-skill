; Two nonnegative integer counts. Maximize 3*x + 2*y.
; Feasible witness (2, 2), value 10. Is a strictly better solution possible?
(set-logic QF_LIA)
(declare-const x Int)
(declare-const y Int)
(assert (and (<= 0 x) (<= 0 y) (<= (+ x y) 4) (<= x 2)))
(assert (> (+ (* 3 x) (* 2 y)) 10))
(check-sat)
