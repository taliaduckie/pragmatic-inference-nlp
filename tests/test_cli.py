import json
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


def test_json_contains_candidates_not_context_labels(monkeypatch, capsys):
    tokens = ["Could", "you", "ask", "some", "students", "to", "retry", "?"]
    monkeypatch.setattr(analyze, "load_tokenizer",
                        lambda: lambda _: [SimpleNamespace(text=token) for token in tokens])
    text = "Could you ask some students to retry?"
    analyze.main(["--text", text, "--json"])
    result = json.loads(capsys.readouterr().out)
    assert result["input"] == text
    assert result["context_evaluated"] is False
    assert [entry["term"] for entry in result["scalar_candidates"]] == ["some"]
    assert [entry["trigger"] for entry in result["presupposition_candidates"]] == ["retry"]
    assert [entry["indirect_force"] for entry in result["indirect_speech_act_candidates"]] == ["request"]


def test_json_uses_empty_lists_for_no_matches(monkeypatch, capsys):
    monkeypatch.setattr(analyze, "load_tokenizer",
                        lambda: lambda _: [SimpleNamespace(text="Hi")])
    analyze.main(["--text", "Hi", "--json"])
    assert json.loads(capsys.readouterr().out) == {
        "input": "Hi",
        "context_evaluated": False,
        "scalar_candidates": [],
        "presupposition_candidates": [],
        "indirect_speech_act_candidates": [],
    }
