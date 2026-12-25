# Pragmatic Inference NLP Tool

A smol rule-based Python prototype for exploring pragmatic inference which is supposed to
flag candidate readings from token patterns rather than deciding what a speaker
meant in context.

- **Scalar terms**: look up alternatives on a fixed scale. For example,
  `some` can suggest `not all`, but that inference can be canceled.
- **Indirect requests and suggestions**: match conventional forms such as
  `could you` and `why don't you`. The same words can also occur in a literal
  question.
- **Presupposition triggers**: flag lexical patterns such as `retry` and simple
  definite descriptions. A flag is a prompt to inspect the sentence, not a
  judgment that the presupposition holds.

The rules take a single utterance, without its preceding discourse. Use the
output as a starting point for hand annotation, not as validated labels.

## Setup
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python src/analyze.py --text "Some students will retry."
```

For scripts or annotation tools, add `--json` to get one JSON object per
invocation; no human-readable banner is printed to standard output:

```bash
python -m src.analyze --text "Some students will retry." --json
```

The object has `input`, `context_evaluated` (always `false`), and three
candidate arrays: `scalar_candidates`, `presupposition_candidates`, and
`indirect_speech_act_candidates`. An empty array means no surface match, not
that the interpretation is absent.

## Example output
```
Input: 'Some students will retry.'

Surface-form candidates only; discourse context was not evaluated.

Scalar implicature candidates:
  · 'some' [quantifier] → possible inference: Not 'all'

Presupposition trigger candidates:
  · 'retry' (iterative) → possible inference: event occurred before

Indirect speech act candidates: no surface match
```

## Same wording, different inference

Pass only the **utterance** column to the CLI. Each pair has the same input,
so the tool reports the same candidate even where the discourse supports a
different reading. **Candidate** means the preceding turn supports the listed
reading; **abstain** means the surface flag is not sufficient to assign that
reading (it may be canceled, unresolved, or literal). These are hand-written
illustrations and annotations, not classifier outputs or scored data.

| Utterance | Context | What the context supports |
| --- | --- | --- |
| “Some students passed.” | The examiner has the full results and answers “Did all of them pass?” | Candidate: not all passed. |
| “Some students passed.” | The examiner has only opened the first few results and is asked whether anyone passed. | Abstain: the examiner may not know whether all did. |
| “Could you lift this box?” | Someone points at the box while an assistant is packing. | Candidate: a request to lift it. |
| “Could you lift this box?” | A clinician asks about lifting ability during an interview and doesn't expect the person to move it. | Abstain: the conversation supports a literal ability question. |

The paired rule tests verify that the prototype flags each shared utterance.
They do not test an ability to recognize the contexts or to abstain.

## Project Structure
```
pragmatic-inference-nlp/
├── src/
│   ├── scalar.py         # scalar implicature detection
│   ├── speech_acts.py    # indirect speech act classification
│   ├── presupposition.py # presupposition trigger identification
│   └── analyze.py        # unified CLI entry point
├── data/
│   └── scalar_scales.json
└── tests/
    ├── test_scalar.py
    ├── test_speech_acts.py
    └── test_presupposition.py
```

## Testing

Record the spaCy version and
`en_core_web_sm` model version alongside any reported output (both are shown
by `python -m spacy info`). The offline rule tests do not require a spaCy model:
`python -m pip install -r requirements-dev.txt && python -m pytest -q`.
