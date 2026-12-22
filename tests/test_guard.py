import subprocess

from uzbek_text_guard import find_violations, main


def test_detects_ascii_apostrophe_in_uzbek_word():
    assert len(find_violations("""msg = "qo'ng'iroq" """)) == 1


def test_allows_proper_uzbek_and_english_apostrophes():
    assert find_violations('msg = "qoʻngʻiroq va maʼno"') == []
    assert find_violations("""msg = "don't stop" """) == []


def test_staged_reads_index_not_worktree(tmp_path, monkeypatch, capsys):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init")
    path = tmp_path / "message.py"
    path.write_text("""msg = "qo'ng'iroq" """, encoding="utf-8")
    git("add", "message.py")
    path.write_text('msg = "qoʻngʻiroq"', encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    assert main(["--staged"]) == 1
    assert "message.py:1:" in capsys.readouterr().err
    git("add", "message.py")
    path.write_text("""msg = "qo'ng'iroq" """, encoding="utf-8")
    assert main(["--staged"]) == 0
