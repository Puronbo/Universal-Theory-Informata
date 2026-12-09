# Examples

Run from the repository root after `python -m pip install -e ".[dev]"`.

| Example | Command | Output |
|---|---|---|
| Ternary erosion | `python examples/erosion_demo.py` | before/after states, net-zero check |
| Multi-agent closure | `python examples/multi_agent_demo.py` | per-step closure and states |
| Dark-energy plot | `python examples/plot_delta.py` | writes `delta_plot.png` (git-ignored) |
| Topology experiments | `python examples/topology_experiments.py` | cache and latent measured tables |
| Puncture resolution | `python examples/grid_topology.py` | lattice Euler characteristic, hole depth, and refinement slopes |
| Unit group and pole | `python examples/unit_group.py` | divisibility, unit groups, inverses, and projective reciprocals |
| One-step expansion | `python examples/step_expansion.py` | step/products, collapse, additive enclosure, and log increments |
| Pi as an intersection | `python examples/pi_intersection.py` | nested Archimedes intervals, widths, the finite intersection, and pinned prefixes |
| Death as information recycling | `python examples/death_recycling.py` | permutation invariance, reset ledger, Landauer energy, and mutual information |
| AI is math and math is AI | `python examples/ai_math.py` | finite agent composition, XOR learning by search, and a checked derivation |
| Fold-corpus audit | `python examples/fold_corpus.py` | solid angle, horizon ratio, closure, and identity tables |
| Notebook | `jupyter lab demo.ipynb` | end-to-end walkthrough |

For headless runs (CI), set `MPLBACKEND=Agg`.

See `simulate.py` for the full pipeline and `python -m model --help` for the
CLI. Examples are smoke-tested in CI; keep them importable and deterministic.
