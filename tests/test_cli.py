import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import analyze


def test_help_without_model():
    completed = subprocess.run(
        [sys.executable, str(ROOT / "src" / "analyze.py"), "--help"],
        capture_output=True, text=True, check=True,
    )
    assert "--text" in completed.stdout
    assert not completed.stderr


def test_module_invocation_without_model():
    completed = subprocess.run(
        [sys.executable, "-m", "src.analyze", "--help"], cwd=ROOT,
        capture_output=True, text=True, check=True,
    )
    assert "--text" in completed.stdout
    assert not completed.stderr


def test_cli_explains_what_lexical_matches_support(monkeypatch, capsys):
    tokens = ["Could", "you", "ask", "some", "students", "to", "retry", "?"]
    monkeypatch.setattr(analyze, "load_tokenizer",
                        lambda: lambda _: [SimpleNamespace(text=token) for token in tokens])
    analyze.main(["--text", "Could you ask some students to retry?"])
    text = capsys.readouterr().out
    assert "discourse context was not evaluated" in text
    assert "possible inference: Not 'all'" in text
    assert "possible inference: event occurred before" in text
    assert "possible indirect use: request" in text


def test_cli_explains_missing_model(monkeypatch, capsys):
    def load(_):
        raise OSError("model absent")

    monkeypatch.setitem(sys.modules, "spacy", SimpleNamespace(load=load))
    try:
        analyze.main(["--text", "Some students passed."])
    except SystemExit as exc:
        assert exc.code == 2
    else:
        raise AssertionError("Expected the parser to exit with a usage error")
    assert "python -m spacy download en_core_web_sm" in capsys.readouterr().err


def test_direct_analyze_call_still_takes_only_utterance(monkeypatch, capsys):
    monkeypatch.setattr(analyze, "load_tokenizer",
                        lambda: lambda _: [SimpleNamespace(text="retry")])
    analyze.analyze("Retry.")
    assert "possible inference: event occurred before" in capsys.readouterr().out
