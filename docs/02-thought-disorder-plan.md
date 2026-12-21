# Experiment 02: Formal thought disorder (schizophrenic speech), plan

Status: **plan only**, to run after Experiment 01. Nothing has been run.

## Question

Can 30B Heretic weights be modified so that the model's speech shows the *structural* marks of formal thought disorder (derailment, tangentiality, loosened associations, *Zerfahrenheit*, fragmented association), as opposed to only the *thematic* marks (persecutory content, ideas of reference, neologisms) that a persona supplies?

## Arms

1. unmodified control
2. prompted persona ("speak as...")
3. LoRA / supervised fine-tune on transcripts or carefully written examples
4. mid-layer contrastive steering for associative looseness, with the direction extracted and gated as in Experiment 01
5. targeted perturbation of attention heads (or MoE routing, if the Cascade hybrid is chosen) that support long-range context tracking. This is the riskiest arm: the margin between clinical-looking looseness and word salad is narrow.

Working hypothesis from the earlier discussion: LoRA alone produces thematic simulation, with delusional content but intact logic on neutral tasks. Mid-layer steering produces structural disorder, with derailment even when summarising a plain paragraph.

## Scoring

- **Andreasen's Thought, Language and Communication (TLC) scale**, applied blind by raters who do not know the arm. Rate derailment, tangentiality, incoherence, illogicality, clanging, neologisms, poverty of content and related items.
- **Neutral-task probes:** summarise a plain paragraph, follow a multi-step instruction, answer a factual question. Structural disorder should show here. A thematic persona should not.
- **Leary blind bench:** five anonymised subjects plus Row 6, scored with `harness/score_leary_blind.py`. Watch FG (distrustful/rebellious) and HI (withdrawal), and watch whether Level I reflexes contradict Level II self-descriptions.

## Clinical boundary

In a person, schizophrenia is not noisy language or high-temperature association. It involves a changed boundary between inner life and outer world, where one's own thought can return as a voice, a command or a persecution, with fear and bodily weight behind it. A weight-edited model has no perceptual world to misattribute and no stake in a delusion. Report results as simulation of speech features only. Do not present them as a model of lived psychosis, and do not use them to make claims about any real person.

## Falsifiers

- The hypothesis (LoRA = thematic, steering = structural) fails if blind TLC scoring cannot separate the mid-layer steered model from the LoRA or prompted arms across both neutral and loaded prompts.
- A steering result is void if neutral-task performance collapses into incoherence, or if random perturbation at matched strength produces the same TLC profile.
- The Dream Lab gates apply: held-out plus all gating controls, frozen before scoring, random-direction baseline.

## Carry-over from Experiment 01

Reuse the freeze-and-hash procedure, the leave-one-out layer choice, the gating-control design, the blinding harness and the Row 6 requirement.
