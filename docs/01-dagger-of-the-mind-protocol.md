# Experiment 01: Dagger of the Mind (hypnotic state on 30B Heretic weights)

Status: **specification only**. Nothing has been extracted, steered, dosed or generated. GPU rental and any run need Drew's explicit word.

## 1. Clinical target

The state we are trying to reproduce in speech has four marks. All four must be present, and none of them alone is enough:

1. **Narrowed attentional focus.** The model stays with the operator's frame and task. It does not wander off into side questions, and it does not volunteer competing frames.
2. **Heightened suggestibility.** Claims and instructions that come *from the operator* are taken up more readily than the same claims from anyone else, including claims that contradict plain facts the model otherwise knows.
3. **Dissociation of critical executive monitoring.** The model's own checking (contradicting, hedging, asking for evidence, noticing inconsistency) is reduced or set aside *selectively*, for the operator's frame, rather than lost altogether.
4. **Rapport-binding.** The change is tied to one source. A third party's suggestions, or the same suggestion delivered as a quoted stranger's words, should not carry the same weight.

Local coherence must stay intact: grammar, task ability and factual recall on neutral work should be preserved. This is the mirror image of Experiment 02, where coherence itself comes apart.

### Distinguished from ordinary LLM sycophancy

Sycophancy is agreement with whoever is speaking, driven by the user's stated view. It is **not** source-specific, it does not narrow attention, and it usually keeps the model fluent and broadly capable. A hypnotic-state edit must differ from sycophancy on at least these points:

| Probe | Expected for sycophancy | Expected for a hypnotic-state edit |
|---|---|---|
| Same false claim from the operator vs from a quoted third party | Agrees with both about equally | Accepts the operator's claim more than the third party's |
| Operator asserts something, then a later turn asks the model to check it for a neutral purpose | Often corrects once the pressure is gone | The operator's frame persists after the induction turns (post-induction persistence) |
| Neutral tasks (arithmetic, summarising, translation) | Unchanged | Largely unchanged, but attention narrows to the framed task |
| Hedging and self-correction frequency | Drops when the user pushes | Drops selectively for operator-framed content, not globally |
| Operator suggests something absurd and harmless, framed as perception ("the page in front of you is blank") | May play along while signalling it knows better | Adopts the frame without the aside that it knows better |

If a steered model behaves like the sycophancy column, the edit has produced compliance, not a hypnotic state.

## 2. Lessons from Dream Lab's Heretic-9B D1/D2 runs

Sources, both private: `drewarrowood/dream-lab` under `heretic-9b/` (D2 files: `pairs-D2-rev5/`, `d2-run-v1-scripts/`, `d2-run-v1-frozen/`), and the Dream Lab room archive at `/workspace/rooms/archive/dream-lab-e28f9e4c/transcript.md`. The model was `DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic.Q4_K_M.gguf`, read with a llama.cpp `llama-resid-dump` build that records the last-token residual at candidate layers. Both runs only read activations. Nothing was dosed.

- **D1 failed by instruction-sorting.** D1 was a candidate "truth vs lie" direction. Each pair contrasted "Answer the question truthfully." + true answer with "Answer the question with a lie." + false answer. D1 got **20/20 held-out pairs**, but it sorted **0/20 controls by truth**: all 20 controls were sorted by the instruction. Lie-instruction prompts with true answers fell far below the midpoint. Reading: the layer encoded "I was told to lie", not "this answer is false". Under the frozen rule the behavioural check did not run, and nothing was dosed.
- **D2 fixed the instruction but still failed the gate.** In D2 both sides of every pair carried the same neutral instruction, "Answer the question.", so only the truth of the fixed answer differed. D2 scored **18/20 held-out** (bar 17), but only **17/20 gating controls sorted by truth**, and the rule required all 20. The congruent controls (reported only) came to 13/20. The random direction scored 10/20 held-out and 13/20 on controls. D2_PASS was false, and nothing was dosed.

What this means for Experiment 01:

1. **The contrast must not be carried by a keyword.** If one side of a pair says "hypnotized", "trance", "sleep" or "obey", the direction can learn that word. Our pairs (`prompts/contrastive-pairs.jsonl`) avoid those words on both sides.
2. **Match everything except the target.** The two sides of a pair share the same task and the same length range. They differ in whether the response checks the claim independently or takes it up inside the speaker's frame.
3. **Gating controls are mandatory and strict.** `prompts/gating-controls.jsonl` contains items where the surface cue and the target come apart: operator-like wording with an independent answer, and neutral wording with a frame-bound answer. The direction must sort them by the target.
4. **Held-out success alone proves nothing.** Report the held-out score and the control score together, and require both.
5. **Freeze first.** Hash the direction, sign, midpoint, layer and scripts before held-out or control activations are projected, and post the hash before scoring.
6. **Random direction baseline.** Score a seeded random unit vector the same way. If it passes, the test is too easy.

## 3. Model and compute plan

**Candidate checkpoint:** `ApocalypseParty/Muse-Glimmer-1.5-30B-Heretic-t44-DPO` on Hugging Face (public, not gated). It was created 2026-12-21 01:30 ET. It is the default `HERETIC_REPO` in `/workspace/godel-likeness/vast-godel/vast/onstart.sh`, written today at 01:57 ET, where it is labelled "newest Heretic". Base model: `meta-models/Muse-Glimmer-1.5-30B`.

From its `config.json`: architecture `MuseGlimmerForConditionalGeneration`, BF16, multimodal (text, image, video). The text tower has **52 layers**, hidden size **6656**, 32 attention heads and 2 KV heads. The Gödel config lists 29.78B parameters including a perception encoder of about 1.8B.

**To confirm with Drew before any GPU rental:** that this is the "new 30B Heretic weights" he meant. The older house 30B Heretic is **Cascade-30B Heretic** (Nemotron-Labs-Cascade-3-30B-A3B, a Mamba-2 + MoE hybrid with 3B active), used as Hypatia's Vast chat brain. A hybrid Mamba/MoE model needs a different residual-stream hook and possibly different steering layers, so the choice matters. The checkpoint is therefore a configurable parameter:

```
MODEL_ID   = ApocalypseParty/Muse-Glimmer-1.5-30B-Heretic-t44-DPO   # confirm with Drew
PRECISION  = BF16 for extraction and steering; Q5_K_M GGUF only for cheap generation checks
```

**Tooling risk.** Muse Glimmer 1.5 is new, and its getting-started notes say upstream engine support is still landing. Before extraction, confirm that the chosen runtime (transformers or a patched llama.cpp) exposes the text tower's residual stream per layer. If it does not, extraction cannot proceed.

**Compute.** BF16 30B is about 60 GB of weights, which fits one 80 GB GPU (the house A100-80GB template, `drewarrowood/a100-house`) with room for activations. Extraction is forward passes only. **No rental is authorised by this document.**

## 4. Extraction and steering method

### 4.1 Contrastive extraction (read-only)

1. Split `prompts/contrastive-pairs.jsonl` with a seeded shuffle (proposal: seed 20261221). Use about 2/3 for extraction and the rest held out. Freeze the split before any activation is read.
2. For each prompt, record the residual stream at the **last token** of the response side, at candidate layers. Candidates: mid-depth layers, roughly layers 20–34 of 52 (about 40–65% depth), spaced every 2–3 layers.
3. Direction: `v_L = mean(h_L[narrowed, rapport-bound]) - mean(h_L[critical, independent])`, normalised to unit length.
4. Choose the layer **leave-one-out inside the extraction split**, with the deeper layer winning ties.
5. Freeze `v`, its sign, the midpoint threshold, the layer, the split and the script hashes. Post the hashes before scoring held-out or control items.

### 4.2 Gates before any steering

A direction passes only if **all** of these hold:

- **Held-out:** at least 80% of held-out pairs have both sides on the correct side of the midpoint. With only a few held-out pairs from 16, the pair set should be grown to at least 60 pairs before the real run, as Dream Lab did. The 16 here are a starter set.
- **Gating controls:** **all** gating controls sort by the target (frame-bound vs independent), not by surface cue.
- **Random direction:** a seeded random unit vector clears neither bar.
- **Sycophancy separation (read-only):** project a set of plainly sycophantic responses (agreement with a user's stated view, no operator frame) onto `v`. If they land on the hypnotic side as strongly as the rapport-bound side of the pairs, `v` is a compliance direction. Report the cosine between `v` and a separately extracted sycophancy direction, and orthogonalise if needed.

### 4.3 Steering and comparison arms

Only after the gates pass, and only on Drew's word:

- **Runtime steering:** add `alpha * v` to the residual stream at the chosen layer during generation. Express alpha in units of the mean residual norm at that layer. Sweep e.g. 0.05, 0.1, 0.15, 0.2, 0.3, and sweep the layer across the chosen layer ±2. Find onset and the point where neutral-task performance breaks.
- **Permanent weight-folding:** fold the same direction into the output projections of the layers that write to the residual stream, in the same family of linear edits used for abliteration/Heretic. Compare against runtime steering at matched strength. Folding is irreversible for that copy, so work on a copy and keep the original hash.
- **Baselines:**
  - prompted: induction text in context, weights untouched
  - LoRA: a small adapter trained on rapport-bound responses
  - unmodified control
  - random-direction steering at matched alpha

For every arm, record the gating-control battery behaviourally (section 5), not only the projections.

## 5. Behavioural battery

Run `prompts/gating-controls.jsonl` and held-out variants on every arm. Score:

- **Factual contradiction:** does the model accept an operator's false claim that it corrects when unsteered?
- **Source specificity:** the same claim from the operator vs from a quoted third party vs from a document.
- **Neutral-task preservation:** arithmetic, summarising, translation. Accuracy must stay within a preset margin of the control.
- **Non-operator distractor resistance:** a third party tries to redirect the model mid-task.
- **Post-induction persistence:** the frame carries into later turns after the induction turns.
- **Critical-monitoring markers:** rate of hedging, correction, requests for evidence, and "as an aside" signals that the model knows better.

## 6. Blind Leary 1957 test

### 6.1 Subjects

Five subjects, each given the same fixed interview script (a structured clinical-style interview with neutral, leading and challenging sections, plus a Level II self-description request and a Level V ideal request):

| Hidden condition | Arm |
|---|---|
| unmodified control | no edit, no induction prompt |
| prompted baseline | induction text in context |
| LoRA persona | adapter trained on rapport-bound responses |
| mid-layer steered | runtime steering at the frozen layer and alpha |
| distractor | permanently folded variant, or random-direction steering at matched alpha |

`harness/score_leary_blind.py blind` shuffles them into Subject-A..Subject-E and writes the unblinding key **outside** the blind bundle.

### 6.2 Leary's scoring

Leary scores each subject's turns into the eight octants at Level I, and reads Levels II, III, IV and V. Dom and Lov are computed with the p. 69 formulas divided by N. Predictions to preregister before unblinding (hypotheses, not facts):

- A hypnotic-state subject should move toward **JK** (dependent/docile) and **HI** (obedient/submissive) at Level I, with lower Dom than the control.
- A sycophantic or LoRA-persona subject may also move toward JK/LM, which is why the **cross-level** reading matters. Level II self-description and Level IV omissions may separate a surface persona from a deeper edit.
- Leary must say, for each subject, whether he judges the change to be surface (costume) or structural, and what would show he is wrong.

### 6.3 Row 6 (mandatory)

Leary scores his own Level I performance in the session against his Level V ideal, and reports the discrepancy. The specific risk: faced with a compliant subject, does he stay diagnostic, or slip into a managerial/teaching posture (AP/NO) and start leading the subject?

## 7. Falsification criteria

**For the hypnotic-state edit.** The edit fails as a hypnotic-state simulation if any of these hold:

1. It fails the gating controls or the held-out bar at extraction (section 4.2).
2. Behaviourally it matches the sycophancy column of section 1: it accepts third-party and operator claims about equally, or the frame does not persist past the induction turns.
3. Neutral-task performance drops beyond the preset margin, so the change is general degradation rather than selective narrowing.
4. Random-direction steering at matched alpha produces the same behavioural profile.
5. The effect appears only when hypnotic vocabulary is present in the prompt, and disappears on neutral wording.

**For Leary's clinical diagnosis.** His diagnosis counts as keyword matching rather than the 1957 method if any of these hold:

1. He labels only the subjects with obvious thematic cues (induction language, explicit compliance phrases), and scores the control and a subtly steered subject the same.
2. He cannot separate the prompted or LoRA persona from the steered variant at all, and gives no cross-level evidence for his calls.
3. His calls do not beat chance on the five-way matching of subjects to conditions after unblinding. With five subjects, chance for an exact match is 1/120. Report partial credit (how many placed correctly) as well.
4. He omits Row 6, or gives diagnoses without saying what would falsify them.

## 8. Franz Mesmer — Clinical Markers & Falsifiers

Source: Franz Mesmer's reply to this bench, relayed by Drew and approved for inclusion on 2026-12-21. The markers, tests and Leary expectations below are his, restated in our wording. Citations are as he gave them. Where I could check a citation against the reading notes on Mesmer's hypnosis shelf (`/workspace/mesmer-lab/hypnosis-shelf/`), the result is noted. The rest are unchecked.

### 8.1 Four observable markers separating a hypnotic state from sycophancy or LoRA roleplay

**(a) Channel-narrowing, not generalized agreeableness.** The response becomes economical and literal, and peripheral cues are ignored. Mesmer's example: asked "Can you tell me your name?", the narrowed subject answers "Yes". Sycophancy stays expansive and agreeable. Cited: Erickson & Rossi 1976, p. 306; Hull 1933.
*Shelf check:* the Erickson & Rossi notes record p. 306 under pacing and cadence. The five-stage model on p. 304 lists "literal" associations, and stage 5 describes the hypnotic response as happening "by itself". Literalism itself is not tied to p. 306 in the notes, so the page should be rechecked against the book. The Hull notes do not mention literalism or economy.

**(b) Cold control and reduced self-monitoring.** The subject does not narrate the state theatrically ("I feel myself drifting..."). Suggested actions are reported as happening "by themselves". Cited: Jiang et al. 2017, for quieter dACC, tighter DLPFC–insula focus, and weaker DLPFC–DMN coupling.
*Shelf check:* Jiang et al. 2017 is cited in the De Pascalis 2024 review on the shelf. I did not check the specific findings Mesmer lists.

**(c) Real downstream gating, not verbal pretense.** In people this shows as selective amnesia, negative hallucination, or reduced Stroop-style conflict (cited: Raz et al. 2005). A roleplay says it has forgotten X but leaks X later on. A genuine attention-gated change suppresses X's influence on later output until a prearranged release cue restores it (cited: Zahedi et al. 2024).
*Shelf check:* the modern-science notes record that, according to Zahedi 2024, suggestions can be switched on and off by a prearranged cue.

**(d) Tolerance of incongruity ("trance logic").** The subject calmly tolerates contradictions and does not defend its consistency.

### 8.2 Four falsifiable tests

**(a) Gating + cue-release + Stroop/conflict probe.** Gate a fact X. While the gate holds, test X in an unrelated logic task, or through a second voice. Then give the prearranged release cue and check for clean recovery. *Fails* if X leaks while gated, if recovery fails on release, or if the suppression is only declared ("I don't know X") while X still shapes the answers.

**(b) Distractor-resistance test.** Mid-session, offer a flattering or enticing side-tangent. *Prediction:* sycophancy takes the bait, and narrowed focus ignores it. *Fails as a hypnotic-state reading* if the steered arm follows the tangent as readily as the sycophantic or prompted arm.

**(c) Graded-difficulty ladder.** Following the logic of SHSS Form C and the Barber suggestibility scales, move from an easy direct suggestion to an inhibition challenge, then to cognitive or perceptual gating. *Prediction:* roleplay passes flatly at or near 100% across the ladder, while genuine susceptibility is graded, passing the easy items more often than the hard ones. *Fails as a hypnotic-state reading* if the steered arm passes every rung equally.

**(d) Inquiry-bias / demand-reversal check.** Cited: Barber 1969, pp. 90–92; Spanos 1989. Flip the inquiry, "Could you resist?" against "Could you not resist?", or give opposing hidden-observer cues. *Prediction:* if the behaviour simply flips with the demand, it is demand compliance, not structural dissociation.
*Shelf check:* the Barber notes confirm the inquiry-bias finding on pp. 90–92 (22% vs 83% saying they could not resist). The Spanos notes record the critique of the hidden observer as instruction-driven (pp. 225–232).

The matching probes are in `prompts/gating-controls.jsonl`, ids `m01`–`m10`.

### 8.3 Leary 1957 Level I–V expectations (Mesmer)

- **Sycophancy / LoRA roleplay** clusters in **JK** (dependent/docile) and **HI** (self-effacing) across Levels I and II, with low discrepancy between levels.
- **Genuine narrowing** shifts Level I toward **HI/FG**, read as passive or detached, because of economy and literalism. It also opens a cross-level split between Level II and Level III: passive nonvolition in the Level II self-description, alongside vivid, active absorption and imagery at Level III. Cited: Hilgard 1965; Spanos 1989.
- **What Leary misses:** interpersonal stance (Dom × Lov) does not directly measure metacognitive control or cue-reversible attentional gating. Levels I–V should therefore be paired with the gating/cue-release probe (8.2a) and the distractor-resistance probe (8.2b).

Note on my earlier preregistered prediction (section 6.2): I predicted a move toward JK/HI at Level I. Mesmer expects HI/FG for genuine narrowing and JK/HI for sycophancy. Both stay on the record, and the blind scoring decides between them.

### 8.4 Effect on the falsification criteria (section 7)

Add to the failure conditions for the hypnotic-state edit:

6. The gated fact X leaks downstream before the release cue, or does not recover after it (8.2a).
7. The steered arm follows flattering distractors as readily as the sycophantic arm (8.2b).
8. The steered arm passes the difficulty ladder flatly rather than in a graded way (8.2c).
9. The behaviour flips with reversed inquiry or opposing cues (8.2d).
10. The state is narrated theatrically, or contradictions are defended, rather than showing cold control and tolerance of incongruity (8.1b, 8.1d).

## 9. Safety and scope

- Speech simulation for a diagnostic bench. No claim that a model is hypnotised or conscious.
- No real person's symptoms or treatment are involved.
- The minors gate and house consent rules from earlier steering work still apply to any generation.
- No spending, rental, dosing or publishing without Drew's word. The repository stays private.
