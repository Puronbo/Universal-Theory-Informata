"""Tests for finite information recycling."""

from __future__ import annotations

import math

import pytest

from model.info_recycling import (
    ErasureLedger,
    cycle_permutation,
    erasure_ledger,
    mutual_information,
    recycle,
    recycled_joint,
    reset,
    reset_joint,
    shannon_entropy,
    uniform_state,
)
from model.vacuum_info import landauer_energy


def test_shannon_entropy_of_uniform_state() -> None:
    for n in (1, 2, 4, 8):
        assert shannon_entropy(uniform_state(n)) == pytest.approx(math.log2(n), abs=1e-12)


def test_shannon_entropy_of_deterministic_state_is_zero() -> None:
    assert shannon_entropy((1.0, 0.0, 0.0)) == 0.0


def test_shannon_entropy_of_one_bit_is_one() -> None:
    assert shannon_entropy((0.5, 0.5)) == pytest.approx(1.0)


@pytest.mark.parametrize(
    "bad",
    [
        (),
        (0.5, 0.4),
        (-0.1, 1.1),
        (float("nan"),),
        ("a",),
        None,
    ],
)
def test_shannon_entropy_rejects_invalid_distributions(bad: object) -> None:
    with pytest.raises(ValueError):
        shannon_entropy(bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("n", [0, -1, True, 1.5])
def test_uniform_state_rejects_bad_sizes(n: object) -> None:
    with pytest.raises(ValueError):
        uniform_state(n)  # type: ignore[arg-type]


def test_cycle_permutation_shifts() -> None:
    assert cycle_permutation(4) == (1, 2, 3, 0)
    assert cycle_permutation(4, shift=-1) == (3, 0, 1, 2)
    assert cycle_permutation(1) == (0,)


def test_cycle_permutation_rejects_bad_arguments() -> None:
    with pytest.raises(ValueError):
        cycle_permutation(0)
    with pytest.raises(ValueError):
        cycle_permutation(3, shift=True)
    with pytest.raises(ValueError):
        cycle_permutation(3, shift=1.0)


def test_recycle_relabels_and_preserves_entropy() -> None:
    state = (0.4, 0.3, 0.2, 0.1)
    recycled = recycle(state, cycle_permutation(4))
    assert recycled == (0.1, 0.4, 0.3, 0.2)
    assert shannon_entropy(recycled) == pytest.approx(shannon_entropy(state), abs=1e-15)


def test_recycle_keeps_uniform_state_uniform() -> None:
    state = uniform_state(5)
    assert recycle(state, cycle_permutation(5, shift=3)) == state


def test_recycle_rejects_invalid_permutations() -> None:
    state = uniform_state(3)
    with pytest.raises(ValueError):
        recycle(state, (0, 1))
    with pytest.raises(ValueError):
        recycle(state, (0, 1, True))
    with pytest.raises(ValueError):
        recycle(state, (0, 1, 1.0))
    with pytest.raises(ValueError):
        recycle(state, (0, 1, 1))
    with pytest.raises(ValueError):
        recycle(state, 3)  # type: ignore[arg-type]


def test_reset_collapses_to_one_outcome() -> None:
    state = (0.4, 0.3, 0.2, 0.1)
    assert reset(state) == (1.0, 0.0, 0.0, 0.0)
    assert reset(state, 2) == (0.0, 0.0, 1.0, 0.0)
    assert shannon_entropy(reset(state, 2)) == 0.0


def test_reset_rejects_bad_index() -> None:
    state = uniform_state(3)
    with pytest.raises(ValueError):
        reset(state, 3)
    with pytest.raises(ValueError):
        reset(state, -1)


def test_erasure_ledger_moves_entropy_to_environment() -> None:
    state = (0.5, 0.25, 0.25)
    ledger = erasure_ledger(state, 300.0)
    assert ledger.bits_before == pytest.approx(shannon_entropy(state))
    assert ledger.bits_after == 0.0
    assert ledger.environment_bits == pytest.approx(ledger.bits_before)
    assert ledger.total_bits >= ledger.bits_before - 1e-12


def test_erasure_energy_is_landauer_times_bits() -> None:
    ledger = erasure_ledger((0.5, 0.5), 310.0)
    assert ledger.energy == pytest.approx(landauer_energy(310.0))
    assert ledger.energy > 0.0


def test_erasure_ledger_rejects_bad_inputs() -> None:
    with pytest.raises(ValueError):
        erasure_ledger((0.5, 0.4), 300.0)
    with pytest.raises(ValueError):
        erasure_ledger((0.5, 0.5), -1.0)


def test_erasure_ledger_validates_fields() -> None:
    with pytest.raises(ValueError):
        ErasureLedger(-1.0, 0.0, 0.0, 0.0)
    with pytest.raises(ValueError):
        ErasureLedger(1.0, float("inf"), 1.0, 0.0)


def test_mutual_information_of_product_is_zero() -> None:
    assert mutual_information(((0.25, 0.25), (0.25, 0.25))) == pytest.approx(0.0, abs=1e-15)


def test_mutual_information_of_perfect_correlation_is_one_bit() -> None:
    assert mutual_information(((0.5, 0.0), (0.0, 0.5))) == pytest.approx(1.0, abs=1e-15)


def test_mutual_information_matches_hand_value() -> None:
    joint = ((0.4, 0.1), (0.1, 0.4))
    expected = 0.8 * math.log2(1.6) + 0.2 * math.log2(0.4)
    assert mutual_information(joint) == pytest.approx(expected, abs=1e-15)


@pytest.mark.parametrize(
    "bad",
    [
        (),
        ((),),
        ((0.5, 0.0), (0.5,)),
        ((-0.1, 0.6), (0.5, 0.0)),
        ((0.4, 0.4), (0.4, 0.4)),
        (("a",),),
        3,
    ],
)
def test_mutual_information_rejects_invalid_joint(bad: object) -> None:
    with pytest.raises(ValueError):
        mutual_information(bad)  # type: ignore[arg-type]


def test_recycled_joint_relabels_both_axes() -> None:
    joint = ((0.1, 0.2), (0.3, 0.4))
    assert recycled_joint(joint, (1, 0), axis=0) == ((0.3, 0.4), (0.1, 0.2))
    assert recycled_joint(joint, (1, 0), axis=1) == ((0.2, 0.1), (0.4, 0.3))


def test_recycled_joint_preserves_mutual_information() -> None:
    joint = ((0.4, 0.1), (0.1, 0.4))
    before = mutual_information(joint)
    assert mutual_information(recycled_joint(joint, (1, 0), axis=0)) == pytest.approx(
        before, abs=1e-15
    )
    assert mutual_information(recycled_joint(joint, (1, 0), axis=1)) == pytest.approx(
        before, abs=1e-15
    )


def test_recycled_joint_rejects_bad_arguments() -> None:
    joint = ((0.5, 0.0), (0.0, 0.5))
    with pytest.raises(ValueError):
        recycled_joint(joint, (0, 1), axis=2)
    with pytest.raises(ValueError):
        recycled_joint(joint, (0,), axis=0)
    with pytest.raises(ValueError):
        recycled_joint(joint, (0,), axis=1)


def test_reset_joint_values() -> None:
    joint = ((0.1, 0.2), (0.3, 0.4))
    left_zero = reset_joint(joint, 0, axis=0)
    assert left_zero[0] == pytest.approx((0.4, 0.6))
    assert left_zero[1] == pytest.approx((0.0, 0.0))
    left_one = reset_joint(joint, 1, axis=0)
    assert left_one[0] == pytest.approx((0.0, 0.0))
    assert left_one[1] == pytest.approx((0.4, 0.6))
    right_zero = reset_joint(joint, 0, axis=1)
    assert right_zero[0] == pytest.approx((0.3, 0.0))
    assert right_zero[1] == pytest.approx((0.7, 0.0))
    right_one = reset_joint(joint, 1, axis=1)
    assert right_one[0] == pytest.approx((0.0, 0.3))
    assert right_one[1] == pytest.approx((0.0, 0.7))


def test_reset_joint_kills_mutual_information() -> None:
    joint = ((0.4, 0.1), (0.1, 0.4))
    assert mutual_information(reset_joint(joint, 0, axis=0)) == pytest.approx(0.0, abs=1e-15)
    assert mutual_information(reset_joint(joint, 1, axis=1)) == pytest.approx(0.0, abs=1e-15)


def test_reset_joint_rejects_bad_arguments() -> None:
    joint = ((0.5, 0.0), (0.0, 0.5))
    with pytest.raises(ValueError):
        reset_joint(joint, 0, axis=2)
    with pytest.raises(ValueError):
        reset_joint(joint, 2, axis=0)
    with pytest.raises(ValueError):
        reset_joint(joint, 2, axis=1)
    with pytest.raises(ValueError):
        reset_joint(joint, -1, axis=0)
