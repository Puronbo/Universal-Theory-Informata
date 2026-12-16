module

public import Mathlib

@[expose] public section

/-!
# Information recycling: finite entropy bookkeeping

This file records the checkable finite statements behind
`model/info_recycling.py` and `DEATH_RECYCLING.md`:

* a permutation relabels outcomes and leaves Shannon entropy unchanged;
* a reset sends the subsystem entropy to zero;
* the reset ledger puts the erased entropy into the environment;
* Landauer's energy is nonnegative for nonnegative temperature and bits.

The "death" reading is an interpretation, not a formal claim.
-/

namespace Model

open BigOperators

variable {α : Type*} [Fintype α]

/-- Shannon entropy in natural units, with `Real.log 0 = 0`. -/
noncomputable def shannonEntropy (p : α → ℝ) : ℝ :=
  -∑ i, p i * Real.log (p i)

/-- A permutation relabels the outcomes and leaves entropy unchanged. -/
theorem shannonEntropy_perm (p : α → ℝ) (e : Equiv.Perm α) :
    shannonEntropy (p ∘ e) = shannonEntropy p := by
  unfold shannonEntropy
  congr 1
  simpa [Function.comp] using
    (Equiv.sum_comp e (fun i => p i * Real.log (p i)))

/-- Reset the subsystem to the single outcome `j`. -/
def reset [DecidableEq α] (j : α) : α → ℝ := fun i => if i = j then 1 else 0

/-- A reset has zero entropy. -/
theorem shannonEntropy_reset [DecidableEq α] (j : α) : shannonEntropy (reset j) = 0 := by
  unfold shannonEntropy reset
  simp

/-- Entropy is nonnegative for a distribution with values in `[0, 1]`. -/
theorem shannonEntropy_nonneg (p : α → ℝ) (hp0 : ∀ i, 0 ≤ p i) (hp1 : ∀ i, p i ≤ 1) :
    0 ≤ shannonEntropy p := by
  unfold shannonEntropy
  rw [neg_nonneg]
  refine Finset.sum_nonpos ?_
  intro i _
  have hlog : Real.log (p i) ≤ 0 :=
    Real.log_nonpos (hp0 i) (hp1 i)
  exact mul_nonpos_of_nonneg_of_nonpos (hp0 i) hlog

/-- The entropy ledger for one reset. -/
structure ErasureLedger where
  /-- Subsystem entropy before the reset. -/
  before : ℝ
  /-- Subsystem entropy after the reset. -/
  after : ℝ
  /-- Entropy carried by the environment. -/
  environment : ℝ

/-- The reset ledger: subsystem entropy moves to the environment. -/
noncomputable def erasureLedger (p : α → ℝ) : ErasureLedger :=
  { before := shannonEntropy p, after := 0, environment := shannonEntropy p }

/-- The ledger is balanced: the post-reset total equals the initial entropy. -/
theorem erasureLedger_total (p : α → ℝ) :
    (erasureLedger p).after + (erasureLedger p).environment = (erasureLedger p).before := by
  simp [erasureLedger]

/-- The environment term covers the erased subsystem entropy. -/
theorem erasureLedger_covers (p : α → ℝ) :
    (erasureLedger p).before ≤ (erasureLedger p).environment := by
  simp [erasureLedger]

/-- The environment term is nonnegative for a distribution in `[0, 1]`. -/
theorem erasureLedger_nonneg (p : α → ℝ) (hp0 : ∀ i, 0 ≤ p i) (hp1 : ∀ i, p i ≤ 1) :
    0 ≤ (erasureLedger p).environment :=
  shannonEntropy_nonneg p hp0 hp1

/-- Landauer's lower bound in energy units. -/
noncomputable def landauerEnergy (kB T bits : ℝ) : ℝ := kB * T * Real.log 2 * bits

/-- Landauer's energy is nonnegative when temperature and bits are nonnegative. -/
theorem landauerEnergy_nonneg {kB T bits : ℝ} (hk : 0 ≤ kB) (hT : 0 ≤ T) (hb : 0 ≤ bits) :
    0 ≤ landauerEnergy kB T bits := by
  unfold landauerEnergy
  have hlog : 0 ≤ Real.log 2 := Real.log_nonneg (by norm_num)
  exact mul_nonneg (mul_nonneg (mul_nonneg hk hT) hlog) hb

end Model
