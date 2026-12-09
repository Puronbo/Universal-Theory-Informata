"""Finite bookkeeping for "death as the recycling of information".

Run from the repository root:

    python examples/death_recycling.py

The first block permutes a four-state distribution: a bijection relabels states
and leaves the entropy unchanged. The second block resets a distribution: the
subsystem entropy falls to zero, and the erased entropy appears as a lower
bound on the environment. The third block shows the same split for a
correlation: a permutation preserves mutual information, a reset destroys it.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.info_recycling import (
    cycle_permutation,
    erasure_ledger,
    mutual_information,
    recycle,
    recycled_joint,
    reset,
    reset_joint,
    shannon_entropy,
)


def main() -> None:
    """Print the permutation, reset, and correlation ledgers."""
    state = (0.4, 0.3, 0.2, 0.1)
    permutation = cycle_permutation(4)

    print("== permutation: death as relabeling ==")
    print(f"state        {state}")
    print(f"permutation  {permutation}")
    print(f"recycled     {recycle(state, permutation)}")
    print(f"H before     {shannon_entropy(state):.6f} bits")
    print(f"H after      {shannon_entropy(recycle(state, permutation)):.6f} bits")
    print()

    print("== reset: death as erasure ==")
    collapsed = reset(state)
    ledger = erasure_ledger(state, 300.0)
    print(f"reset        {collapsed}")
    print(f"H before     {ledger.bits_before:.6f} bits")
    print(f"H after      {ledger.bits_after:.6f} bits")
    print(f"environment  {ledger.environment_bits:.6f} bits (lower bound)")
    print(f"total        {ledger.total_bits:.6f} bits")
    print(f"Landauer     {ledger.energy:.3e} J at 300 K")
    print()

    print("== correlation: permutation keeps it, reset removes it ==")
    joint = ((0.4, 0.1), (0.1, 0.4))
    print(f"joint          {joint}")
    print(f"I(X;Y)         {mutual_information(joint):.6f} bits")
    print(f"I after flip   {mutual_information(recycled_joint(joint, (1, 0))):.6f} bits")
    print(f"I after reset  {mutual_information(reset_joint(joint, 0)):.6f} bits")


if __name__ == "__main__":
    main()
