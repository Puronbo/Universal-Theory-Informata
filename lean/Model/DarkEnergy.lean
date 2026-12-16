module

public import Mathlib

@[expose] public section

/-!
# Dark energy: the CPL equation of state

`wCpl` is the floating-point version of the CPL parametrisation
`w(a) = w0 + wa * (1 - a)` that the engine uses. The float theorems are
executable parity checks on the IEEE computation. The real-number statements
below carry the actual content: at `a = 1` the parameter is `w0`, and the
cosmological-constant point `w0 = -1, wa = 0` is `w = -1` at every scale
factor.

The density ratio is kept in floating point: it involves a real power, and its
exact analysis is outside this module's scope.
-/

namespace Model

/-- Floating-point CPL equation of state. -/
def wCpl (a w0 wa : Float) : Float :=
  w0 + wa * (1.0 - a)

/-- Floating-point CPL density ratio. -/
def rhoLambdaRatio (z w0 wa : Float) : Float :=
  (1.0 + z) ^ (3.0 * (1.0 + w0 + wa)) *
    Float.exp (-3.0 * wa * z / (1.0 + z))

/-- Floating-point normalised density deviation. -/
def deltaNorm (z w0 wa : Float) : Float :=
  rhoLambdaRatio z w0 wa - 1.0

/-- Float parity check: the cosmological-constant point at `a = 1`. -/
theorem wCpl_lambda : wCpl 1 (-1) 0 = -1 := by
  native_decide

/-- Real CPL equation of state `w(a) = w0 + wa * (1 - a)`. -/
noncomputable def wCplReal (w0 wa a : ℝ) : ℝ := w0 + wa * (1 - a)

/-- Today (`a = 1`) the CPL parameter is `w0`. -/
theorem wCplReal_at_one (w0 wa : ℝ) : wCplReal w0 wa 1 = w0 := by
  simp [wCplReal]

/-- The cosmological-constant point `w0 = -1, wa = 0` is `-1` at every `a`. -/
theorem wCplReal_lambda (a : ℝ) : wCplReal (-1) 0 a = -1 := by
  simp [wCplReal]

end Model
