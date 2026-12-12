module

import Mathlib

/-!
# AI and math: finite functions and finite counts

This file records the checkable finite statements behind `model/ai_math.py`
and `AI_MATH.md`:

* an agent is a function `α → β`, so there are `|β| ^ |α|` of them;
* endomorphism composition is associative;
* a program of length `n` over `k` symbols is a function `Fin n → Fin k`;
* a deterministic automaton has `n ^ (n * k) * 2 ^ n` instances on `n` states
  and `k` symbols with a fixed start state, and running a concatenation runs
  the pieces in order;
* the Myhill-Nerode quotient of an `n`-state automaton has at most `n` states;
* complementing the accepting set complements the accepted language;
* a deterministic Mealy machine has `(n * m) ^ (n * k)` tables on `n` states,
  `k` inputs, and `m` outputs, and its run emits one output per input symbol;
* a Boolean hypothesis on `n` features is a function `(Fin n → Bool) → Bool`;
* a class that shatters `m` inputs has at least `2^m` members; the full class
  shatters every set and shattering is downward closed;
* every formula derivable from a basis by an inductive modus-ponens relation is
  true under every valuation that satisfies the basis, and derivability is
  exactly membership in some finite iterate of the modus-ponens step;
* a finite game tree has a total backward-induction value, and a full binary
  tree of depth `d` has `2^(d+1) - 1` nodes and `2^d` leaves.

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

/-- A deterministic transition table on `n` states and `k` symbols. -/
abbrev TransitionTable (n k : ℕ) := Fin n × Fin k → Fin n

/-- The number of transition tables is `n ^ (n * k)`. -/
theorem card_transition_tables (n k : ℕ) :
    Fintype.card (TransitionTable n k) = n ^ (n * k) := by
  rw [Fintype.card_fun, Fintype.card_prod, Fintype.card_fin, Fintype.card_fin]

/-- The number of automata with a fixed start state is the number of transition
tables times the number of accepting sets: `n ^ (n * k) * 2 ^ n`. -/
theorem card_automata (n k : ℕ) :
    Fintype.card (TransitionTable n k × Finset (Fin n)) =
      n ^ (n * k) * 2 ^ n := by
  rw [Fintype.card_prod, card_transition_tables, Fintype.card_finset,
    Fintype.card_fin]

/-- Run a transition table from a state on a word. -/
def runTable (δ : TransitionTable n k) (q : Fin n) : List (Fin k) → Fin n
  | [] => q
  | a :: w => runTable δ (δ (q, a)) w

/-- Running a concatenation is running the pieces in order. -/
theorem runTable_append (δ : TransitionTable n k) (q : Fin n)
    (u v : List (Fin k)) :
    runTable δ q (u ++ v) = runTable δ (runTable δ q u) v := by
  induction u generalizing q with
  | nil => rfl
  | cons a u ih =>
      simp only [List.cons_append, runTable]
      exact ih (δ (q, a))

/-- A word is accepted from a state when the run ends in the accepting set. -/
def accepts (δ : TransitionTable n k) (F : Finset (Fin n)) (q : Fin n)
    (w : List (Fin k)) : Prop :=
  runTable δ q w ∈ F

/-- Complementing the accepting set complements acceptance. -/
theorem accepts_compl (δ : TransitionTable n k) (F : Finset (Fin n))
    (q : Fin n) (w : List (Fin k)) :
    accepts δ (Finset.univ \ F) q w ↔ ¬ accepts δ F q w := by
  simp [accepts]

/-- Right congruence: two states are Nerode-equivalent when no word separates
them by acceptance. -/
def Nerode (δ : TransitionTable n k) (F : Finset (Fin n)) (p q : Fin n) : Prop :=
  ∀ w : List (Fin k), (runTable δ p w ∈ F ↔ runTable δ q w ∈ F)

/-- Nerode equivalence is an equivalence relation. -/
def nerodeSetoid (δ : TransitionTable n k) (F : Finset (Fin n)) : Setoid (Fin n) where
  r := Nerode δ F
  iseqv :=
    ⟨fun _ _ => Iff.rfl,
     fun h w => (h w).symm,
     fun h₁ h₂ w => (h₁ w).trans (h₂ w)⟩

/-- The Myhill-Nerode quotient of a finite automaton has at most as many states
as the automaton itself. -/
theorem natCard_nerode_quotient_le (δ : TransitionTable n k) (F : Finset (Fin n)) :
    Nat.card (Quotient (nerodeSetoid δ F)) ≤ n := by
  calc
    Nat.card (Quotient (nerodeSetoid δ F)) ≤ Nat.card (Fin n) :=
      Nat.card_le_card_of_surjective Quotient.mk'' Quotient.mk''_surjective
    _ = n := Nat.card_fin n

/-- A Mealy table maps each `(state, input)` pair to a next state and an emitted
output: `Fin n × Fin k → Fin n × Fin m`. -/
abbrev MealyTable (n k m : ℕ) := Fin n × Fin k → Fin n × Fin m

/-- The number of Mealy tables is `(n * m) ^ (n * k)`. -/
theorem card_mealy_tables (n k m : ℕ) :
    Fintype.card (MealyTable n k m) = (n * m) ^ (n * k) := by
  rw [Fintype.card_fun]
  simp [Fintype.card_prod]

/-- The number of Mealy machines with a fixed start state is the number of
tables times the number of start states: `n * (n * m) ^ (n * k)`. -/
theorem card_mealy_machines (n k m : ℕ) :
    Fintype.card (Fin n × MealyTable n k m) = n * (n * m) ^ (n * k) := by
  rw [Fintype.card_prod, card_mealy_tables, Fintype.card_fin]

/-- Run a Mealy table from a state on a word, returning the final state and the
emitted output word. -/
def runMealy (τ : MealyTable n k m) (q : Fin n) :
    List (Fin k) → Fin n × List (Fin m)
  | [] => (q, [])
  | a :: w =>
      let step := τ (q, a)
      let rest := runMealy τ step.1 w
      (rest.1, step.2 :: rest.2)

/-- A Mealy run emits exactly one output symbol per input symbol. -/
theorem runMealy_output_length (τ : MealyTable n k m) (q : Fin n)
    (w : List (Fin k)) : (runMealy τ q w).2.length = w.length := by
  induction w generalizing q with
  | nil => rfl
  | cons a w ih =>
      simp [runMealy, ih]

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

/-- A concept class shatters `S` when every Boolean labeling of `S` is realized
by a member of the class. -/
def Shatters {n : ℕ} (C : Finset (Hypothesis n))
    (S : Finset (Fin n → Bool)) : Prop :=
  ∀ labeling : S → Bool, ∃ h ∈ C, ∀ x : S, h x.1 = labeling x

/-- A class that shatters `S` has at least `2 ^ |S|` members: the `2 ^ |S|`
labelings give distinct hypotheses. This is the counting half of the
Vapnik-Chervonenkis argument. -/
theorem card_le_of_shatters {n : ℕ} {C : Finset (Hypothesis n)}
    {S : Finset (Fin n → Bool)} (h : Shatters C S) :
    2 ^ S.card ≤ C.card := by
  classical
  let f : (S → Bool) → C := fun labeling =>
    ⟨Classical.choose (h labeling), (Classical.choose_spec (h labeling)).1⟩
  have hf : Function.Injective f := by
    intro a b hab
    funext x
    have hval : (f a).1 = (f b).1 := congrArg Subtype.val hab
    have ha := (Classical.choose_spec (h a)).2 x
    have hb := (Classical.choose_spec (h b)).2 x
    calc
      a x = (f a).1 x.1 := ha.symm
      _ = (f b).1 x.1 := by rw [hval]
      _ = b x := hb
  have hcard := Fintype.card_le_of_injective f hf
  simpa [f, Fintype.card_fun] using hcard

/-- The full truth-table class shatters every set of inputs. -/
theorem shatters_univ {n : ℕ} (S : Finset (Fin n → Bool)) :
    Shatters (Finset.univ : Finset (Hypothesis n)) S := by
  intro labeling
  refine ⟨fun x => if hx : x ∈ S then labeling ⟨x, hx⟩ else false, Finset.mem_univ _, ?_⟩
  intro x
  simp [x.2]

/-- Shattering is downward closed: a subset of a shattered set is shattered. -/
theorem shatters_mono {n : ℕ} {C : Finset (Hypothesis n)}
    {S T : Finset (Fin n → Bool)} (h : Shatters C S) (hTS : T ⊆ S) :
    Shatters C T := by
  intro labeling
  obtain ⟨concept, hmem, hagree⟩ :=
    h (fun x => if hx : x.1 ∈ T then labeling ⟨x.1, hx⟩ else false)
  refine ⟨concept, hmem, ?_⟩
  intro x
  have := hagree ⟨x.1, hTS x.2⟩
  simpa [x.2] using this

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

/-- The inductive derivability relation generated by the basis and modus
ponens. -/
inductive Derives (basis : Finset Formula) : Formula → Prop
  | premise {f : Formula} : f ∈ basis → Derives basis f
  | mp {a b c : Formula} :
      Derives basis a → Derives basis b → ModusPonens a b c → Derives basis c

/-- Every derivable formula is true under every valuation that satisfies the
basis: the proof system is sound. -/
theorem derives_sound {basis : Finset Formula} {v : String → Bool}
    (h : ∀ f ∈ basis, eval v f = true) :
    ∀ {target : Formula}, Derives basis target → eval v target = true := by
  intro target htarget
  induction htarget with
  | premise hf => exact h _ hf
  | mp ha hb hmp iha ihb => exact mp_sound iha ihb hmp

/-- One forward-chaining step preserves derivability. -/
theorem step_derives {basis S : Finset Formula}
    (h : ∀ f ∈ S, Derives basis f) : ∀ f ∈ step S, Derives basis f := by
  intro f hf
  simp only [step, Finset.mem_union, Finset.mem_biUnion] at hf
  rcases hf with hf | ⟨g, hg, hfg⟩
  · exact h f hf
  · cases g with
    | var s => simp at hfg
    | impl a b =>
        by_cases ha : a ∈ S
        · simp only [ha, ite_true, Finset.mem_singleton] at hfg
          exact hfg ▸ Derives.mp (h a ha) (h (impl a b) hg) (Or.inl rfl)
        · simp [ha] at hfg

/-- Every member of every finite iterate of `step` is derivable. -/
theorem derives_of_mem_iterate {basis : Finset Formula} :
    ∀ (k : ℕ) {f : Formula}, f ∈ step^[k] basis → Derives basis f := by
  intro k
  induction k with
  | zero =>
      intro f hf
      simpa using (Derives.premise (basis := basis) hf)
  | succ k ih =>
      intro f hf
      rw [Function.iterate_succ_apply'] at hf
      exact step_derives (fun g hg => ih hg) f hf

/-- One more step contains the previous iterate. -/
theorem iterate_subset_succ (S : Finset Formula) (k : ℕ) :
    step^[k] S ⊆ step^[k + 1] S := by
  induction k with
  | zero => simpa using subset_step S
  | succ k ih =>
      rw [Function.iterate_succ_apply', Function.iterate_succ_apply']
      exact step_mono ih

/-- Iterates grow monotonically with the number of steps. -/
theorem iterate_mono (S : Finset Formula) {i j : ℕ} (h : i ≤ j) :
    step^[i] S ⊆ step^[j] S := by
  obtain ⟨d, rfl⟩ := Nat.exists_eq_add_of_le h
  clear h
  induction d with
  | zero => exact subset_rfl
  | succ d ih =>
      rw [Nat.add_succ]
      exact fun x hx => iterate_subset_succ S (i + d) (ih hx)

/-- A modus-ponens conclusion is present after one step. -/
theorem mem_step_of_mp {S : Finset Formula} {a b c : Formula}
    (ha : a ∈ S) (hb : b ∈ S) (h : ModusPonens a b c) : c ∈ step S := by
  rcases h with h | h
  · subst h
    simp only [step, Finset.mem_union, Finset.mem_biUnion]
    exact Or.inr ⟨impl a c, hb, by simp [ha]⟩
  · subst h
    simp only [step, Finset.mem_union, Finset.mem_biUnion]
    exact Or.inr ⟨impl b c, ha, by simp [hb]⟩

/-- Every derivable formula occurs in some finite iterate of `step`. -/
theorem mem_iterate_of_derives {basis : Finset Formula} {f : Formula}
    (h : Derives basis f) : ∃ k, f ∈ step^[k] basis := by
  induction h with
  | premise hf => exact ⟨0, by simpa using hf⟩
  | mp ha hb hmp iha ihb =>
      obtain ⟨i, hi⟩ := iha
      obtain ⟨j, hj⟩ := ihb
      refine ⟨max i j + 1, ?_⟩
      rw [Function.iterate_succ_apply']
      exact mem_step_of_mp
        (iterate_mono basis (Nat.le_max_left i j) hi)
        (iterate_mono basis (Nat.le_max_right i j) hj) hmp

/-- The inductive derivability relation is exactly the union of the finite
iterates of `step`: forward chaining and derivability agree. -/
theorem derives_iff_mem_iterate {basis : Finset Formula} {f : Formula} :
    Derives basis f ↔ ∃ k, f ∈ step^[k] basis :=
  ⟨mem_iterate_of_derives, fun ⟨k, hk⟩ => derives_of_mem_iterate k hk⟩

end Formula

/-- A wrong majority guess eliminates at least half of the version space:
if the eliminated set has at least half the members, the survivors are at most
half. -/
theorem halving_card {α : Type*} [DecidableEq α] (V bad : Finset α)
    (hsub : bad ⊆ V) (h : V.card ≤ 2 * bad.card) :
    2 * (V \ bad).card ≤ V.card := by
  have hcard := Finset.card_sdiff_of_subset hsub
  omega

/-! ## Finite game trees

A perfect-information game tree with integer payoffs to Max. Backward
induction (`Game.value`) and the node/leaf counts are total functions on a
finite inductive type. -/

/-- A finite deterministic game tree with integer payoffs to Max. -/
inductive Game where
  | leaf : Int → Game
  | maxNode : Game → List Game → Game
  | minNode : Game → List Game → Game
  deriving Repr

namespace Game

mutual
  /-- Backward induction: Max takes the maximum, Min the minimum. -/
  def value : Game → Int
    | leaf p => p
    | maxNode c cs => maxAcc (value c) cs
    | minNode c cs => minAcc (value c) cs

  /-- Fold a maximum over the remaining children. -/
  def maxAcc (init : Int) : List Game → Int
    | [] => init
    | g :: gs => maxAcc (max init (value g)) gs

  /-- Fold a minimum over the remaining children. -/
  def minAcc (init : Int) : List Game → Int
    | [] => init
    | g :: gs => minAcc (min init (value g)) gs
end

@[simp] theorem value_leaf (p : Int) : value (leaf p) = p := rfl

@[simp] theorem value_maxNode_nil (c : Game) : value (maxNode c []) = value c := rfl

@[simp] theorem value_minNode_nil (c : Game) : value (minNode c []) = value c := rfl

/-- The maximum fold never drops below its initial value. -/
theorem le_maxAcc (init : Int) (l : List Game) : init ≤ maxAcc init l := by
  induction l generalizing init with
  | nil => simp [maxAcc]
  | cons g gs ih =>
      simp only [maxAcc]
      exact le_trans (le_max_left init (value g)) (ih (max init (value g)))

/-- Every member of the list is at most the maximum fold. -/
theorem le_maxAcc_of_mem {init : Int} {g : Game} {l : List Game}
    (hg : g ∈ l) : value g ≤ maxAcc init l := by
  induction l generalizing init with
  | nil => simp at hg
  | cons d ds ih =>
      simp only [maxAcc]
      rcases List.mem_cons.mp hg with h | hg
      · rw [h]
        exact le_trans (le_max_right init (value d)) (le_maxAcc (max init (value d)) ds)
      · exact ih hg

/-- The value of a Max node is at least the value of its first child. -/
theorem le_value_max_head (c : Game) (cs : List Game) :
    value c ≤ value (maxNode c cs) := by
  simp only [value]
  exact le_maxAcc (value c) cs

/-- The value of a Max node is at least the value of every child. -/
theorem le_value_max_of_mem {c d : Game} {cs : List Game} (hd : d ∈ c :: cs) :
    value d ≤ value (maxNode c cs) := by
  rcases List.mem_cons.mp hd with h | hd
  · rw [h]
    exact le_value_max_head c cs
  · simp only [value]
    exact le_maxAcc_of_mem hd

/-- The minimum fold never rises above its initial value. -/
theorem minAcc_le (init : Int) (l : List Game) : minAcc init l ≤ init := by
  induction l generalizing init with
  | nil => simp [minAcc]
  | cons g gs ih =>
      simp only [minAcc]
      exact le_trans (ih (min init (value g))) (min_le_left init (value g))

/-- Every member of the list is at least the minimum fold. -/
theorem minAcc_le_of_mem {init : Int} {g : Game} {l : List Game}
    (hg : g ∈ l) : minAcc init l ≤ value g := by
  induction l generalizing init with
  | nil => simp at hg
  | cons d ds ih =>
      simp only [minAcc]
      rcases List.mem_cons.mp hg with h | hg
      · rw [h]
        exact le_trans (minAcc_le (min init (value d)) ds) (min_le_right init (value d))
      · exact ih hg

/-- The value of a Min node is at most the value of its first child. -/
theorem value_min_le_head (c : Game) (cs : List Game) :
    value (minNode c cs) ≤ value c := by
  simp only [value]
  exact minAcc_le (value c) cs

/-- The value of a Min node is at most the value of every child. -/
theorem value_min_le_of_mem {c d : Game} {cs : List Game} (hd : d ∈ c :: cs) :
    value (minNode c cs) ≤ value d := by
  rcases List.mem_cons.mp hd with h | hd
  · rw [h]
    exact value_min_le_head c cs
  · simp only [value]
    exact minAcc_le_of_mem hd

/-- A full binary tree of Max nodes with every leaf at `p`. -/
def full : Nat → Int → Game
  | 0, p => leaf p
  | d + 1, p => maxNode (full d p) [full d p]

/-- Every leaf has the same payoff, so backward induction returns it. -/
theorem value_full (d : Nat) (p : Int) : value (full d p) = p := by
  induction d with
  | zero => rfl
  | succ d ih =>
      simp [full, value, maxAcc, ih]

mutual
  /-- Number of nodes, counting leaves. -/
  def nodeCount : Game → Nat
    | leaf _ => 1
    | maxNode c cs => 1 + nodeCount c + nodeCounts cs
    | minNode c cs => 1 + nodeCount c + nodeCounts cs

  def nodeCounts : List Game → Nat
    | [] => 0
    | g :: gs => nodeCount g + nodeCounts gs
end

mutual
  /-- Number of leaves. -/
  def leafCount : Game → Nat
    | leaf _ => 1
    | maxNode c cs => leafCount c + leafCounts cs
    | minNode c cs => leafCount c + leafCounts cs

  def leafCounts : List Game → Nat
    | [] => 0
    | g :: gs => leafCount g + leafCounts gs
end

/-- A full binary tree of depth `d` has `2^(d+1) - 1` nodes. -/
theorem nodeCount_full (d : Nat) (p : Int) :
    nodeCount (full d p) = 2 ^ (d + 1) - 1 := by
  induction d with
  | zero => simp [full, nodeCount]
  | succ d ih =>
      simp [full, nodeCount, nodeCounts, ih]
      have hpow : 2 ^ (d + 1 + 1) = 2 ^ (d + 1) * 2 := by
        rw [Nat.pow_succ]
      have ht : 0 < 2 ^ (d + 1) := Nat.pow_pos (by norm_num)
      rw [hpow]
      omega

/-- A full binary tree of depth `d` has `2^d` leaves. -/
theorem leafCount_full (d : Nat) (p : Int) :
    leafCount (full d p) = 2 ^ d := by
  induction d with
  | zero => simp [full, leafCount]
  | succ d ih =>
      simp [full, leafCount, leafCounts, ih]
      have hpow : 2 ^ (d + 1) = 2 ^ d * 2 := by
        rw [Nat.pow_succ]
      omega

end Game

end Model
