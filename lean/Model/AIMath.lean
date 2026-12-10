module

import Mathlib

/-!
# AI and math: finite functions and finite counts

This file records the checkable finite statements behind `model/ai_math.py`
and `AI_MATH.md`:

* an agent is a function `α → β`, so there are `|β| ^ |α|` of them;
* endomorphism composition is associative;
* a program of length `n` over `k` symbols is a function `Fin n → Fin k`;
* a Boolean hypothesis on `n` features is a function `(Fin n → Bool) → Bool`.

The identity of "AI" and "mathematics" is an interpretation, not a formal
claim.
-/

namespace Model

open BigOperators

/-- The number of deterministic agents from `α` to `β`. -/
theorem card_agents {α β : Type*} [DecidableEq α] [Fintype α] [Fintype β] :
    Fintype.card (α → β) = Fintype.card β ^ Fintype.card α :=
  Fintype.card_fun

/-- Composition of endomorphisms is associative. -/
theorem compose_assoc {α : Type*} (f g h : α → α) :
    (f ∘ g) ∘ h = f ∘ (g ∘ h) :=
  rfl

/-- A program of length `n` over `k` symbols. -/
abbrev Program (k n : ℕ) := Fin n → Fin k

/-- The number of programs of length `n` over `k` symbols is `k ^ n`. -/
theorem card_programs (k n : ℕ) :
    Fintype.card (Program k n) = k ^ n := by
  rw [Fintype.card_fun]
  simp

/-- A Boolean hypothesis on `n` features. -/
abbrev Hypothesis (n : ℕ) := (Fin n → Bool) → Bool

/-- The number of inputs on `n` Boolean features is `2^n`: one labeled sample
per input identifies a truth table. -/
theorem card_inputs (n : ℕ) : Fintype.card (Fin n → Bool) = 2 ^ n := by
  rw [Fintype.card_fun]
  simp

/-- A partial labeling of the inputs: `none` is unrevealed. -/
abbrev PartialLabeling (n : ℕ) := Fin n → Option Bool

/-- The number of partial labelings is `3 ^ n`: each input is unrevealed,
revealed `false`, or revealed `true`. -/
theorem card_partial_labelings (n : ℕ) :
    Fintype.card (PartialLabeling n) = 3 ^ n := by
  rw [Fintype.card_fun]
  simp

/-- The number of Boolean hypotheses on `n` features is `2 ^ (2 ^ n)`. -/
theorem card_hypotheses (n : ℕ) :
    Fintype.card (Hypothesis n) = 2 ^ (2 ^ n) := by
  rw [Fintype.card_fun]
  simp

/-- Two hypotheses that agree on every input are equal. Once all `2^n`
values are fixed, the truth table is determined. -/
theorem hypothesis_ext {n : ℕ} {h₁ h₂ : Hypothesis n}
    (h : ∀ x, h₁ x = h₂ x) : h₁ = h₂ :=
  funext h

/-- Propositional formulas over a string alphabet. -/
inductive Formula where
  | var : String → Formula
  | impl : Formula → Formula → Formula
deriving DecidableEq, Repr

namespace Formula

/-- Evaluation under a Boolean valuation. -/
def eval (v : String → Bool) : Formula → Bool
  | var s => v s
  | impl a b => !eval v a || eval v b

/-- Modus ponens: `c` follows from `a` and `b` when one is `a → c`. -/
def ModusPonens (a b c : Formula) : Prop :=
  b = impl a c ∨ a = impl b c

/-- Modus ponens preserves truth under every valuation. -/
theorem mp_sound {v : String → Bool} {a b c : Formula}
    (ha : eval v a = true) (hb : eval v b = true) (h : ModusPonens a b c) :
    eval v c = true := by
  rcases h with h | h
  · subst h
    simp [eval, ha] at hb
    exact hb
  · subst h
    simp [eval, hb] at ha
    exact ha

/-- One modus-ponens step: add every conclusion whose implication and
antecedent are both present. -/
def step (S : Finset Formula) : Finset Formula :=
  S ∪ S.biUnion fun f =>
    match f with
    | var _ => ∅
    | impl a b => if a ∈ S then {b} else ∅

/-- A step keeps every formula that was already present. -/
theorem subset_step (S : Finset Formula) : S ⊆ step S := by
  intro x hx
  exact Finset.mem_union_left _ hx

/-- A step is monotone in the set of known formulas. -/
theorem step_mono {S T : Finset Formula} (h : S ⊆ T) : step S ⊆ step T := by
  intro x hx
  simp only [step, Finset.mem_union, Finset.mem_biUnion] at hx ⊢
  rcases hx with hx | ⟨f, hf, hx⟩
  · exact Or.inl (h hx)
  · refine Or.inr ⟨f, h hf, ?_⟩
    cases f with
    | var s => simp at hx
    | impl a b =>
        by_cases ha : a ∈ S
        · simp only [ha, ite_true, Finset.mem_singleton] at hx
          simp [h ha, hx]
        · simp [ha] at hx

end Formula

/-- A wrong majority guess eliminates at least half of the version space:
if the eliminated set has at least half the members, the survivors are at most
half. -/
theorem halving_card {α : Type*} [DecidableEq α] (V bad : Finset α)
    (hsub : bad ⊆ V) (h : V.card ≤ 2 * bad.card) :
    2 * (V \ bad).card ≤ V.card := by
  have hcard := Finset.card_sdiff_of_subset hsub
  omega

end Model
