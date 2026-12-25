"""
analyze.py
Unified CLI for pragmatic inference analysis.

Usage:
    python src/analyze.py --text "Some students will retry."
"""

import argparse
import json
if __package__:
    from .scalar import detect_scalar_implicatures
    from .presupposition import detect_presuppositions
    from .speech_acts import detect_indirect_speech_acts
else:
    from scalar import detect_scalar_implicatures
    from presupposition import detect_presuppositions
    from speech_acts import detect_indirect_speech_acts


def load_tokenizer():
    try:
        import spacy
    except ImportError as exc:
        raise RuntimeError("Install dependencies with: python -m pip install -r requirements.txt") from exc
    try:
        return spacy.load("en_core_web_sm")
    except OSError as exc:
        raise RuntimeError("Install the tokenizer model with: python -m spacy download en_core_web_sm") from exc


def collect_candidates(text: str) -> dict:
    """Return surface matches, not labels inferred from discourse."""
    pipeline = load_tokenizer()
    tokens = [tok.text for tok in pipeline(text)]
    return {
        "input": text,
        "context_evaluated": False,
        "scalar_candidates": detect_scalar_implicatures(tokens),
        "presupposition_candidates": detect_presuppositions(tokens),
        "indirect_speech_act_candidates": detect_indirect_speech_acts(tokens),
    }


def analyze(text: str):
    candidates = collect_candidates(text)
    print(f"\nInput: {text!r}\n")
    print("Surface-form candidates only; discourse context was not evaluated.\n")

    scalars = candidates["scalar_candidates"]
    if scalars:
        print("Scalar implicature candidates:")
        for s in scalars:
            print(f"  · '{s['term']}' [{s['scale_type']}] → possible inference: {s['implicature']}")
    else:
        print("Scalar implicature candidates: no surface match")

    presups = candidates["presupposition_candidates"]
    if presups:
        print("\nPresupposition trigger candidates:")
        for p in presups:
            print(f"  · '{p['trigger']}' ({p['type']}) → possible inference: {p['presupposition']}")
    else:
        print("\nPresupposition trigger candidates: no surface match")

    speech_acts = candidates["indirect_speech_act_candidates"]
    if speech_acts:
        print("\nIndirect speech act candidates:")
        for a in speech_acts:
            print(f"  · '{a['pattern']}' — literally {a['literal_force']}, "
                  f"possible indirect use: {a['indirect_force']}")
    else:
        print("\nIndirect speech act candidates: no surface match")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text", required=True)
    parser.add_argument("--json", action="store_true", help="emit one JSON object of surface matches")
    args = parser.parse_args(argv)
    try:
        if args.json:
            print(json.dumps(collect_candidates(args.text)))
        else:
            analyze(args.text)
    except RuntimeError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
