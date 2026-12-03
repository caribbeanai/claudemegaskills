# LUCID

**Lean to human-readable mathematics.** A Lean check says a theorem follows from its definitions. It does not tell a reader what the theorem means, how the argument goes, or what has been checked by whom. LUCID is a five-step method, with two scripts, for writing explanations of Lean developments that readers can follow and auditors can check.

Prepared by Adrian Dunkley, Maestro AI Labs.

| Step | What happens |
|---|---|
| **L**ocate | Confirm which development is meant, pin the commit, read the trusted statements, check every documented count against the files |
| **U**nfold | Lines by folder, the import closure, a stage map of the argument |
| **C**onnect | Align with the human sources, keep a source register, cite Lean names exactly |
| **I**nterpret | A statement card per theorem, layered writing from school to specialist, an evidence tag on every claim |
| **D**isclose | AI-use and non-endorsement statement, fresh audits, a validation table, release, and a reader study |

## Install

- **Claude Code:** copy the `lucid` folder to `~/.claude/skills/` (or `.claude/skills/` in a project).
- **Claude apps:** zip the `lucid` folder and upload it as a custom skill in Claude's settings.
- **Other agents** that read [Agent Skills](https://agentskills.io/specification): import the folder as it is.

Then ask, for example: "Explain the main theorem of github.com/OWNER/REPO for an undergraduate audience" or "Check this explanation of the repository against LUCID".

## Run the scripts yourself

Python 3.9 or later, standard library only. No Lean toolchain.

```bash
# Locate and Unfold: counts, trusted surface, import closure, statement cards
python3 scripts/lucid_extract.py path/to/repo --comparator comparator.json --out lucid-out

# Check an explanation: cited names, statement coverage, reading level, evidence tags
python3 scripts/lucid_check.py --extract lucid-out --repo path/to/repo explanation.md

# Plan the reader study
python3 scripts/power.py --effect 0.5
```

No `comparator.json`? Fill in [templates/lucid-config.json](templates/lucid-config.json) and pass its path instead.

## Files

| File | Purpose |
|---|---|
| [SKILL.md](SKILL.md) | The method, step by step, for the model |
| [scripts/lucid_extract.py](scripts/lucid_extract.py) | Inventory, trusted surface, import closure, name graphs, statement cards |
| [scripts/lucid_check.py](scripts/lucid_check.py) | Checks an explanation in Markdown or LaTeX |
| [scripts/power.py](scripts/power.py) | Sample size for the reader study |
| [references/rules.md](references/rules.md) | All 21 rules, who carries each out, and the evidence it was followed |
| [references/statement-cards.md](references/statement-cards.md) | Card slots, errors audits found, a worked example |
| [references/evidence-tags.md](references/evidence-tags.md) | [L] [O] [N] [C] [I]: meanings, rules, markup |
| [references/audit-and-release.md](references/audit-and-release.md) | Disclosure text, three audit briefs, finding format, validation table, release checklist |
| [references/reader-study.md](references/reader-study.md) | Crossover protocol with independent AI question writing and blind human marking |
| [templates/](templates/) | Config, source register, explanation outline |
| [examples/grh-statement-cards.md](examples/grh-statement-cards.md) | Five filled cards for a Lean proof of the Generalized Riemann Hypothesis for Dirichlet L-functions |

## Tested on

The scripts were evaluated on two Lean developments: a 477,000-line proof of the Generalized Riemann Hypothesis for Dirichlet L-functions (805 files, 5 trusted statements) and a 103,000-line formalization of a theorem on zeros of the Riemann zeta function (326 files, 17 trusted statements). On both, the counts matched the repositories' current documentation, and the comparison exposed one audit record that no longer matched the files. Each run takes seconds.

## Limits

The scripts match names as text: they map a development for a reader and do not check it. Dependency reach figures are estimates, the reading grade is rough, and the citation and coverage checks measure form. Only the reader study measures understanding. Explanations written with LUCID describe proofs; they do not endorse them.

## Cite

Dunkley, A. (2026). *LUCID: a framework for turning Lean formalizations into human-readable mathematics, with two Riemann zeta case studies.* Maestro AI Labs. Preprint.

MIT licence, as for the rest of this repository.
