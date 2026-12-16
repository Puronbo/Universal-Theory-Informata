module

public import Mathlib

@[expose] public section

/-!
# Impedance: resonance and the vanishing reactance

The Python engine computes `resonance_w0 L C = 1 / sqrt (L * C)` and the series
RLC impedance `R + i (w L - 1 / (w C))` in floating point. A floating-point
`native_decide` check certifies the IEEE computation, not the real-number
statement. This module states the real-number facts:

* at `w = 1 / sqrt (L C)` the reactance `w L - 1 / (w C)` is zero;
* the series impedance is therefore real and equal to `R` at resonance;
* the resonance frequency satisfies `w ^ 2 * (L * C) = 1`.

These are standard facts about the series RLC circuit, not claims about
physical reality beyond the circuit model.
-/

namespace Model

/-- Resonant angular frequency `1 / sqrt (L C)`. -/
noncomputable def resonanceOmega (L C : ℝ) : ℝ := 1 / Real.sqrt (L * C)

/-- Series RLC impedance `R + i (w L - 1 / (w C))`. -/
noncomputable def seriesImpedance (R L C w : ℝ) : ℂ :=
  (R : ℂ) + ((w * L - 1 / (w * C) : ℝ) : ℂ) * Complex.I

/-- The resonance frequency squares to `1 / (L C)`. -/
theorem resonanceOmega_sq {L C : ℝ} (hL : 0 < L) (hC : 0 < C) :
    resonanceOmega L C ^ 2 * (L * C) = 1 := by
  have hLC : 0 < L * C := mul_pos hL hC
  have hs : Real.sqrt (L * C) ≠ 0 := by positivity
  have hs2 : Real.sqrt (L * C) ^ 2 = L * C := Real.sq_sqrt hLC.le
  simp only [resonanceOmega]
  field_simp
  nlinarith [hs2]

/-- The reactance vanishes at resonance. -/
theorem reactance_at_resonance {L C : ℝ} (hL : 0 < L) (hC : 0 < C) :
    resonanceOmega L C * L - 1 / (resonanceOmega L C * C) = 0 := by
  have hLC : 0 < L * C := mul_pos hL hC
  have hs : Real.sqrt (L * C) ≠ 0 := by positivity
  have hs2 : Real.sqrt (L * C) ^ 2 = L * C := Real.sq_sqrt hLC.le
  have hC0 : C ≠ 0 := hC.ne'
  simp only [resonanceOmega]
  field_simp
  nlinarith [hs2]

/-- At resonance the series impedance is real and equals the resistance. -/
theorem seriesImpedance_at_resonance {R L C : ℝ} (hL : 0 < L) (hC : 0 < C) :
    (seriesImpedance R L C (resonanceOmega L C)).re = R ∧
      (seriesImpedance R L C (resonanceOmega L C)).im = 0 := by
  have hx := reactance_at_resonance hL hC
  simp only [seriesImpedance, hx, Complex.ofReal_zero, zero_mul, add_zero,
    Complex.ofReal_re, Complex.ofReal_im]
  exact ⟨trivial, trivial⟩

end Model
