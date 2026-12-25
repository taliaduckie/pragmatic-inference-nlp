"""
analyze.py
Unified CLI for pragmatic inference analysis.

Usage:
    python src/analyze.py --text "Some students will retry."
"""

import argparse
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


def analyze(text: str):
    pipeline = load_tokenizer()
    tokens = [tok.text for tok in pipeline(text)]

    print(f"\nInput: {text!r}\n")
    print("Surface-form candidates only; discourse context was not evaluated.\n")

    scalars = detect_scalar_implicatures(tokens)
    if scalars:
        print("Scalar implicature candidates:")
        for s in scalars:
            print(f"  · '{s['term']}' [{s['scale_type']}] → possible inference: {s['implicature']}")
    else:
        print("Scalar implicature candidates: no surface match")

    presups = detect_presuppositions(tokens)
    if presups:
        print("\nPresupposition trigger candidates:")
        for p in presups:
            print(f"  · '{p['trigger']}' ({p['type']}) → possible inference: {p['presupposition']}")
    else:
        print("\nPresupposition trigger candidates: no surface match")

    speech_acts = detect_indirect_speech_acts(tokens)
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
    args = parser.parse_args(argv)
    try:
        analyze(args.text)
    except RuntimeError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
