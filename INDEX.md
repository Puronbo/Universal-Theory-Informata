# INDEX — Complete File Inventory

## Documentation
- `AXIOMS.md` — numbered axiom set (A0–A14) + dependency map + open questions
- `GROUNDING.md` — empirical anchors (DESI/Euclid dark energy)
- `FOLDING_CALIBRATION.md` — Folding Calculus "dark side" lessons
- `LORE_CALIBRATION.md` — L.O.R.E. 0/0 singularity calibration
- `PUNO_BOOK_CALIBRATION.md` — Book of Puno fold philosophy
- `CONNECTIONS.md` — model ↔ governing laws of nature
- `HORIZON_FINDINGS.md` — cosmic horizons + acceleration controversy
- `STROBOSCOPIC.md` — stroboscopic principle across domains
- `PRIZED_PROBLEMS.md` — honest audit of Millennium problems
- `MILLENNIUM_INTEGRATION.md` — seven prized problems as finite loop
- `RESEARCH_ROADMAP.md` — 12 prioritized research items
- `SELF_LOOPING_MATRIX.md` — cosmic pixel → imaginary realm
- `ASYMPTOTIC_SAFETY.md` — asymptotic-safety candidate
- `KENÉ_RECURSION.md` — Kené recursion candidate
- `CONSCIOUSNESS_ALIAS.md` — consciousness as stroboscopic alias
- `COMPLETED_COSMOS.md` — self-generating fluid machine
- `THEORY_OF_EVERYTHING.md` — definitive ToE statement
- `GUIDE.md` — complete guide
- `GLOSSARY.md` — formal definitions
- `CROSSREF.md` — axiom cross-reference index
- `README.md` — project overview
- `IMAGINARY_UNIVERSE.md` — audit of the attached imaginary-universe analysis
- `BECOMING_ONE.md` — audit of the "becoming one" passage: commutator residue, instability, and resolvent poles
- `SPACEBAR.md` — candidate parameters of the press: proper time, phase, ticks, mass shell, and the rejected free knob
- `PRESSING.md` — five-thesis mutual-press audit: Page–Wootters, GPS, de Sitter, Connes, and thermal time
- `VACUUM_INFO.md` — what “nothing” can hold: information bounds, erasure cost, squeezed-vacuum entanglement, and no-signaling
- `ZERO_AND_HOLES.md` — zero as reference, \(0/0\) as underdetermination, numbers as conditioned values, the inward/outward duality, and what a hole is
- `TOPOLOGY_EXPERIMENTS.md` — two measured experiments: cache reuse-distance persistence versus LRU capacity, and latent-hole persistence as an OOD diagnostic
- `FOLD_CORPUS.md` — the exact core of the Fold corpus, the independent numerical audit, and the exact/reformulation/rhyme boundary
- `PUNCTURE_RESOLUTION.md` — the cap/puncture ledger on a finite lattice: Euler characteristic, hole depth, and the resolution limit
- `STEP_EXPANSION.md` — one-step division by \(n/n^n\), the hyperfactorial product, a rigorous additive enclosure, and the exact/reformulation boundary
- `PI_INTERSECTION.md` — Archimedes' nested rational intervals, their rigorous square-root bounds, and \(\pi\) as the intersection \(\{\pi\}\)
- `DEATH_RECYCLING.md` — finite information bookkeeping: permutation invariance, erasure into the environment, Landauer's bound, and the data-processing split

## Code
- `model/` — 48 Python modules (engine)
- `tests/` — 52 test files (1246 tests)
- `lean/` — Lean 4 math core (18 modules, mathlib)
- `cli.py` — CLI entry point
- `simulate.py` — end-to-end demo
- `game_engine.py` — game-engine-style simulation
- `run_all.py` — one-command verification
- `validate_claims.py` — honest-audit meta-check
- `examples/` — demo scripts
- `docs/` — API reference (pydoc)

## Verification
- `python -m pytest tests/ -q` → 1246/1246 pass
- `cd lean && lake build` → clean (18,118 jobs)
- `python validate_claims.py` → clean
- `python run_all.py` → PASS
