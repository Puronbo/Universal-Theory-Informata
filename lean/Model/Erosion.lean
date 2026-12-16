module

public import Mathlib

@[expose] public section

namespace Model

-- Erosion (A7.4): net-zero preservation.
-- `erodeOne` is the concrete one-step eroder; `erodePair` removes one `-1` and
-- one `1`. The general sum law is `erodePair_sum`: it holds exactly when both
-- values are present, which is the condition net-zero bookkeeping assumes.

/-- Remove one `-1` and one `1`. -/
def erodeOne (xs : List Int) : List Int :=
  (xs.erase (-1)).erase 1

/-- Alias used by the net-zero statement: remove one negative and one positive. -/
def erodePair (xs : List Int) : List Int := erodeOne xs

/-- Erasing a present element subtracts it from the sum. -/
theorem sum_erase_of_mem {l : List Int} {a : Int} (h : a ∈ l) :
    (l.erase a).sum = l.sum - a := by
  have h' := List.sum_erase h
  omega

/-- Net-zero preservation: eroding a pair from a list that contains both `1`
and `-1` leaves the sum unchanged. -/
theorem erodePair_sum {l : List Int} (h1 : (1 : Int) ∈ l) (hm : (-1 : Int) ∈ l) :
    (erodePair l).sum = l.sum := by
  have h1' : (1 : Int) ∈ l.erase (-1) := by
    rw [List.mem_erase_of_ne (by norm_num)]
    exact h1
  have e1 : (l.erase (-1)).sum = l.sum - (-1) := sum_erase_of_mem hm
  have e2 : ((l.erase (-1)).erase 1).sum = (l.erase (-1)).sum - 1 :=
    sum_erase_of_mem h1'
  simp only [erodePair, erodeOne]
  omega

theorem erodeOne_example : erodeOne [1, -1, 2] = [2] := by
  native_decide

theorem listSum_pos_neg : ([1, -1] : List Int).sum = 0 := by
  simp

theorem listSum_eroded : ([0, 0] : List Int).sum = 0 := by
  simp

theorem erosion_preserves_example : ([1, -1] : List Int).sum = ([0, 0] : List Int).sum := by
  simp

theorem erodePair_sum_example :
    (erodePair [1, 5, -1] : List Int).sum = ([1, 5, -1] : List Int).sum := by
  native_decide

end Model
