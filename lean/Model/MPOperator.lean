module

public import Mathlib

/-!
# MP-operator: the discriminant is the discriminant

`model/mp_operator.py` classifies the characteristic equation

    alpha * r^2 - lam * r + beta = 0

by the sign of `mp_discriminant alpha beta lam = lam^2 - 4 alpha beta`, and
`mp_roots` returns `(lam ± sqrt Delta) / (2 alpha)`. This module proves that
the classification is the standard one:

* the engine's formula is mathlib's `discrim alpha (-lam) beta`
  (`mpDiscriminant_eq_discrim`);
* for real `alpha ≠ 0` the two returned values are exactly the roots
  (`mpRoots_eq`), with Vieta's sum and product (`mpRoots_vieta`);
* at `Delta = 0` the root is unique, so the `"critical"` label is the double
  root (`mpCritical_double_root`);
* at `Delta > 0` there are two distinct real roots, the `"overdamped"` case
  (`mpOverdamped_two_roots`);
* at `Delta < 0` there is no real root, which is why the engine returns a
  complex conjugate pair (`mpUnderdamped_no_real_root`).

The last theorem is the honest boundary of the float model: it says the real
polynomial has no real zero, not that `mp_roots` is wrong. The complex branch
is an extension of the same quadratic formula, and the module does not claim
that extension here.

These are standard facts about quadratics, not physical claims.
-/

@[expose] public section

namespace Model

/-- The engine's discriminant `lam^2 - 4 alpha beta`. -/
def mpDiscriminant (alpha beta lam : ℝ) : ℝ :=
  lam ^ 2 - 4 * alpha * beta

/-- The engine's discriminant is the discriminant of `alpha r^2 - lam r + beta`. -/
theorem mpDiscriminant_eq_discrim (alpha beta lam : ℝ) :
    mpDiscriminant alpha beta lam = discrim alpha (-lam) beta := by
  simp [mpDiscriminant, discrim]

/-- With `s^2 = Delta`, the two values `(lam ± s) / (2 alpha)` are the roots. -/
theorem mpRoots_eq {alpha beta lam s : ℝ} (halpha : alpha ≠ 0)
    (hs : mpDiscriminant alpha beta lam = s * s) (r : ℝ) :
    alpha * r ^ 2 - lam * r + beta = 0 ↔
      r = (lam + s) / (2 * alpha) ∨ r = (lam - s) / (2 * alpha) := by
  have hdisc : discrim alpha (-lam) beta = s * s := by
    rw [← mpDiscriminant_eq_discrim]
    exact hs
  rw [show alpha * r ^ 2 - lam * r + beta
      = alpha * (r * r) + (-lam) * r + beta by ring]
  simpa using quadratic_eq_zero_iff halpha hdisc r

/-- Vieta: the two roots sum to `lam / alpha` and multiply to `beta / alpha`. -/
theorem mpRoots_vieta {alpha beta lam s : ℝ} (halpha : alpha ≠ 0)
    (hs : mpDiscriminant alpha beta lam = s * s) :
    (lam + s) / (2 * alpha) + (lam - s) / (2 * alpha) = lam / alpha ∧
      (lam + s) / (2 * alpha) * ((lam - s) / (2 * alpha)) = beta / alpha := by
  constructor
  · field_simp
    ring
  · have hsq : s * s = lam ^ 2 - 4 * alpha * beta := by
      rw [← hs]
      simp [mpDiscriminant]
    field_simp
    nlinarith

/-- `Delta = 0` is the critical case: the root `lam / (2 alpha)` is unique. -/
theorem mpCritical_double_root {alpha beta lam : ℝ} (halpha : alpha ≠ 0)
    (h : mpDiscriminant alpha beta lam = 0) (r : ℝ) :
    alpha * r ^ 2 - lam * r + beta = 0 ↔ r = lam / (2 * alpha) := by
  have hzero : mpDiscriminant alpha beta lam = (0 : ℝ) * 0 := by
    rw [h]
    ring
  simpa using mpRoots_eq halpha hzero r

/-- `Delta > 0` is the overdamped case: two distinct real roots exist. -/
theorem mpOverdamped_two_roots {alpha beta lam : ℝ} (halpha : 0 < alpha)
    (h : 0 < mpDiscriminant alpha beta lam) :
    ∃ r1 r2 : ℝ, r1 ≠ r2 ∧
      alpha * r1 ^ 2 - lam * r1 + beta = 0 ∧
      alpha * r2 ^ 2 - lam * r2 + beta = 0 := by
  let s := Real.sqrt (mpDiscriminant alpha beta lam)
  have hsq : mpDiscriminant alpha beta lam = s * s := by
    simp only [s]
    nlinarith [Real.sq_sqrt h.le]
  have hspos : 0 < s := Real.sqrt_pos.mpr h
  refine ⟨(lam + s) / (2 * alpha), (lam - s) / (2 * alpha), ?_, ?_, ?_⟩
  · have hdiff : (lam + s) / (2 * alpha) - (lam - s) / (2 * alpha) = s / alpha := by
      field_simp
      ring
    intro hEq
    have hzero : s / alpha = 0 := by
      rw [← hdiff, hEq, sub_self]
    exact (div_ne_zero hspos.ne' halpha.ne') hzero
  · exact (mpRoots_eq halpha.ne' hsq _).mpr (Or.inl rfl)
  · exact (mpRoots_eq halpha.ne' hsq _).mpr (Or.inr rfl)

/-- `Delta < 0` is the underdamped case: the real polynomial has no real root.

`Delta < 0` already forces `alpha ≠ 0`, since `lam^2 >= 0`. -/
theorem mpUnderdamped_no_real_root {alpha beta lam : ℝ}
    (h : mpDiscriminant alpha beta lam < 0) (r : ℝ) :
    alpha * r ^ 2 - lam * r + beta ≠ 0 := by
  intro hroot
  have hsq : (2 * alpha * r - lam) ^ 2 = mpDiscriminant alpha beta lam := by
    have hkey : 4 * alpha * (alpha * r ^ 2 - lam * r + beta)
        = (2 * alpha * r - lam) ^ 2 - mpDiscriminant alpha beta lam := by
      simp only [mpDiscriminant]
      ring
    rw [hroot, mul_zero] at hkey
    linarith
  nlinarith [sq_nonneg (2 * alpha * r - lam)]

end Model
