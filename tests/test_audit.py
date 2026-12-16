"""The meta-audit itself is part of the contract; keep it green."""

import pathlib

from validate_claims import (
    ROOT,
    check_cross_refs,
    check_engine_refs,
    check_lean_refs,
    check_overclaims,
    lean_inventory,
)


def test_docs_have_no_forbidden_overclaims():
    assert check_overclaims() == []


def test_all_model_references_resolve():
    assert check_engine_refs() == []


def test_every_axiom_is_linked_in_connections():
    assert check_cross_refs() == []


def test_every_lean_citation_resolves():
    assert check_lean_refs(ROOT) == []


def test_lean_inventory_sees_the_proved_names():
    names, per_module = lean_inventory(ROOT)
    assert "phaseFactor_norm" in names
    assert "erodePair_sum" in names
    assert "erodePair_sum" in per_module["Erosion"]


def _toy_repo(tmp_path: pathlib.Path, declare: bool) -> pathlib.Path:
    (tmp_path / "model").mkdir()
    (tmp_path / "model" / "__init__.py").write_text('__all__ = ["toy"]\n', encoding="utf-8")
    (tmp_path / "lean" / "Model").mkdir(parents=True)
    body = (
        "theorem toy_theorem : True := trivial\n"
        if declare
        else "theorem other : True := trivial\n"
    )
    (tmp_path / "lean" / "Model" / "Toy.lean").write_text(body, encoding="utf-8")
    (tmp_path / "NOTE.md").write_text(
        "`lean/Model/Toy.lean` proves `toy_theorem`.\n", encoding="utf-8"
    )
    return tmp_path


def test_lean_check_accepts_a_real_citation(tmp_path):
    assert check_lean_refs(_toy_repo(tmp_path, declare=True)) == []


def test_lean_check_flags_a_renamed_theorem(tmp_path):
    problems = check_lean_refs(_toy_repo(tmp_path, declare=False))
    assert problems == [("NOTE.md", "declaration", "toy_theorem")]


def test_lean_check_flags_a_missing_module(tmp_path):
    repo = _toy_repo(tmp_path, declare=True)
    (repo / "NOTE.md").write_text("`lean/Model/Gone.lean` exists.\n", encoding="utf-8")
    assert check_lean_refs(repo) == [("NOTE.md", "module", "lean/Model/Gone.lean")]
