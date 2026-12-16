module

public import Mathlib

/-!
# Recursion: the logistic fixed point and the Collatz spine

`model/timeline.py` exposes `logistic r` as `x ↦ r x (1 - x)`, intended for
`model.recursion.iterate`, and `tests/test_timeline.py` checks numerically that
`r = 2.5` converges to `1 - 1/r`. This module proves the exact statements behind
that test:

* `logistic_fixed_iff` — for `r ≠ 0` the only fixed points are `0` and
  `1 - 1/r`;
* `logistic_slope_nontrivial` and `logistic_stable_iff` — the slope at the
  nontrivial fixed point is `2 - r`, so the linear stability criterion
  `|2 - r| < 1` is exactly `1 < r < 3`, the onset of the period-doubling
  cascade;
* `logistic_iterate_fixed` — a fixed point is fixed by every iterate.

The numeric routine `iterate` stops on a tolerance, so its convergence is a
statement about the float loop, not about the exact orbit. These theorems
identify the exact fixed points and the linear stability threshold; they do not
claim that `iterate` reaches them from every starting value.

The Collatz spine identity `4^(k+1) = 3 * collatzSpineSum k + 1` is proved for
every `k`, replacing the two `native_decide` instances previously recorded here.
-/

@[expose] public section

namespace Model

/-- One step of a recursion, kept for parity with the Python iterator. -/
def iterateOnce (f : Float → Float) (x : Float) : Float := f x

/-- `(4^(k+1) - 1) / 3`, the Collatz spine sum. -/
def collatzSpineSum (k : ℕ) : ℕ :=
  (4 ^ (k + 1) - 1) / 3

/-- `3` divides `4^(k+1) - 1`, so the spine sum is exact. -/
theorem collatzSpine_dvd (k : ℕ) : 3 ∣ 4 ^ (k + 1) - 1 := by
  induction k with
  | zero => norm_num
  | succ k ih =>
    obtain ⟨m, hm⟩ := ih
    refine ⟨4 * m + 1, ?_⟩
    have h4 : 4 ^ (k + 1 + 1) = 4 * 4 ^ (k + 1) := by ring
    have hpos : 1 ≤ 4 ^ (k + 1) := Nat.one_le_pow _ _ (by norm_num)
    rw [h4]
    omega

/-- The spine identity `4^(k+1) = 3 * spine(k) + 1`, for every `k`. -/
theorem collatzSpine_sum (k : ℕ) : 3 * collatzSpineSum k + 1 = 4 ^ (k + 1) := by
  obtain ⟨m, hm⟩ := collatzSpine_dvd k
  have hpos : 1 ≤ 4 ^ (k + 1) := Nat.one_le_pow _ _ (by norm_num)
  simp only [collatzSpineSum]
  omega

/-- The logistic map `x ↦ r x (1 - x)`. -/
def logistic (r x : ℝ) : ℝ := r * x * (1 - x)

/-- The slope of the logistic map, `f'(x) = r (1 - 2x)`. -/
def logisticSlope (r x : ℝ) : ℝ := r * (1 - 2 * x)

/-- For `r ≠ 0`, the only fixed points are `0` and `1 - 1/r`. -/
theorem logistic_fixed_iff {r x : ℝ} (hr : r ≠ 0) :
    logistic r x = x ↔ x = 0 ∨ x = 1 - r⁻¹ := by
  simp only [logistic]
  constructor
  · intro h
    have hfac : x * (r * (1 - x) - 1) = 0 := by
      linear_combination h
    rcases mul_eq_zero.mp hfac with hx | hrx
    · exact Or.inl hx
    · right
      field_simp at hrx ⊢
      linarith
  · rintro (rfl | hx)
    · ring
    · subst hx
      field_simp
      ring

/-- The slope at the nontrivial fixed point is `2 - r`. -/
theorem logistic_slope_nontrivial {r : ℝ} (hr : r ≠ 0) :
    logisticSlope r (1 - r⁻¹) = 2 - r := by
  simp only [logisticSlope]
  field_simp
  ring

/-- Linear stability of the nontrivial fixed point: `|2 - r| < 1` is exactly
`1 < r < 3`, the period-doubling window's first edge. -/
theorem logistic_stable_iff {r : ℝ} (hr : 0 < r) :
    |logisticSlope r (1 - r⁻¹)| < 1 ↔ 1 < r ∧ r < 3 := by
  rw [logistic_slope_nontrivial hr.ne', abs_lt]
  constructor
  · intro h
    constructor <;> linarith [h.1, h.2]
  · intro h
    constructor <;> linarith [h.1, h.2]

/-- A fixed point is fixed by every iterate. -/
theorem logistic_iterate_fixed {r x : ℝ} (h : logistic r x = x) (n : ℕ) :
    (logistic r)^[n] x = x := by
  induction n with
  | zero => rfl
  | succ n ih => rw [Function.iterate_succ_apply', ih, h]

end Model
