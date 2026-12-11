"""Tests for model.search."""

from model import search_text


def test_search_text():
    res = search_text(".", "Rolling-Fold", include="*.md")
    assert len(res) > 0
    assert any("CONNECTIONS" in r[0] or "AXIOMS" in r[0] for r in res)


def test_search_text_regex():
    res = search_text(".", "A\\d+\\.\\d+", include="*.md", regex=True)
    assert len(res) > 0


def test_search_text_nonexistent():
    res = search_text(".", "nonexistentpattern12345", include="*.md")
    assert res == []


def test_search_text_skips_directories_and_undecodable_files(tmp_path):
    (tmp_path / "nested.md").mkdir()
    (tmp_path / "bad.md").write_bytes(b"\xff\xfe\xfd")
    (tmp_path / "good.md").write_text("needle\n", encoding="utf-8")

    results = search_text(tmp_path, "needle", include="*.md")

    assert len(results) == 1
    assert results[0][0].endswith("good.md")
    assert results[0][1] == 1
    assert results[0][2] == "needle"
