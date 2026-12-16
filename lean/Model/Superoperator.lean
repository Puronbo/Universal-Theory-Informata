module

public import Mathlib

@[expose] public section

/-!
# Superoperator: the Liouvillian as a derivation

For a Hamiltonian `H` and an observable `A`, the Liouvillian is

    L_H(A) = [H, A] = H A - A H.

This file proves the algebraic facts behind the framework's
"operator for operators" reading:

* `L_H` is additive and satisfies the derivation law
  `L_H(AB) = L_H(A) B + A L_H(B)`;
* `L_H` is self-adjoint for the Hilbert–Schmidt inner product when `H` is
  self-adjoint;
* its kernel is exactly the commutant of `H`;
* the commutant is closed under sums and products, and contains `0` and `1`;
* the commutant operation is idempotent after one double commutant:
  `Comm(Comm(Comm(H))) = Comm(H)`.

These are finite-dimensional linear-algebra identities, not physical claims.
-/

namespace Model

variable {n : Type*} [Fintype n]
variable {R : Type*} [CommRing R]

/-- The Liouvillian superoperator `L_H(A) = H * A - A * H`. -/
def liouvillian (H A : Matrix n n R) : Matrix n n R := H * A - A * H

/-- The Hilbert–Schmidt inner product `⟨A, B⟩ = tr(Aᴴ B)`. -/
def hilbertSchmidt (A B : Matrix n n ℂ) : ℂ := (Matrix.conjTranspose A * B).trace

/-- The commutant of `H`: the matrices that commute with `H`. -/
def commutant (H : Matrix n n R) : Set (Matrix n n R) := {A | H * A = A * H}

/-- The centralizer of a set of matrices. -/
def centralizer (S : Set (Matrix n n R)) : Set (Matrix n n R) :=
  {A | ∀ B ∈ S, A * B = B * A}

/-- The commutant is the centralizer of the singleton. -/
theorem commutant_eq_centralizer (H : Matrix n n R) :
    commutant H = centralizer {H} := by
  ext A
  simp only [commutant, centralizer, Set.mem_ofPred_eq, Set.mem_singleton_iff, forall_eq]
  exact eq_comm

/-- `L_H` sends zero to zero. -/
theorem liouvillian_zero (H : Matrix n n R) : liouvillian H 0 = 0 := by
  simp [liouvillian]

/-- `L_H` is additive. -/
theorem liouvillian_add (H A B : Matrix n n R) :
    liouvillian H (A + B) = liouvillian H A + liouvillian H B := by
  simp only [liouvillian, mul_add, add_mul, sub_eq_add_neg]
  abel

/-- `L_H` is homogeneous over scalars. -/
theorem liouvillian_smul (H A : Matrix n n R) (c : R) :
    liouvillian H (c • A) = c • liouvillian H A := by
  simp only [liouvillian, Matrix.smul_mul, Matrix.mul_smul, smul_sub]

/-- `L_H` is a derivation: `L_H(AB) = L_H(A) B + A L_H(B)`. -/
theorem liouvillian_mul (H A B : Matrix n n R) :
    liouvillian H (A * B) = liouvillian H A * B + A * liouvillian H B := by
  simp only [liouvillian, mul_add, add_mul, sub_eq_add_neg]
  noncomm_ring

/-- A self-adjoint Hamiltonian makes the Liouvillian self-adjoint for the
Hilbert–Schmidt inner product. -/
theorem hilbertSchmidt_liouvillian_self_adjoint
    {H : Matrix n n ℂ} (hH : Matrix.conjTranspose H = H) (A B : Matrix n n ℂ) :
    hilbertSchmidt (liouvillian H A) B = hilbertSchmidt A (liouvillian H B) := by
  simp only [hilbertSchmidt, liouvillian, Matrix.conjTranspose_sub,
    Matrix.conjTranspose_mul, hH, Matrix.trace_sub, Matrix.mul_sub, Matrix.sub_mul]
  rw [Matrix.mul_assoc (Matrix.conjTranspose A) H B,
    Matrix.mul_assoc H (Matrix.conjTranspose A) B,
    Matrix.trace_mul_comm H (Matrix.conjTranspose A * B),
    Matrix.mul_assoc (Matrix.conjTranspose A) B H]

/-- The kernel of the Liouvillian is the commutant. -/
theorem liouvillian_eq_zero_iff (H A : Matrix n n R) :
    liouvillian H A = 0 ↔ A ∈ commutant H := by
  simp [liouvillian, commutant, sub_eq_zero]

/-- The commutant contains zero. -/
theorem zero_mem_commutant (H : Matrix n n R) : (0 : Matrix n n R) ∈ commutant H := by
  simp [commutant]

/-- The commutant contains the identity. -/
theorem one_mem_commutant [DecidableEq n] (H : Matrix n n R) :
    (1 : Matrix n n R) ∈ commutant H := by
  simp [commutant]

/-- The commutant is closed under addition. -/
theorem add_mem_commutant {H A B : Matrix n n R}
    (hA : A ∈ commutant H) (hB : B ∈ commutant H) : A + B ∈ commutant H := by
  simp only [commutant, Set.mem_ofPred_eq] at hA hB ⊢
  rw [mul_add, add_mul, hA, hB]

/-- The commutant is closed under negation. -/
theorem neg_mem_commutant {H A : Matrix n n R} (hA : A ∈ commutant H) :
    -A ∈ commutant H := by
  simp only [commutant, Set.mem_ofPred_eq] at hA ⊢
  rw [mul_neg, neg_mul, hA]

/-- The commutant is closed under multiplication: the product of two conserved
observables is conserved. -/
theorem mul_mem_commutant {H A B : Matrix n n R}
    (hA : A ∈ commutant H) (hB : B ∈ commutant H) : A * B ∈ commutant H := by
  simp only [commutant, Set.mem_ofPred_eq] at hA hB ⊢
  rw [← Matrix.mul_assoc, hA, Matrix.mul_assoc, hB, ← Matrix.mul_assoc]

/-- The double commutant contains the original matrix. -/
theorem mem_centralizer_centralizer (H : Matrix n n R) :
    H ∈ centralizer (centralizer {H}) := by
  intro B hB
  exact (hB H (by simp)).symm

/-- Taking the commutant three times returns the commutant: the double
commutant is idempotent. -/
theorem centralizer_triple (H : Matrix n n R) :
    centralizer (centralizer (centralizer {H})) = centralizer {H} := by
  ext A
  constructor
  · intro hA B hB
    have hBH : B = H := by simpa using hB
    rw [hBH]
    exact hA H (mem_centralizer_centralizer H)
  · intro hA B hB
    exact (hB A hA).symm

/-- The commutant form of the triple identity. -/
theorem commutant_triple (H : Matrix n n R) :
    centralizer (centralizer (commutant H)) = commutant H := by
  rw [commutant_eq_centralizer, centralizer_triple]

end Model
