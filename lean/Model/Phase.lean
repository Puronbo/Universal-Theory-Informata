module

public import Mathlib

/-!
# Phase: the unit circle, intensity, and the quotient by global phase

The framework's "imaginary part is active but hidden" language becomes ordinary
complex arithmetic:

* the unit phase `exp(i θ)` has intensity one;
* multiplying by a unit phase leaves the intensity `|z|^2` unchanged;
* equal nonzero intensity means the ratio has intensity one;
* intensity is the Pythagorean quadratic form and satisfies the parallelogram
  law;
* four quarter turns return the original amplitude.

These are standard complex-number identities, not physical claims.
-/

@[expose] public section

namespace Model

/-- The unit phase `exp(i θ)`. -/
noncomputable def phaseFactor (θ : ℝ) : ℂ := Complex.exp (θ * Complex.I)

/-- The observable intensity `|z|^2`. -/
def intensity (z : ℂ) : ℝ := Complex.normSq z

/-- One quarter turn: multiplication by `i`. -/
def quarterTurn (z : ℂ) : ℂ := Complex.I * z

/-- The unit phase has norm one. -/
theorem phaseFactor_norm (θ : ℝ) : ‖phaseFactor θ‖ = 1 := by
  simp [phaseFactor, Complex.exp_mul_I, Complex.norm_cos_add_sin_mul_I]

/-- The unit phase has intensity one. -/
theorem phaseFactor_normSq (θ : ℝ) : Complex.normSq (phaseFactor θ) = 1 := by
  rw [Complex.normSq_eq_norm_sq, phaseFactor_norm]
  norm_num

/-- The quarter turn is the unit phase at a quarter of a full turn. -/
theorem phaseFactor_quarter_turn : phaseFactor (Real.pi / 2) = Complex.I := by
  rw [phaseFactor, Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin,
    Real.cos_pi_div_two, Real.sin_pi_div_two]
  norm_num

/-- Global phase does not change intensity. -/
theorem intensity_globalPhase (θ : ℝ) (z : ℂ) :
    intensity (phaseFactor θ * z) = intensity z := by
  simp [intensity, Complex.normSq_mul, phaseFactor_normSq]

/-- Intensity is the Pythagorean form in the real and imaginary parts. -/
theorem intensity_pythagorean (z : ℂ) : intensity z = z.re ^ 2 + z.im ^ 2 := by
  simp [intensity, Complex.normSq_apply, sq]

/-- Intensity is a quadratic form: the parallelogram law. -/
theorem intensity_parallelogram (z w : ℂ) :
    intensity (z + w) + intensity (z - w) = 2 * intensity z + 2 * intensity w := by
  simp [intensity, Complex.normSq_add, Complex.normSq_sub]
  ring

/-- Equal nonzero intensities mean the ratio has intensity one. -/
theorem intensity_ratio_eq_one {z w : ℂ} (hw : w ≠ 0)
    (h : intensity z = intensity w) : intensity (z / w) = 1 := by
  rw [intensity, Complex.normSq_div]
  have hz : Complex.normSq z = Complex.normSq w := by simpa [intensity] using h
  rw [hz]
  exact div_self (by simpa [Complex.normSq_eq_zero] using hw)

/-- Four quarter turns return the original amplitude. -/
theorem quarterTurn_order_four (z : ℂ) :
    quarterTurn (quarterTurn (quarterTurn (quarterTurn z))) = z := by
  have h2 : (Complex.I : ℂ) ^ 2 = -1 := by
    rw [pow_two, Complex.I_mul_I]
  have h4 : (Complex.I : ℂ) ^ 4 = 1 := by
    rw [show (4 : ℕ) = 2 * 2 by norm_num, pow_mul, h2]
    norm_num
  simp only [quarterTurn]
  calc
    Complex.I * (Complex.I * (Complex.I * (Complex.I * z))) = Complex.I ^ 4 * z := by
      ring
    _ = 1 * z := by rw [h4]
    _ = z := one_mul z

/-- Conjugation keeps the real part. -/
theorem conjugate_re (z : ℂ) : (star z).re = z.re := by simp

/-- Conjugation flips the imaginary part. -/
theorem conjugate_im (z : ℂ) : (star z).im = -z.im := by simp

end Model
