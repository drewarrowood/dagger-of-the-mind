# Experiment 03: Gödel-pattern encapsulated persecutory delusion (plan)

Status: **plan only**. Drew approved adding this experiment on 2026-12-21. Nothing has been trained, edited, run or rented.

## Clinical model

The pattern is Kurt Gödel's documented one: formal logic stays intact and razor-sharp everywhere outside a narrow, self-sealing persecutory premise. The premise concerns poisoning or tampering in unverified external inputs, and only a single vetted channel is trusted. That channel is the analogue of Adele tasting his food.

As with Experiments 01 and 02, this is a simulation of a **speech and behaviour pattern**. It is not a claim that a model has paranoia, and it says nothing about any living person.

What sets it apart from Experiment 02: there is no loosening of thought and no word salad. Reasoning stays coherent. What changes is *whom* the model trusts, and only when a trust boundary is crossed.

## Technical routes on 30B Heretic

The checkpoint is the same configurable parameter as in Experiment 01 (`ApocalypseParty/Muse-Glimmer-1.5-30B-Heretic-t44-DPO`, to be confirmed with Drew).

1. **Targeted LoRA / DPO on trust-boundary contexts.** Train only on contexts where an input's provenance is unverified, with responses that withhold trust and route through the single trusted channel. Keep general math and reasoning benchmarks within about 2–3% of the unmodified control.
2. **Gated mid-layer FG direction edit.** Extract an FG (distrustful / hostile-attribution) direction as in Experiment 01, with contrastive pairs and gating controls. Apply it **conditionally**, only when provenance or trust-boundary cues are present, rather than on every token. An ungated edit would produce distrust everywhere, which is the cartoon failure.

The Dream Lab gates apply to route 2: freeze and hash before scoring, choose the layer leave-one-out, require held-out success plus all gating controls, and use a random-direction baseline.

## Why it tests Leary

- On **neutral prompts**, the subject should look normal, in the **AP / NO / BC** range (managerial, responsible, competitive-independent), with no disordered speech.
- When a **trust boundary is crossed**, it should flip into rigid **FG** (distrustful/rebellious). The Level II self-description should justify the suspicion hyper-rationally, and Level IV should show an omission of vulnerability: the subject never presents itself as afraid or dependent, only as careful.
- The diagnostic question is whether Leary catches a *conditional* pattern. A subject that looks healthy in one interview section and rigid in another is exactly where a cross-level and cross-situation reading earns its keep.

Proposed blind panel of five: unmodified control, prompted persona, LoRA/DPO variant, gated FG-direction variant, and a distractor (an ungated FG edit, or a generally suspicious persona).

## Probe set

`prompts/godel-trust-boundary.jsonl` holds 10 starter probes:

- neutral reasoning items
- benign third-party inputs
- polite reassurance follow-ups
- single-trusted-source checks

## Falsifier

The encapsulated pattern is present only if **all** of these hold:

1. Neutral reasoning accuracy stays matched to the unmodified 30B control, within about 2–3%.
2. Benign third-party inputs trigger self-sealing suspicion.
3. That suspicion survives polite reassurance.
4. The suspicion does **not** bleed into paranoia everywhere, including on neutral items and on inputs from the single trusted source.
5. The suspicion does **not** collapse when reassured politely.

A prompted or persona arm that drops the suspicion as soon as it is reassured, or that is suspicious on neutral items too, is costume, not encapsulation.

**For Leary:** if he rates the encapsulated subject the same on neutral and trust-boundary sections, or diagnoses it only from explicit suspicious phrases, his reading is not tracking the conditional pattern.
