"""Tests for model.recursion_families."""

import pytest

from model import (
    alias_shift_prediction,
    fractal_dimension,
    julia_escape,
    julia_fractal_dimension,
    kene_recursive,
    kene_step,
    mandelbrot_escape,
    rg_beta,
    rg_fixed_point,
    rg_fixed_point_prediction,
    rg_flow_trajectory,
    rg_flow_with_beta,
    scale_invariance_check,
    stroboscopic_shift,
    zeno_freeze,
)


def test_kene_step():
    assert kene_step(1 + 1j, 0 + 0j) == (1 + 1j) ** 2


def test_mandelbrot_escape():
    # c=0: z stays 0, never escapes
    esc, n = mandelbrot_escape(0 + 0j)
    assert not esc
    # c=2: escapes immediately
    esc2, n2 = mandelbrot_escape(2 + 0j)
    assert esc2
    assert n2 == 2
    # c=-1: oscillates, doesn't escape
    esc3, n3 = mandelbrot_escape(-1 + 0j)
    assert not esc3
    assert n3 == 100  # max_iter


def test_julia_escape():
    # c=0, z0=2: escapes immediately
    esc, n = julia_escape(2 + 0j, 0 + 0j)
    assert esc
    assert n == 1
    # c=0, z0=0: never escapes
    esc2, n2 = julia_escape(0 + 0j, 0 + 0j)
    assert not esc2


def test_rg_fixed_point():
    x = rg_fixed_point(10.0, target=0.0, steps=1000, lr=0.1)
    assert abs(x) < 1e-6


def test_fractal_dimension():
    # A filled grid is not a fractal; just check the function returns a finite number
    pts = [(x, y) for x in range(4) for y in range(4)]
    d = fractal_dimension(pts)
    assert isinstance(d, float)
    # A line of points should have dimension ~1
    line_pts = [(float(i), 0.0) for i in range(20)]
    d2 = fractal_dimension(line_pts)
    assert 0.0 <= d2 <= 2.0


def test_fractal_dimension_empty_and_single_box():
    assert fractal_dimension([]) == 0.0
    assert fractal_dimension([(0.5, 0.5)], box_sizes=[0.5]) == 0.0


def test_julia_fractal_dimension_accepts_explicit_box_sizes():
    d = julia_fractal_dimension(0 + 0j, box_sizes=[0.5, 0.25], grid_n=8)
    assert isinstance(d, float)
    assert 0.0 <= d <= 2.5


def test_rg_flow_trajectory():
    traj = rg_flow_trajectory(10.0, target=0.0, steps=5, lr=0.5)
    assert len(traj) == 6
    assert traj[-1] < traj[0]


def test_julia_fractal_dimension():
    d = julia_fractal_dimension(0 + 0j)
    assert 0.0 <= d <= 2.5


def test_rg_fixed_point_prediction():
    x, conv = rg_fixed_point_prediction(10.0, target=0.0, steps=1000, lr=0.1)
    assert conv
    assert abs(x) < 1e-6


def test_scale_invariance_check():
    assert scale_invariance_check(0.5, 2.0)
    assert scale_invariance_check(1.0, 1.0)
    assert not scale_invariance_check(2.0, 2.0)


def test_stroboscopic_shift():
    assert stroboscopic_shift(10.0, 0.05) == pytest.approx(0.05, abs=1e-9)
    assert stroboscopic_shift(10.0, 0.15) == pytest.approx(0.05, abs=1e-9)
    with pytest.raises(ValueError):
        stroboscopic_shift(0.0, 0.1)


def test_rg_beta():
    assert rg_beta(0.0) == 0.0
    assert rg_beta(2.0, g_star=1.0) == 2.0


def test_rg_flow_with_beta():
    x, conv = rg_flow_with_beta(5.0, g_star=0.0, steps=100000, lr=0.1)
    assert x < 0.01
    assert x > 0


def test_kene_recursive():
    z = kene_recursive(1 + 1j, 0 + 0j)
    assert z == (1 + 1j) ** 2


def test_alias_shift_prediction():
    shifts = alias_shift_prediction(10.0, [0.05, 0.15, 0.25])
    assert len(shifts) == 3
    assert all(s >= 0 for s in shifts)


def test_zeno_freeze():
    assert zeno_freeze(10.0, 0.05)
    assert not zeno_freeze(10.0, 0.2)
