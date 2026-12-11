# Lean 4 Formalization (verified)

Lean 4.35.0 is installed via elan. This project builds cleanly with `lake build`.

## Build

```bash
cd lean
lake build
```

## Files
- `Model/Ternary.lean` — ternary states, net-zero, theorems.
- `Model/Cusp.lean` — cusp bifurcation value, theorem.
- `Model/DarkEnergy.lean` — CPL w, rho ratio, delta; theorem.
- `Model/Playhead.lean` — index function.
- `Model/Erosion.lean` — erosion placeholder.
- `Model/Antithesis.lean` — involution vs contraction and nilpotent (`N² = 0`).
- `Model/Lattice.lean` — Boolean lattice laws for pole strings.
- `Model/InfoRecycling.lean` — finite entropy bookkeeping: permutation
  invariance, zero entropy after reset, the balanced erasure ledger, and a
  nonnegative Landauer bound.
- `Model/AIMath.lean` - finite function counts: agents, programs, automata,
  inputs, partial labelings, and Boolean hypotheses, associativity of
  composition, the automaton counts (`card_transition_tables`,
  `card_automata`) and word composition (`runTable_append`),
  soundness of modus ponens, the extensivity and monotonicity of a step
  (`subset_step`, `step_mono`), soundness of the inductive derivability
  relation (`derives_sound`), the equality between derivability and the finite
  iterates of the step (`derives_iff_mem_iterate`), the halving step
  (`halving_card`),
  truth-table extensionality (`hypothesis_ext`), the shattering count and its
  downward closure (`card_le_of_shatters`, `shatters_univ`, `shatters_mono`),
  and finite game trees:
  the value bounds (`le_value_max_of_mem`, `value_min_le_of_mem`), the
  constant value of a full tree (`value_full`), and its node and leaf
  counts (`nodeCount_full`, `leafCount_full`).
- `Model.lean` — library root imports.
- `Main.lean` — executable entry point.
