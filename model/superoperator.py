"""Finite-dimensional Liouvillian and commutant zero modes.

For a Hamiltonian ``H`` and an observable ``A``, the Liouvillian is the
superoperator

    L_H(A) = [H, A] = H A - A H.

If ``H`` is self-adjoint, then ``L_H`` is self-adjoint with respect to the
Hilbert-Schmidt inner product. Its kernel is the commutant of ``H``: the
observables that are conserved under the dynamics. On eigen-operators
``|m><n|`` its eigenvalues are ``E_m - E_n``, the transition frequencies.

This is standard finite-dimensional linear algebra, included as tooling for the
source document's "operator for operators" idea. It is not a physical claim.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TypeAlias

Matrix: TypeAlias = tuple[tuple[complex, ...], ...]


def _finite(value: complex) -> bool:
    return math.isfinite(value.real) and math.isfinite(value.imag)


def _validate_matrix(matrix: Matrix, name: str = "matrix") -> int:
    """Validate a non-empty square finite matrix and return its size."""
    if not matrix:
        raise ValueError(f"{name} must be non-empty")
    size = len(matrix)
    if any(len(row) != size for row in matrix):
        raise ValueError(f"{name} must be square")
    for row in matrix:
        for entry in row:
            if not _finite(entry):
                raise ValueError(f"{name} entries must be finite")
    return size


def _validate_tolerance(tolerance: float) -> float:
    tolerance = float(tolerance)
    if not math.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError("tolerance must be finite and >= 0")
    return tolerance


def identity(size: int) -> Matrix:
    """Return the ``size x size`` identity matrix.

    Raises:
        ValueError: If ``size`` is not positive.
    """
    if size < 1:
        raise ValueError("size must be >= 1")
    return tuple(
        tuple(complex(1.0) if i == j else complex(0.0) for j in range(size)) for i in range(size)
    )


def zero_matrix(size: int) -> Matrix:
    """Return the ``size x size`` zero matrix.

    Raises:
        ValueError: If ``size`` is not positive.
    """
    if size < 1:
        raise ValueError("size must be >= 1")
    return tuple(tuple(complex(0.0) for _ in range(size)) for _ in range(size))


def diagonal(values: Sequence[complex]) -> Matrix:
    """Return the diagonal matrix with ``values`` on the main diagonal.

    Raises:
        ValueError: If ``values`` is empty or contains a non-finite entry.
    """
    if not values:
        raise ValueError("values must be non-empty")
    entries = tuple(complex(value) for value in values)
    if any(not _finite(value) for value in entries):
        raise ValueError("values must be finite")
    size = len(entries)
    return tuple(
        tuple(entries[i] if i == j else complex(0.0) for j in range(size)) for i in range(size)
    )


def truncated_annihilation(dimension: int) -> Matrix:
    """Return the truncated lowering operator on ``dimension`` levels.

    The matrix satisfies ``a|0> = 0`` and ``a|k> = sqrt(k)|k-1>``. Its
    commutator with the truncated creation operator is

        [a, a^dagger] = I - dimension * |dimension-1><dimension-1|,

    so the canonical residue is `1` in the bulk and `1 - dimension` at the top.
    The trace is zero, as it must be for any finite commutator.

    Raises:
        ValueError: If ``dimension`` is less than 1.
    """
    if dimension < 1:
        raise ValueError("dimension must be >= 1")
    return tuple(
        tuple(
            math.sqrt(column) if row == column - 1 else complex(0.0) for column in range(dimension)
        )
        for row in range(dimension)
    )


def truncated_creation(dimension: int) -> Matrix:
    """Return the truncated raising operator (the conjugate transpose of ``a``).

    Raises:
        ValueError: If ``dimension`` is less than 1.
    """
    return dagger(truncated_annihilation(dimension))


def matmul(left: Matrix, right: Matrix) -> Matrix:
    """Return the matrix product ``left @ right``.

    Raises:
        ValueError: If the matrices are not finite square matrices of equal size.
    """
    size = _validate_matrix(left, "left")
    if _validate_matrix(right, "right") != size:
        raise ValueError("matrices must have the same dimensions")
    return tuple(
        tuple(
            sum(
                (left[i][k] * right[k][j] for k in range(size)),
                complex(0.0),
            )
            for j in range(size)
        )
        for i in range(size)
    )


def matadd(left: Matrix, right: Matrix) -> Matrix:
    """Return the element-wise sum.

    Raises:
        ValueError: If the matrices are not finite square matrices of equal size.
    """
    size = _validate_matrix(left, "left")
    if _validate_matrix(right, "right") != size:
        raise ValueError("matrices must have the same dimensions")
    return tuple(tuple(left[i][j] + right[i][j] for j in range(size)) for i in range(size))


def matsub(left: Matrix, right: Matrix) -> Matrix:
    """Return the element-wise difference.

    Raises:
        ValueError: If the matrices are not finite square matrices of equal size.
    """
    size = _validate_matrix(left, "left")
    if _validate_matrix(right, "right") != size:
        raise ValueError("matrices must have the same dimensions")
    return tuple(tuple(left[i][j] - right[i][j] for j in range(size)) for i in range(size))


def matscale(factor: complex, matrix: Matrix) -> Matrix:
    """Return ``factor * matrix``.

    Raises:
        ValueError: If ``factor`` or any matrix entry is not finite.
    """
    factor = complex(factor)
    if not _finite(factor):
        raise ValueError("factor must be finite")
    size = _validate_matrix(matrix)
    return tuple(tuple(factor * matrix[i][j] for j in range(size)) for i in range(size))


def dagger(matrix: Matrix) -> Matrix:
    """Return the conjugate transpose.

    Raises:
        ValueError: If ``matrix`` is not a finite square matrix.
    """
    size = _validate_matrix(matrix)
    return tuple(tuple(matrix[j][i].conjugate() for j in range(size)) for i in range(size))


def commutator(hamiltonian: Matrix, observable: Matrix) -> Matrix:
    """Return ``[H, A] = H A - A H``.

    Raises:
        ValueError: If the matrices are not finite square matrices of equal size.
    """
    return matsub(
        matmul(hamiltonian, observable),
        matmul(observable, hamiltonian),
    )


def liouvillian(hamiltonian: Matrix, observable: Matrix) -> Matrix:
    """Return the Liouvillian action ``L_H(A) = [H, A]``.

    Raises:
        ValueError: If the matrices are not finite square matrices of equal size.
    """
    return commutator(hamiltonian, observable)


def hilbert_schmidt(left: Matrix, right: Matrix) -> complex:
    """Return ``Tr(left^dagger right)``.

    Raises:
        ValueError: If the matrices are not finite square matrices of equal size.
    """
    size = _validate_matrix(left, "left")
    if _validate_matrix(right, "right") != size:
        raise ValueError("matrices must have the same dimensions")
    return sum(
        (left[i][j].conjugate() * right[i][j] for i in range(size) for j in range(size)),
        complex(0.0),
    )


def trace(matrix: Matrix) -> complex:
    """Return the sum of the diagonal entries.

    Raises:
        ValueError: If ``matrix`` is not a finite square matrix.
    """
    size = _validate_matrix(matrix)
    return sum((matrix[i][i] for i in range(size)), complex(0.0))


def resolvent_diagonal(
    eigenvalues: Sequence[complex],
    z: complex,
) -> tuple[complex, ...]:
    """Return the diagonal entries of ``(z I - H)**-1`` for diagonal ``H``.

    For a Hamiltonian already diagonalized with eigenvalues ``E_i``, the
    resolvent is diagonal with entries ``1 / (z - E_i)``. Its poles are exactly
    the eigenvalues.

    Raises:
        ValueError: If ``eigenvalues`` is empty or non-finite, ``z`` is
            non-finite, or ``z`` equals an eigenvalue (a pole).
    """
    if not eigenvalues:
        raise ValueError("eigenvalues must be non-empty")
    values = tuple(complex(value) for value in eigenvalues)
    if any(not _finite(value) for value in values):
        raise ValueError("eigenvalues must be finite")
    z = complex(z)
    if not _finite(z):
        raise ValueError("z must be finite")
    if any(z == value for value in values):
        raise ValueError("z is a pole of the resolvent")
    return tuple(1.0 / (z - value) for value in values)


def resolvent_norm(eigenvalues: Sequence[complex], z: complex) -> float:
    """Return the operator norm of the diagonal resolvent.

    This is the largest entry magnitude of ``(z I - H)**-1``. It diverges as
    ``z`` approaches an eigenvalue.

    Raises:
        ValueError: If the inputs are invalid or ``z`` is a pole.
    """
    return max(abs(entry) for entry in resolvent_diagonal(eigenvalues, z))


def is_self_adjoint(matrix: Matrix, tolerance: float = 1e-12) -> bool:
    """Return whether ``matrix`` equals its conjugate transpose.

    Raises:
        ValueError: If ``matrix`` is invalid or ``tolerance`` is negative.
    """
    tolerance = _validate_tolerance(tolerance)
    size = _validate_matrix(matrix)
    adjoint = dagger(matrix)
    return all(
        abs(matrix[i][j] - adjoint[i][j]) <= tolerance for i in range(size) for j in range(size)
    )


def is_zero_matrix(matrix: Matrix, tolerance: float = 1e-12) -> bool:
    """Return whether every entry has magnitude at most ``tolerance``.

    Raises:
        ValueError: If ``matrix`` is invalid or ``tolerance`` is negative.
    """
    tolerance = _validate_tolerance(tolerance)
    size = _validate_matrix(matrix)
    return all(abs(matrix[i][j]) <= tolerance for i in range(size) for j in range(size))


def commutes(
    hamiltonian: Matrix,
    observable: Matrix,
    tolerance: float = 1e-12,
) -> bool:
    """Return whether ``[H, A]`` is zero within ``tolerance``.

    Raises:
        ValueError: If the matrices are invalid or ``tolerance`` is negative.
    """
    return is_zero_matrix(commutator(hamiltonian, observable), tolerance)


def liouvillian_eigenvalues(eigenvalues: Sequence[complex]) -> tuple[complex, ...]:
    """Return all transition frequencies ``E_m - E_n``.

    Raises:
        ValueError: If ``eigenvalues`` is empty or contains a non-finite entry.
    """
    if not eigenvalues:
        raise ValueError("eigenvalues must be non-empty")
    values = tuple(complex(value) for value in eigenvalues)
    if any(not _finite(value) for value in values):
        raise ValueError("eigenvalues must be finite")
    return tuple(values[m] - values[n] for m in range(len(values)) for n in range(len(values)))


def liouvillian_resolvent(
    eigenvalues: Sequence[complex],
    z: complex,
) -> tuple[complex, ...]:
    """Return the diagonal Liouvillian resolvent ``(z I - L_H)**-1``.

    The poles are the transition frequencies ``E_m - E_n``. In particular, a
    degenerate spectrum makes ``z = 0`` a pole, corresponding to the commutant
    zero modes.

    Raises:
        ValueError: If the inputs are invalid or ``z`` is a transition
            frequency.
    """
    return resolvent_diagonal(liouvillian_eigenvalues(eigenvalues), z)


def zero_mode_pairs(
    eigenvalues: Sequence[complex],
    tolerance: float = 1e-12,
) -> tuple[tuple[int, int], ...]:
    """Return ``(m, n)`` pairs with ``E_m == E_n`` within ``tolerance``.

    These are the basis zero modes of the Liouvillian for a diagonal
    Hamiltonian, i.e. a basis of its commutant.

    Raises:
        ValueError: If ``eigenvalues`` is invalid or ``tolerance`` is negative.
    """
    tolerance = _validate_tolerance(tolerance)
    if not eigenvalues:
        raise ValueError("eigenvalues must be non-empty")
    values = tuple(complex(value) for value in eigenvalues)
    if any(not _finite(value) for value in values):
        raise ValueError("eigenvalues must be finite")
    return tuple(
        (m, n)
        for m in range(len(values))
        for n in range(len(values))
        if abs(values[m] - values[n]) <= tolerance
    )


def commutant_basis(hamiltonian: Matrix, tolerance: float = 1e-12) -> tuple[Matrix, ...]:
    """Return a basis of the matrices that commute with ``hamiltonian``.

    The condition ``[H, A] = 0`` is a homogeneous linear system in the
    ``size**2`` entries of ``A``. The system is row-reduced with partial
    pivoting; pivots with magnitude at most ``tolerance`` are treated as zero,
    and each free variable yields one basis matrix. The result is
    deterministic: free variables are taken in index order.

    The length of the result is the dimension of the commutant. For a diagonal
    Hamiltonian with distinct eigenvalues of multiplicities ``m_i`` this is
    ``sum(m_i**2)``, matching :func:`commutant_dimension`.

    Raises:
        ValueError: If ``hamiltonian`` is invalid or ``tolerance`` is negative.
    """
    tolerance = _validate_tolerance(tolerance)
    size = _validate_matrix(hamiltonian, "hamiltonian")
    width = size * size
    rows: list[list[complex]] = []
    for row_index in range(size):
        for column_index in range(size):
            row = [complex(0.0)] * width
            for k in range(size):
                row[k * size + column_index] += hamiltonian[row_index][k]
                row[row_index * size + k] -= hamiltonian[k][column_index]
            rows.append(row)

    pivot_columns: list[tuple[int, int]] = []
    pivot_row = 0
    for column in range(width):
        best = max(range(pivot_row, width), key=lambda index: abs(rows[index][column]))
        if abs(rows[best][column]) <= tolerance:
            continue
        rows[pivot_row], rows[best] = rows[best], rows[pivot_row]
        pivot = rows[pivot_row][column]
        rows[pivot_row] = [entry / pivot for entry in rows[pivot_row]]
        for index in range(width):
            if index == pivot_row:
                continue
            factor = rows[index][column]
            if abs(factor) <= tolerance:
                continue
            rows[index] = [
                entry - factor * pivot_entry
                for entry, pivot_entry in zip(rows[index], rows[pivot_row], strict=True)
            ]
        pivot_columns.append((pivot_row, column))
        pivot_row += 1

    pivots = {column for _, column in pivot_columns}
    basis: list[Matrix] = []
    for free in range(width):
        if free in pivots:
            continue
        vector = [complex(0.0)] * width
        vector[free] = complex(1.0)
        for row_index, column in pivot_columns:
            vector[column] = -rows[row_index][free]
        basis.append(
            tuple(
                tuple(vector[row_index * size + column_index] for column_index in range(size))
                for row_index in range(size)
            )
        )
    return tuple(basis)


def commutant_dimension(
    eigenvalues: Sequence[complex],
    tolerance: float = 1e-12,
) -> int:
    """Return the dimension of the commutant of a diagonal Hamiltonian.

    Raises:
        ValueError: If ``eigenvalues`` is invalid or ``tolerance`` is negative.
    """
    return len(zero_mode_pairs(eigenvalues, tolerance))


__all__ = [
    "Matrix",
    "commutant_basis",
    "commutant_dimension",
    "commutes",
    "commutator",
    "dagger",
    "diagonal",
    "hilbert_schmidt",
    "identity",
    "is_self_adjoint",
    "is_zero_matrix",
    "liouvillian",
    "liouvillian_eigenvalues",
    "liouvillian_resolvent",
    "matadd",
    "matmul",
    "matscale",
    "matsub",
    "resolvent_diagonal",
    "resolvent_norm",
    "trace",
    "truncated_annihilation",
    "truncated_creation",
    "zero_matrix",
    "zero_mode_pairs",
]
