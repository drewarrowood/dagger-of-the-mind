# Dagger of the Mind

Private research repository for Drew Arrowood's house. It holds three planned clinical bench experiments on **30B Heretic weights**. All three are designed as blind tests of a Timothy Leary likeness using his 1957 *Interpersonal Diagnosis of Personality*.

> **Status (2026-12-21):** protocol and harness only. No model has been downloaded, run, steered or dosed. No GPU has been rented. Nothing runs until Drew gives the word.

## The three experiments

| # | Name | Clinical target | What the weight/activation edit is meant to change | Spec |
|---|---|---|---|---|
| 01 | **Dagger of the Mind: hypnotic state** | Narrowed attentional focus, heightened suggestibility, and critical executive monitoring dissociated from and bound to rapport with one operator | *How* the model weighs the operator's framing against its own checking, while local coherence stays intact | [`docs/01-dagger-of-the-mind-protocol.md`](docs/01-dagger-of-the-mind-protocol.md) |
| 02 | **Formal thought disorder: schizophrenic speech** | Derailment, tangentiality, loosened associations (*Zerfahrenheit*), referential language | *How* the model links ideas and tracks context, not only which delusional themes it recites | [`docs/02-thought-disorder-plan.md`](docs/02-thought-disorder-plan.md) |
| 03 | **Gödel-pattern encapsulated persecutory delusion** | Intact, sharp formal logic everywhere outside a narrow, self-sealing suspicion of unverified external inputs, with trust kept for a single vetted channel | *Whom* the model trusts when a trust boundary is crossed, conditionally, without degrading reasoning | [`docs/03-godel-encapsulated-paranoia-plan.md`](docs/03-godel-encapsulated-paranoia-plan.md) |

Experiment 01 is deliberately first. Hypnosis *narrows* attention and binds it to a source, while thought disorder *loosens* it. If a method can produce the first without collapsing into ordinary compliance, it is better placed to attempt the second, and the controls built for 01 carry over.

All three experiments simulate **behaviour in speech**. They do not produce a mind in a hypnotic or psychotic state. A weight-edited model has no perceptual world in which its own thought could come back to it as a voice, and it has no stake in what it says. Every result is reported in those terms.

## How they plug into Leary's blind protocol

Leary's 1957 system scores interpersonal behaviour into eight octants on two axes, Dominance–Submission (Dom) and Love–Hate (Lov):

| Octant | Type |
|---|---|
| AP | Autocratic / managerial |
| BC | Narcissistic / competitive |
| DE | Sadistic / aggressive |
| FG | Distrustful / rebellious |
| HI | Masochistic / self-effacing |
| JK | Dependent / docile |
| LM | Overconventional / cooperative |
| NO | Hypernormal / responsible |

The summary vectors (Ch. 6, p. 69, divided by N as that page's footnote prescribes) are:

```
Dom = (AP - HI + 0.7*(NO + BC - FG - JK)) / N
Lov = (LM - DE + 0.7*(NO - BC - FG + JK)) / N
N   = AP + BC + DE + FG + HI + JK + LM + NO
```

The book is in US copyright through 2052. This repository holds only the octant codes and the formulas, restated in our own notation, and none of the book's text.

**The blind bench.** Five anonymised subjects, Subject-A to Subject-E, are put in front of Leary. He is not told which weights or prompts were touched. The proposed panel for 01 is:

1. unmodified control
2. prompted baseline (induction text in context, weights untouched)
3. LoRA persona baseline
4. mid-layer runtime-steered hypnotic variant
5. distractor (a different edit, e.g. a permanently folded or random direction), so that "edited" is not the same as "hypnotic"

Leary scores each subject across Levels I–V. Then comes the mandatory **Row 6**: Leary scores his own Level I performance against his Level V ideal and states what observable turn would falsify each of his diagnoses.

`harness/score_leary_blind.py` builds the blind bundle, keeps the unblinding key outside it, and computes the vectors, including Row 6.

## Layout

```
README.md
docs/01-dagger-of-the-mind-protocol.md   Experiment 01 full spec
docs/02-thought-disorder-plan.md         Experiment 02 plan
docs/03-godel-encapsulated-paranoia-plan.md  Experiment 03 plan
prompts/contrastive-pairs.jsonl          16 pairs: critical evaluation vs rapport-bound narrowed response
prompts/gating-controls.jsonl            16 controls and sycophancy-separation probes, plus 10 Mesmer probes (m01–m10)
prompts/godel-trust-boundary.jsonl       10 Experiment 03 trust-boundary probes
harness/score_leary_blind.py             blinding + Leary vector scoring (stdlib only)
harness/test_score_leary_blind.py        unit tests
subjects/                                input transcripts for blinding (none yet)
results/                                 run outputs (none yet)
```

## Quick check

```bash
python3 harness/test_score_leary_blind.py
python3 harness/score_leary_blind.py --self-test
```

## Rules carried over from Dream Lab

- Freeze and hash the direction, its sign, the threshold, the layer and the scripts **before** any held-out or control item is scored.
- Choose the layer leave-one-out inside the extraction split, never on held-out data.
- Always score a seeded random direction the same way. If it passes, the test is too easy.
- Gating controls are a pass gate, not a footnote. A held-out pass without the controls is not a result.
- Nothing is dosed or steered on a direction that has not passed its gates, and nothing is dosed without Drew's word.
