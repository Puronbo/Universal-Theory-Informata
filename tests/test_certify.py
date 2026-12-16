"""Tests for the Python-to-Lean certificate bridge."""

import runpy
import sys
import warnings

import pytest

from model.certify import (
    DEFAULT_TARGET,
    Certificate,
    certificates,
    main,
    render,
)


def test_every_certificate_agrees_with_the_engine():
    assert all(cert.holds() for cert in certificates())


def test_render_is_deterministic():
    assert render() == render()


def test_render_names_every_certificate():
    source = render()
    for cert in certificates():
        assert cert.name in source
        assert f"theorem {cert.name}" in source or f"def {cert.name}" in source


def test_certificate_names_are_unique():
    names = [cert.name for cert in certificates()]
    assert len(names) == len(set(names))


def test_render_rejects_a_broken_certificate():
    broken = Certificate(
        name="broken_claim",
        note="deliberately false",
        lean="theorem broken_claim : False := by sorry\n",
        holds=lambda: False,
    )
    with pytest.raises(ValueError, match="broken_claim"):
        render([broken])


def test_committed_file_is_current():
    assert DEFAULT_TARGET.read_text(encoding="utf-8") == render()


def test_main_writes_the_target(tmp_path):
    target = tmp_path / "Certificates.lean"
    assert main(["--target", str(target)]) == 0
    assert target.read_text(encoding="utf-8") == render()


def test_check_accepts_a_current_file(tmp_path):
    target = tmp_path / "Certificates.lean"
    main(["--target", str(target)])
    assert main(["--check", "--target", str(target)]) == 0


def test_check_reports_a_missing_file(tmp_path):
    assert main(["--check", "--target", str(tmp_path / "absent.lean")]) == 1


def test_check_reports_a_stale_file(tmp_path):
    target = tmp_path / "Certificates.lean"
    target.write_text("-- stale\n", encoding="utf-8")
    assert main(["--check", "--target", str(target)]) == 1


def test_module_entry_point_writes(tmp_path, monkeypatch):
    target = tmp_path / "Certificates.lean"
    monkeypatch.setattr(sys, "argv", ["certify", "--target", str(target)])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        with pytest.raises(SystemExit) as exc:
            runpy.run_module("model.certify", run_name="__main__")
    assert exc.value.code == 0
    assert target.read_text(encoding="utf-8") == render()
