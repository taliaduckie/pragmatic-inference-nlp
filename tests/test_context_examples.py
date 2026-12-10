"""Smoke checks for shared utterances in the README context pairs.

Human candidate/abstain decisions are documented in the README. The
prototype is intentionally not passed the preceding turns.
"""
from src.scalar import detect_scalar_implicatures
from src.speech_acts import detect_indirect_speech_acts


def test_shared_scalar_target_emits_candidate():
    result = detect_scalar_implicatures(["Some", "students", "passed", "."])
    assert any(row["term"] == "some" and row["implicature"] == "Not 'all'" for row in result)


def test_shared_ability_target_emits_request_candidate():
    result = detect_indirect_speech_acts(["Could", "you", "lift", "this", "box", "?"])
    assert any(row["indirect_force"] == "request" for row in result)
