"""Tests for pi as a nested Archimedes intersection."""

from __future__ import annotations

import math
from fractions import Fraction

import pytest

from model.pi_intersection import (
    PiIntersection,
    PiInterval,
    PinnedPi,
    _sqrt_bounds,
    archimedes_intersection,
    archimedes_interval,
    archimedes_intervals,
    pin_digits,
    verify_prefix,
)

PI_50 = "3.14159265358979323846264338327950288419716939937510"


def test_hexagon_bounds() -> None:
    interval = archimedes_interval(0)
    assert interval.sides == 6
    assert interval.lower == 3
    assert 3.4641 < float(interval.upper) < 3.4642


def test_twelve_gon_bounds() -> None:
    interval = archimedes_interval(1)
    assert interval.sides == 12
    assert 3.1058 < float(interval.lower) < 3.1059
    assert 3.2153 < float(interval.upper) < 3.2155


def test_every_interval_contains_pi() -> None:
    for interval in archimedes_intervals(8):
        assert float(interval.lower) < math.pi < float(interval.upper)


def test_intervals_are_nested() -> None:
    intervals = archimedes_intervals(8)
    for earlier, later in zip(intervals[:-1], intervals[1:], strict=True):
        assert later.lower >= earlier.lower
        assert later.upper <= earlier.upper


def test_widths_strictly_decrease() -> None:
    intervals = archimedes_intervals(8)
    for earlier, later in zip(intervals[:-1], intervals[1:], strict=True):
        assert later.width < earlier.width


def test_side_counts_double_from_six() -> None:
    assert [interval.sides for interval in archimedes_intervals(4)] == [6, 12, 24, 48, 96]


def test_interval_properties() -> None:
    interval = PiInterval(6, Fraction(3), Fraction(4))
    assert interval.width == 1
    assert interval.midpoint == Fraction(7, 2)
    assert interval.contains(3)
    assert interval.contains(Fraction(7, 2))
    assert not interval.contains(4 + Fraction(1, 10))


def test_interval_rejects_bad_values() -> None:
    with pytest.raises(ValueError, match="sides"):
        PiInterval(2, Fraction(3), Fraction(4))
    with pytest.raises(ValueError, match="lower"):
        PiInterval(6, Fraction(4), Fraction(3))


def test_intersection_properties() -> None:
    family = archimedes_intersection(4)
    assert len(family) == 5
    assert family.sides == 96
    assert family.lower == max(interval.lower for interval in family.intervals)
    assert family.upper == min(interval.upper for interval in family.intervals)
    assert family.width == family.upper - family.lower
    assert family.width == family.intervals[-1].width


def test_intersection_rejects_empty_family() -> None:
    with pytest.raises(ValueError, match="empty"):
        PiIntersection(())


def test_intersection_rejects_non_nested_family() -> None:
    outer = PiInterval(6, Fraction(3), Fraction(4))
    wider = PiInterval(12, Fraction(2), Fraction(5))
    with pytest.raises(ValueError, match="nested"):
        PiIntersection((outer, wider))


def test_sqrt_bounds_are_outward() -> None:
    lower, upper = _sqrt_bounds(Fraction(2), 20)
    assert lower * lower <= 2 <= upper * upper
    assert upper - lower <= Fraction(1, 10**20)


def test_sqrt_bounds_handle_zero_and_exact_squares() -> None:
    assert _sqrt_bounds(Fraction(0), 5) == (Fraction(0), Fraction(0))
    assert _sqrt_bounds(Fraction(4), 5) == (Fraction(2), Fraction(2))


def test_sqrt_bounds_reject_negative_values() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        _sqrt_bounds(Fraction(-1), 5)


@pytest.mark.parametrize(
    "call",
    [
        lambda: archimedes_intervals(-1),
        lambda: archimedes_intervals(1, 0),
        lambda: archimedes_intervals(True),
        lambda: archimedes_intervals(1, 1.0),  # type: ignore[arg-type]
        lambda: archimedes_interval(-1),
        lambda: archimedes_intersection(-1),
    ],
)
def test_rejects_invalid_indices(call: object) -> None:
    with pytest.raises(ValueError):
        call()  # type: ignore[operator]


@pytest.mark.parametrize("digits", [1, 2, 5, 10, 15, 20, 30, 40, 50])
def test_pin_digits_matches_known_prefix(digits: int) -> None:
    assert pin_digits(digits).prefix == PI_50[: digits + 2]


def test_pin_digits_brackets_the_truncation() -> None:
    pinned = pin_digits(20)
    scale = 10**20
    assert pinned.truncation == Fraction(pinned.scaled, scale)
    assert pinned.interval.lower >= pinned.truncation
    assert pinned.interval.upper < Fraction(pinned.scaled + 1, scale)


def test_pin_digits_width_is_below_one_last_place() -> None:
    for digits in (1, 5, 20, 50):
        assert pin_digits(digits).interval.width < Fraction(1, 10**digits)


def test_pin_digits_interval_contains_a_known_truncation() -> None:
    pinned = pin_digits(20)
    truncation = Fraction(int(PI_50.replace(".", "")), 10**50)
    assert pinned.interval.lower < truncation < pinned.interval.upper


@pytest.mark.parametrize("digits", [0, -1, True, 1.0])
def test_pin_digits_rejects_bad_digits(digits: object) -> None:
    with pytest.raises(ValueError):
        pin_digits(digits)  # type: ignore[arg-type]


def test_pin_digits_requires_precision_above_target() -> None:
    with pytest.raises(ValueError):
        pin_digits(5, precision=5)


def test_pin_digits_reports_exhaustion() -> None:
    with pytest.raises(ValueError, match="could not pin"):
        pin_digits(20, precision=30, max_doublings=2)


def test_pinned_pi_rejects_invalid_scaled_values() -> None:
    interval = archimedes_interval(8)
    with pytest.raises(ValueError, match="digits"):
        PinnedPi(True, interval, 3)
    with pytest.raises(ValueError, match="digits"):
        PinnedPi(0, interval, 3)
    with pytest.raises(ValueError, match="scaled"):
        PinnedPi(1, interval, -1)
    with pytest.raises(ValueError, match="scaled"):
        PinnedPi(1, interval, 40)


def test_pinned_pi_rejects_interval_that_does_not_pin() -> None:
    loose = PiInterval(6, Fraction(3), Fraction(4))
    with pytest.raises(ValueError, match="lower"):
        PinnedPi(1, loose, 31)
    narrow = PiInterval(6, Fraction(31, 10), Fraction(32, 10) + Fraction(1, 100))
    with pytest.raises(ValueError, match="upper"):
        PinnedPi(1, narrow, 31)


@pytest.mark.parametrize("digits", [1, 2, 5, 10, 20, 30, 50])
def test_verify_prefix_accepts_known_prefix(digits: int) -> None:
    prefix = PI_50[: digits + 2]
    certificate = verify_prefix(prefix)
    assert certificate.prefix == prefix
    assert certificate.digits == digits


def test_verify_prefix_rejects_a_wrong_digit() -> None:
    with pytest.raises(ValueError, match="does not match"):
        verify_prefix("3.14159265358979323846264338327950288419716939937511")


def test_verify_prefix_rejects_a_truncated_rounding() -> None:
    with pytest.raises(ValueError, match="does not match"):
        verify_prefix("3.1416")


@pytest.mark.parametrize(
    "prefix",
    ["", "3", "3.", "3.14x", "2.14159", " 3.14159", "3.14159 ", "314159"],
)
def test_verify_prefix_rejects_malformed_strings(prefix: str) -> None:
    with pytest.raises(ValueError, match="form"):
        verify_prefix(prefix)


def test_verify_prefix_rejects_non_strings() -> None:
    with pytest.raises(ValueError, match="string"):
        verify_prefix(3.14159)  # type: ignore[arg-type]


def test_verify_prefix_forwards_refinement_limits() -> None:
    with pytest.raises(ValueError, match="could not pin"):
        verify_prefix("3.14159", precision=30, max_doublings=2)
