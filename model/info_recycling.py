"""Death as the recycling of information (finite bookkeeping).

The phrase "death as the recycling of information" has a checkable part and an
interpretive part. This module implements the checkable part for finite
probability distributions:

- A permutation only relabels states, so Shannon entropy is invariant.
- A reset ("death") sets the subsystem entropy to zero, but the erased entropy
  is a lower bound on the entropy added to the environment.
- A local reset cannot increase mutual information; a permutation preserves it.

The interpretive sentences are in ``DEATH_RECYCLING.md``. Nothing here claims
that a physical death is literally a permutation or a reset.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from model.vacuum_info import landauer_energy


def _index(value: int, minimum: int, name: str) -> int:
    """Return ``value`` after checking that it is an integer of at least ``minimum``."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if value < minimum:
        raise ValueError(f"{name} must be at least {minimum}, got {value}")
    return value


def _as_probabilities(values: Sequence[float], name: str) -> tuple[float, ...]:
    """Return ``values`` as a normalized finite probability vector."""
    try:
        probabilities = tuple(float(value) for value in values)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a sequence of numbers") from None
    if not probabilities:
        raise ValueError(f"{name} must not be empty")
    if any(not math.isfinite(p) or p < 0.0 for p in probabilities):
        raise ValueError(f"{name} entries must be finite and nonnegative")
    total = math.fsum(probabilities)
    if not math.isclose(total, 1.0, rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError(f"{name} must sum to 1, got {total}")
    return probabilities


def _as_joint(joint: Sequence[Sequence[float]]) -> tuple[tuple[float, ...], ...]:
    """Return ``joint`` as a rectangular normalized joint distribution."""
    try:
        rows = tuple(tuple(float(value) for value in row) for row in joint)
    except (TypeError, ValueError):
        raise ValueError("joint must be a sequence of numeric rows") from None
    if not rows or not rows[0]:
        raise ValueError("joint must not be empty")
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("joint rows must have equal length")
    if any(not math.isfinite(p) or p < 0.0 for row in rows for p in row):
        raise ValueError("joint entries must be finite and nonnegative")
    total = math.fsum(p for row in rows for p in row)
    if not math.isclose(total, 1.0, rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError(f"joint must sum to 1, got {total}")
    return rows


def _as_permutation(values: Sequence[int], size: int) -> tuple[int, ...]:
    """Return ``values`` after checking that it is a permutation of ``range(size)``."""
    try:
        permutation = tuple(values)
    except TypeError:
        raise ValueError("permutation must be a sequence of integers") from None
    if len(permutation) != size:
        raise ValueError(f"permutation must have length {size}")
    if any(isinstance(value, bool) or not isinstance(value, int) for value in permutation):
        raise ValueError("permutation entries must be integers")
    if sorted(permutation) != list(range(size)):
        raise ValueError("permutation entries must be a permutation of range(size)")
    return permutation


def shannon_entropy(probabilities: Sequence[float]) -> float:
    """Return the Shannon entropy in bits.

    The convention ``0*log(0) = 0`` is used. A deterministic state has entropy
    zero; the uniform state on ``n`` outcomes has entropy ``log2(n)``.

    Raises:
        ValueError: If the input is not a normalized finite distribution.
    """
    vector = _as_probabilities(probabilities, "probabilities")
    return -math.fsum(p * math.log2(p) for p in vector if p > 0.0)


def uniform_state(n: int) -> tuple[float, ...]:
    """Return the uniform distribution on ``n`` outcomes.

    Raises:
        ValueError: If ``n`` is not a positive integer.
    """
    n = _index(n, 1, "n")
    return (1.0 / n,) * n


def cycle_permutation(n: int, shift: int = 1) -> tuple[int, ...]:
    """Return the cyclic permutation ``i -> (i + shift) % n``.

    Raises:
        ValueError: If ``n`` is not positive or ``shift`` is not an integer.
    """
    n = _index(n, 1, "n")
    if isinstance(shift, bool) or not isinstance(shift, int):
        raise ValueError("shift must be an integer")
    return tuple((i + shift) % n for i in range(n))


def recycle(state: Sequence[float], permutation: Sequence[int]) -> tuple[float, ...]:
    """Push a distribution through a permutation of its states.

    ``permutation[source]`` is the target index. A permutation only relabels
    outcomes, so ``shannon_entropy(recycle(p, perm)) == shannon_entropy(p)``.

    Raises:
        ValueError: If the state or permutation is invalid.
    """
    probabilities = _as_probabilities(state, "state")
    permutation = _as_permutation(permutation, len(probabilities))
    result = [0.0] * len(probabilities)
    for source, target in enumerate(permutation):
        result[target] += probabilities[source]
    return tuple(result)


def reset(state: Sequence[float], index: int = 0) -> tuple[float, ...]:
    """Collapse a distribution onto one outcome.

    This is the finite "death" operation: every distinction in the subsystem is
    removed. The removed entropy is accounted for by :func:`erasure_ledger`.

    Raises:
        ValueError: If the state or index is invalid.
    """
    probabilities = _as_probabilities(state, "state")
    index = _index(index, 0, "index")
    if index >= len(probabilities):
        raise ValueError(f"index must be less than {len(probabilities)}")
    return tuple(1.0 if i == index else 0.0 for i in range(len(probabilities)))


@dataclass(frozen=True)
class ErasureLedger:
    """Entropy and energy bookkeeping for resetting one subsystem.

    Attributes:
        bits_before: Shannon entropy of the subsystem before the reset.
        bits_after: Shannon entropy after the reset; always zero.
        environment_bits: Lower bound on the entropy added to the environment.
        energy: Landauer energy ``k_B*T*ln(2) * bits_before``.
    """

    bits_before: float
    bits_after: float
    environment_bits: float
    energy: float

    def __post_init__(self) -> None:
        for name in ("bits_before", "bits_after", "environment_bits", "energy"):
            value = getattr(self, name)
            if not math.isfinite(value) or value < 0.0:
                raise ValueError(f"{name} must be finite and nonnegative")

    @property
    def total_bits(self) -> float:
        """Return ``bits_after + environment_bits``."""
        return self.bits_after + self.environment_bits


def erasure_ledger(state: Sequence[float], temperature: float) -> ErasureLedger:
    """Return the entropy and energy ledger for resetting ``state``.

    Erasure does not delete the subsystem's entropy; it moves at least that
    much entropy into the environment. The energy is the Landauer minimum for
    the erased bits, not a claim that every physical process pays exactly it.

    Args:
        state: Normalized distribution before erasure.
        temperature: Environment temperature in kelvin.

    Raises:
        ValueError: If the state or temperature is invalid.
    """
    bits = shannon_entropy(state)
    energy = landauer_energy(temperature) * bits
    return ErasureLedger(
        bits_before=bits,
        bits_after=0.0,
        environment_bits=bits,
        energy=energy,
    )


def mutual_information(joint: Sequence[Sequence[float]]) -> float:
    """Return the mutual information in bits of a joint distribution.

    Writing ``p(x,y)`` for the joint and ``p(x)``, ``p(y)`` for the marginals,

        I(X;Y) = sum p(x,y) log2(p(x,y) / (p(x) p(y))).

    The result is zero for a product distribution and cannot be negative; a
    tiny negative value from floating-point summation is clamped to zero.

    Raises:
        ValueError: If the joint distribution is invalid.
    """
    rows = _as_joint(joint)
    height = len(rows)
    width = len(rows[0])
    left = [math.fsum(row) for row in rows]
    right = [math.fsum(rows[i][j] for i in range(height)) for j in range(width)]
    terms = (
        rows[i][j] * math.log2(rows[i][j] / (left[i] * right[j]))
        for i in range(height)
        for j in range(width)
        if rows[i][j] > 0.0
    )
    return max(0.0, math.fsum(terms))


def recycled_joint(
    joint: Sequence[Sequence[float]],
    permutation: Sequence[int],
    axis: int = 0,
) -> tuple[tuple[float, ...], ...]:
    """Push a joint distribution through a permutation of one axis.

    Mutual information is invariant under relabeling either subsystem.

    Raises:
        ValueError: If the joint, permutation, or axis is invalid.
    """
    rows = _as_joint(joint)
    height = len(rows)
    width = len(rows[0])
    if axis not in (0, 1):
        raise ValueError("axis must be 0 or 1")
    if axis == 0:
        permutation = _as_permutation(permutation, height)
        result = [[0.0] * width for _ in range(height)]
        for source, target in enumerate(permutation):
            for j in range(width):
                result[target][j] += rows[source][j]
    else:
        permutation = _as_permutation(permutation, width)
        result = [[0.0] * width for _ in range(height)]
        for i in range(height):
            for source, target in enumerate(permutation):
                result[i][target] += rows[i][source]
    return tuple(tuple(row) for row in result)


def reset_joint(
    joint: Sequence[Sequence[float]],
    index: int = 0,
    axis: int = 0,
) -> tuple[tuple[float, ...], ...]:
    """Reset one subsystem of a joint distribution.

    The reset removes that subsystem's distinctions, so the post-reset mutual
    information is zero. The erased correlation is the information that the
    environment must carry.

    Raises:
        ValueError: If the joint, index, or axis is invalid.
    """
    rows = _as_joint(joint)
    height = len(rows)
    width = len(rows[0])
    if axis not in (0, 1):
        raise ValueError("axis must be 0 or 1")
    index = _index(index, 0, "index")
    result = [[0.0] * width for _ in range(height)]
    if axis == 0:
        if index >= height:
            raise ValueError(f"index must be less than {height}")
        for j in range(width):
            result[index][j] = math.fsum(rows[i][j] for i in range(height))
    else:
        if index >= width:
            raise ValueError(f"index must be less than {width}")
        for i in range(height):
            result[i][index] = math.fsum(rows[i])
    return tuple(tuple(row) for row in result)


__all__ = [
    "ErasureLedger",
    "cycle_permutation",
    "erasure_ledger",
    "mutual_information",
    "recycle",
    "recycled_joint",
    "reset",
    "reset_joint",
    "shannon_entropy",
    "uniform_state",
]
