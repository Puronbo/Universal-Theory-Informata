# RESEARCH ROADMAP — Prioritized Next Steps

> Companion to `AXIOMS.md` §9. Each item has a concrete task and a success criterion.

---

## Tier 1 — Empirical (highest value, shortest horizon)

### R1. Fit \(\delta(t)\) to DESI DR2 posteriors
- **Task:** Use the DESI DR2 \(w_0,w_a\) covariance to compute \(\delta_{\rm norm}(z)\) with uncertainties; update `GROUNDING.md` §2.4.
- **Success:** \(\delta'_{\rm norm}(0)\) reported with 1σ; P1–P4 evaluated against real posteriors.
- **Tool:** `engine.delta_norm`, `check_predictions`.

### R2. Euclid first cosmology release (expected ~2026–2027)
- **Task:** Re-run P1–P4 against Euclid CLOE constraints; update falsifiability horizon.
- **Success:** `GROUNDING.md` §2.5 upgraded from forecast to measurement.
- **Tool:** `agent-reach` web search for Euclid releases.

### R3. Anisotropy test (Sarkar vs. Vincenzi)
- **Task:** Determine whether acceleration is directional; if so, extend A2.2 with a directional term.
- **Success:** Either A2.2 stands (isotropic) or a new axiom A2.6 (anisotropic canvas) is added.
- **Reference:** `HORIZON_FINDINGS.md`.

---

## Tier 2 — Formal (machine-checkable)

### R4. Formalize recursion operator \(f\)
- **Status:** **Done for the logistic family.** `lean/Model/Recursion.lean`
  defines `logistic r x = r x (1 - x)` and proves `logistic_fixed_iff` (the fixed
  points are exactly `0` and `1 - 1/r`), `logistic_iterate_fixed`,
  `logistic_slope_nontrivial` (the slope at the nontrivial point is `2 - r`), and
  `logistic_stable_iff` (linear stability is exactly `1 < r < 3`). The file also
  proves the Collatz spine identity for every `k`, so the two former
  `native_decide` instances are gone.
- **Task:** A complex family (Kené/Mandelbrot escape) is not formalized: escape
  radii are float decisions, and the exact Julia/Mandelbrot geometry is a much
  larger development.
- **Success:** `lake build` compiles the fixed-point theorem, which is not `rfl`
  or `native_decide`.

### R5. Prove erosion preserves net-zero in Lean
- **Status:** **Done for `List Int`.** `lean/Model/Erosion.lean` defines `erodePair`
  and proves `erodePair_sum`: if the list contains both `1` and `-1`, eroding one
  of each leaves the sum unchanged. The helper `sum_erase_of_mem` is derived from
  mathlib's `List.sum_erase` with `omega`; no `decide`-to-proposition detour is
  needed. Concrete cases are still checked with `native_decide`.
- **Task:** None for `List Int`. A `List Ternary` phrasing is redundant: `Ternary`
  maps to `Int` through `ternaryToInt`, so the integer statement is the general one.
- **Success:** `lake build` compiles `erodePair_sum` in `lean/Model/Erosion.lean`.

### R6. Upgrade Lean to mathlib
- **Status:** **Done.** `lean/lakefile.toml` depends on mathlib and `lake build`
  is clean at 18,000+ jobs. One defect surfaced later and was fixed: module-mode
  files imported mathlib privately and declared nothing `public`, so their
  theorems were invisible to importers. They now use `public import` plus
  `@[expose] public section`.
- **Task:** None; number-theory proofs are available.
- **Success:** `lake build` clean with mathlib; `import Model.Phase` resolves
  `phaseFactor`.

### R7. Meta-audit automation
- **Task:** Extend `validate_claims.py` to also check that every axiom has a cross-reference in `CONNECTIONS.md`. **Done**, and extended further: it now checks that every `lean/Model/<module>.lean` path cited in the docs exists and that every Lean-shaped theorem name cited beside it is a real declaration. Negative tests cover a renamed theorem and a missing module.
- **Success:** Script exits 0 on current repo; fails on a deliberately broken copy. Confirmed by `tests/test_audit.py`.

---

## Tier 3 — Conceptual (high risk, high reward)

### R8. Asymptotic-safety canvas
- **Task:** Identify the canvas (A2.3) with the UV fixed point of asymptotic safety; derive testable prediction for Higgs potential flatness.
- **Success:** New open question in `AXIOMS.md` §9 with a falsifiable signature.

### R9. Kené as recursion family
- **Task:** Formalize Kené self-similarity as a specific \(f\) for A5.1; connect to Mandelbrot/Julia sets.
- **Success:** A concrete \(f\) and its fixed-point structure documented.

### R10. Consciousness as stroboscopic alias
- **Task:** Extend A4.6 to argue that conscious "now" is the alias of continuous spatial action; identify the sample rate with neural frame rate.
- **Success:** A new axiom or open question with a measurable prediction.

---

## Tier 4 — Usability

### R11. Package and publish
- **Task:** Add `pyproject.toml`, build wheel, publish to PyPI (optional).
- **Success:** `pip install model` works locally.

### R12. Notebook demo
- **Task:** Create `demo.ipynb` combining simulate.py outputs and plots.
- **Success:** Notebook runs end-to-end.

---

## Tracking

Update `AXIOMS.md` §9 open questions as items are resolved. Re-run `validate_claims.py` and `python tests.py` after every change.
