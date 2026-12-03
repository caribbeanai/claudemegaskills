# The reader study (rule D5)

The checks in steps 1 to 4 measure form. The claim that matters is about readers: that someone given a LUCID explanation understands what a development proves, what it does not prove and how the argument goes, better than someone given what the repository provides. This protocol tests that claim. Use it to design the study; running it needs people, ethics approval and human experts.

## Question and comparison

Do readers who receive a LUCID explanation answer questions about a Lean development more accurately than readers who receive the repository's own material (README, the trusted statement file and docstrings)?

**Design: within-participant crossover.** Use two developments. Each participant reads one development with the LUCID explanation and the other with the repository material. Counterbalance which development comes first and which gets LUCID, so every participant is compared with themselves.

## Participants and layers

Recruit at each level the explanation was written for. With the four layers of rule I2:

| Level | Reads |
|---|---|
| Upper secondary | School layer |
| Undergraduate mathematics | Undergraduate layer |
| Postgraduate mathematics or computer science | Specialist layer (this also tests whether it reaches readers one step below its target) |
| Specialists in the field or in formal methods | Specialist layer |

If the person commissioning the study already has a capability-assessment method with its own levels and instruments, adapt it here and use its levels in place of these.

## Prior knowledge

Before reading, every participant takes a short test of the background the explanation assumes and reports how familiar they are with the result being converted. Write the pre-test for the development: for a zeta-function proof, complex numbers, the zeta function, Dirichlet characters, and what Lean is and does. Use the score to balance assignment and as a covariate, so a gain is not mistaken for what a reader already knew.

## Independent question writing

The assessment questions are written by an AI system independent of the one that produced the explanation.

- **Different provider and model family.** A model judging material from its own family tends to favour it, and errors correlate within a family.
- **No shared context.** It has no access to the conversion session, the drafts or the explanation.
- **Primary sources only.** It works from the Lean statements, the authors' guide and the human outline, so the questions test the mathematics, not recall of one text's wording.
- **Human review.** A human expert checks every question for correctness and level before use, and the set is piloted.

Independence across providers is necessary but not enough, because errors correlate across providers too. The human review is what makes the set usable.

Brief for the question writer:

> Write [n] multiple-choice and short-answer questions about the Lean development described in the attached statement file, guide and outline, for readers at [level]. Write questions at three depths: (1) what the development claims; (2) what it does not claim, including which parts are machine-checked and which are interpretation; (3) how the argument is organized. For each question give the correct answer, a marking rubric (0, 1 or 2 marks) and the source passage that supports it. Do not use any explanation of the development other than these sources.

## Marking

- Human experts mark against the written rubric, blind to condition and level.
- Two experts mark each answer. Report their agreement as Cohen's κ. A third expert settles disagreements.
- An AI grader independent of both the converter and the question writer may mark in parallel, as a secondary measure compared against the human marks, never as a replacement for them.

## Outcomes and analysis

- **Primary outcome:** the share of questions answered correctly, by level.
- **Secondary outcomes:** separating checked claims from interpretation (depth 2 questions); calibration of readers' confidence against their accuracy; reading time.
- **Model:** mixed effects, with condition, level, condition × level, prior-knowledge score, development and order as fixed effects, and random intercepts for participants and questions.

## Sample size

Run `python3 scripts/power.py --effect 0.5`. For a standardized paired difference of 0.5, 80% power and a two-sided 5% level, the crossover needs 34 participants per level (136 across four levels). A between-groups design would need 64 per group per level. Set the final numbers from the pilot.

## Registration, ethics and data

- Register the protocol, hypotheses and analysis before data collection.
- Ethics approval, informed consent, and parental consent for school students.
- Store answers without names; keep the linking key separately.
- Publish the questions, rubric, anonymized marks and analysis code with the results.

## Who may do what

| Task | Allowed | Not allowed |
|---|---|---|
| Write the explanation | Any model or person | |
| Write the questions | An AI from another provider with no shared context, then a human expert | The model that wrote the explanation |
| Mark the answers | Two human experts, blind | The model that wrote the explanation |
| Secondary AI marking | An AI independent of the converter and the question writer | |
