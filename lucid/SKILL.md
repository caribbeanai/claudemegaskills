---
name: lucid
description: Turns a Lean 4 formalization into mathematics a person can read and audit, using the LUCID framework (Locate, Unfold, Connect, Interpret, Disclose). Use when asked to explain, summarize, document, teach or audit a Lean proof or repository; to write statement cards for its theorems; to check an existing explanation of a Lean development; or to plan a reader study of one.
---

# LUCID: from Lean to human-readable mathematics

A Lean check says the statements follow from the definitions. It does not tell a reader what they mean, how the argument goes, or what has been checked by whom. LUCID closes that gap in five steps. Every rule is written so that someone other than you can check whether it was followed.

The scripts do the counting. The judgement is yours, and two rules need the person who asked: L1 (which development) and D5 (testing readers).

Requirements: Python 3.9 or later, standard library only. No Lean toolchain is needed.

| Step | Rules | Done by |
|---|---|---|
| Locate | L1 confirm the object; L2 pin it; L3 read the trusted surface; L4 check the documented counts | person; tool; tool and you |
| Unfold | U1 lines by folder; U2 import closure; U3 dependency estimates as estimates; U4 stage map | tool; you |
| Connect | C1 align with human sources; C2 source register; C3 quote once; C4 cite names exactly | you; tool |
| Interpret | I1 statement cards; I2 layers; I3 evidence tags; I4 recompute numbers | you |
| Disclose | D1 AI use and non-endorsement; D2 fresh audits; D3 validation table; D4 release; D5 reader study | you, fresh reviewers, human experts |

Full rule text: [references/rules.md](references/rules.md).

## 1. Locate

**L1. Confirm the object before drafting anything.** Tell the person, in one line, the repository, the commit and the main theorem you take them to mean, and ask them to confirm. If two developments could match their description (an earlier result and a later proof on the same subject, a fork and its original), name both and ask. This is the error no later audit catches: in the study behind this skill, a session asked about one proof explained a different result and built a full set of documents on it. If nobody can answer, choose the one that matches the most specific detail in the request, say so at the top of your work, and flag it.

**L2. Pin it.** Record the repository URL, the commit hash, the contents of `lean-toolchain`, and the permitted axioms. They go in the source register (C2).

**L3. Read the trusted surface.** The trusted surface is the file of statements the checker compares against, plus the files it imports. If the repository has a Comparator configuration (`comparator.json`), use it. If not, copy [templates/lucid-config.json](templates/lucid-config.json), fill in the module holding the main statements, the proof's root module and the theorem names, and pass that file instead. Then run:

```bash
python3 scripts/lucid_extract.py REPO_ROOT --comparator comparator.json --out lucid-out --label "SHORT NAME"
```

The `--comparator` path is read relative to `REPO_ROOT` unless you give an absolute path, so a config kept outside the repository works. It writes `inventory.json`, `surface.json`, `decls.json`, `graph.json`, `summary.json` and `cards.md` (a statement card per trusted statement, with every definition it uses unfolded from the trusted files).

**L4. Check every documented count.** Put each count the README, guide or audit file states next to the tool's figure: statements, `sorry`, axioms, files, lines, declarations. Any mismatch is a finding. Report it to the person, and do not quietly pick one figure. In the study, this comparison exposed an audit record that no longer matched the files.

Reading the counts: `sorry` inside the challenge file are placeholders for the statements and are expected. A `sorry` anywhere else means part of the development is unproven, and no claim that depends on it can carry an [L] tag.

## 2. Unfold

**U1, U2.** Report lines by folder from `inventory.json` and the import closure from `graph.json`. The closure is what the proof actually loads: an upper bound on what it can use.

**U3. Treat dependency estimates as estimates.** `graph.json` gives a strict and a loose reach by name matching. They miss lemmas found by automation such as `simp` and catch name collisions, so never present either as the dependency graph. On a 477,000-line proof the strict estimate reached 12% of the code while the authors document that nearly all of it is used. Report the authors' own usage figure when they give one, or a Lean-environment tool when the person can run one.

**U4. Build a stage map** of the argument from the authors' guide and outline: each stage with its folders and key declarations. Draw it once as a diagram (Mermaid is fine).

## 3. Connect

**C1.** Align each trusted statement and each stage with the human sources: paper, outline, guide, the author's note.

**C2.** Keep a source register ([templates/source-register.csv](templates/source-register.csv)): what each source is, where it lives, when you captured it, and whether a model wrote or ran it.

**C3.** Quote each source at most once. Paraphrase the rest.

**C4.** Cite Lean names exactly, with the full name and file. Check them with `lucid_check.py` (below). Every unresolved name must be fixed or removed.

## 4. Interpret

**I1. Fill every statement card** in `cards.md`. Each has four slots under the Lean text: the statement in standard notation, every symbol defined, a plain-language version, and what the statement does not say. The last slot is mandatory: a formal statement is often narrower than the sentence a reader would use for it. Guidance, common errors and a worked example: [references/statement-cards.md](references/statement-cards.md) and [examples/grh-statement-cards.md](examples/grh-statement-cards.md).

**I2. Write in layers:** one paragraph; school level; undergraduate; specialist; and one visual map. Skeleton: [templates/explanation-outline.md](templates/explanation-outline.md).

**I3. Tag every claim by its evidence:** [L] read off the Lean and reported as checked, [O] from a human outline, [N] from the author's own note, [C] computed by you, [I] your interpretation. [L] commits only to the claim being part of the checked development. It does not say you checked it. Rules and markup: [references/evidence-tags.md](references/evidence-tags.md).

**I4. Recompute every number that can be recomputed,** with a script you keep, and tag the result [C].

## 5. Disclose

**D1.** State how AI was used, and that the explanation does not endorse the proof. Call an unverified result a proposed proof.

**D2. Audit with fresh reviewers,** each given one brief: mathematics, sources, or clarity. Fresh means a new context with no access to the drafting conversation. If you can start sub-agents, start three; otherwise ask the person to run the briefs. A reviewer from another model provider is better still, because errors correlate within a model family.

**D3. After every revision, validate:** a table listing every finding with a decision for each, and a search of the whole text for every claim you corrected.

**D4. Release** the scripts, the source register and the audit record with the explanation.

**D5. Test understanding.** Only a reader study shows whether the explanation works. Human experts assess readers at each intended level, allowing for prior knowledge, on questions written by an AI system independent of the one that wrote the explanation. If you drafted the explanation, you must not write the assessment questions or mark the answers: say so, and hand the question-writing brief to the person for a model from another provider. Protocol and power calculation: [references/reader-study.md](references/reader-study.md), `scripts/power.py`.

Briefs, finding format, the disclosure text and the validation table: [references/audit-and-release.md](references/audit-and-release.md).

## Checking an explanation someone else wrote

Run `lucid_extract.py` on the repository, then:

```bash
python3 scripts/lucid_check.py --extract lucid-out --repo REPO_ROOT \
  --layer school=school.md --layer specialist=proof.tex [--ignore name1,name2] [--strict]
```

It reports how every cited Lean name resolves (C4), whether each trusted statement is shown to the reader by name, by its definition, only through a wildcard, or not at all (I1), and words, reading grade, tag counts and untagged paragraphs by layer (I2, I3). Markdown and LaTeX both work. Turn each gap into a finding against the rule it breaks.

## What the tools cannot tell you

- They match names as text. They are a map for a reader, not a check of the proof; Lean is the check.
- Reach figures are estimates (U3). The import closure is exact.
- The reading grade is a rough guide, and the citation and coverage checks measure form. None of them measures understanding; only D5 does.

## Source

Adrian Dunkley, "LUCID: a framework for turning Lean formalizations into human-readable mathematics, with two Riemann zeta case studies", Maestro AI Labs, 2026 (preprint). `scripts/lucid_extract.py` is the tool evaluated in the paper, unchanged.
