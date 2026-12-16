module

public import Mathlib

/-!
# Möbius: fractional linear maps are matrix actions

`model/mobius.py` represents `z ↦ (a z + b) / (c z + d)` by its 2×2 matrix and
composes maps by multiplying matrices. This module proves that the
representation is faithful on the algebraic side:

* composition is matrix multiplication (`matApply_mul`);
* scaling the matrix by a nonzero scalar does not change the map
  (`matApply_smul`), which is why `Mobius.inverse` may use the adjugate;
* the reciprocal map `z ↦ 1/z` is `[[0, 1], [1, 0]]` (`inversionMat_apply`),
  its matrix squares to the identity (`inversionMat_mul_self`), and applying it
  twice returns the argument (`matApply_inversion_involution`);
* fixed points solve `c z² + (d − a) z − b = 0` (`matApply_fixed_iff`), which is
  the equation that `Mobius.fixed_points` solves numerically.

Lean's division is total, so `inversionMat_apply` holds at `z = 0` as well,
where both sides are `0`. The Python map raises at the pole instead; the
theorem is the totalized algebraic statement, not a claim about the Python
control flow.

These are standard facts about fractional linear maps, not physical claims.
-/

@[expose] public section

namespace Model

/-- The 2×2 matrix type over a field. -/
abbrev Mat2 (K : Type*) := Matrix (Fin 2) (Fin 2) K

variable {K : Type*} [Field K]

/-- Apply a 2×2 matrix as a fractional linear map `z ↦ (a z + b) / (c z + d)`. -/
def matApply (M : Mat2 K) (z : K) : K :=
  (M 0 0 * z + M 0 1) / (M 1 0 * z + M 1 1)

/-- The matrix `[[0, 1], [1, 0]]` of the reciprocal map `z ↦ 1/z`. -/
def inversionMat : Mat2 K := !![0, 1; 1, 0]

/-- Composition is matrix multiplication, away from the two poles. -/
theorem matApply_mul (M N : Mat2 K) (z : K)
    (hN : N 1 0 * z + N 1 1 ≠ 0)
    (hM : M 1 0 * matApply N z + M 1 1 ≠ 0) :
    matApply (M * N) z = matApply M (matApply N z) := by
  have hD : (N 1 0 * z + N 1 1) *
      (M 1 0 * ((N 0 0 * z + N 0 1) / (N 1 0 * z + N 1 1)) + M 1 1) ≠ 0 :=
    mul_ne_zero hN hM
  simp only [matApply, Matrix.mul_apply, Fin.sum_univ_two]
  field_simp [hD]
  ring

/-- Scaling the matrix by a nonzero scalar does not change the map. -/
theorem matApply_smul (c : K) (hc : c ≠ 0) (M : Mat2 K) (z : K) :
    matApply (c • M) z = matApply M z := by
  simp only [matApply, Matrix.smul_apply, smul_eq_mul]
  field_simp

/-- The reciprocal map is inversion. -/
theorem inversionMat_apply (z : K) :
    matApply (inversionMat : Mat2 K) z = z⁻¹ := by
  simp only [matApply, inversionMat, Matrix.cons_val', Matrix.cons_val_zero,
    Matrix.cons_val_one, Matrix.empty_val', Matrix.of_apply, zero_mul, zero_add,
    add_zero, one_mul, one_div]

/-- The reciprocal matrix squares to the identity. -/
theorem inversionMat_mul_self : (inversionMat : Mat2 K) * inversionMat = 1 := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [inversionMat, Matrix.mul_apply, Fin.sum_univ_two]

/-- The reciprocal is an involution. -/
theorem matApply_inversion_involution (z : K) :
    matApply (inversionMat : Mat2 K) (matApply (inversionMat : Mat2 K) z) = z := by
  rw [inversionMat_apply, inversionMat_apply, inv_inv]

/-- Fixed points are exactly the roots of `c z² + (d − a) z − b = 0`. -/
theorem matApply_fixed_iff (M : Mat2 K) (z : K)
    (h : M 1 0 * z + M 1 1 ≠ 0) :
    matApply M z = z ↔ M 1 0 * z ^ 2 + (M 1 1 - M 0 0) * z - M 0 1 = 0 := by
  rw [matApply, div_eq_iff h]
  constructor
  · intro hz
    have hsplit :
        M 1 0 * z ^ 2 + (M 1 1 - M 0 0) * z - M 0 1
          = z * (M 1 0 * z + M 1 1) - (M 0 0 * z + M 0 1) := by
      ring
    rw [hsplit, hz, sub_self]
  · intro hz
    have hsplit :
        M 0 0 * z + M 0 1
          = z * (M 1 0 * z + M 1 1)
            - (M 1 0 * z ^ 2 + (M 1 1 - M 0 0) * z - M 0 1) := by
      ring
    rw [hsplit, hz, sub_zero]

end Model
