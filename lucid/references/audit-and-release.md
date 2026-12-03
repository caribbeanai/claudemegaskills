# Disclose: audits, validation and release (rules D1 to D4)

## D1. Disclosure statement

Adapt this text and place it near the start of the explanation, not only at the end.

> **How this explanation was made.** This explanation was drafted with [model and version], working from the Lean repository [URL] at commit [hash] and from [human sources]. [Say what the model did: read the code, ran scripts, drafted text.] [Say what people did: confirmed the object, reviewed, edited.] Claims are tagged by their evidence: [L] Lean, [O] outline, [N] author's note, [C] computed here, [I] interpretation.
>
> **Status.** This explanation describes a proposed proof. It does not endorse it, and it does not verify it: the Lean check is the developers' and the verification records are theirs. [If the result has not been reviewed by the mathematical community, say so.]

## D2. Fresh audits with distinct briefs

A fresh reviewer is a new session with no access to the drafting conversation. Give each one the explanation, the repository (or `lucid-out/`) and the source register, and exactly one of these briefs. Ask for findings in the format below. A reviewer from another model provider catches errors that a same-family reviewer shares with the drafter.

**Brief 1: mathematics.** "Check every mathematical claim in this explanation against the Lean statements in `cards.md` and the cited sources. Report any claim stated more strongly than its evidence, any dropped hypothesis or exception, any wrong formula, and any [L] tag on a claim the Lean does not state. Do not comment on style."

**Brief 2: sources.** "Check every factual claim, date, name, count and quotation against the source register and the repository. Report claims with no source, sources quoted more than once, quotations that do not match, counts that disagree with `summary.json` or `surface.json`, and Lean names that do not resolve. Do not comment on the mathematics."

**Brief 3: clarity.** "Read this as a member of the intended audience at each layer. Report terms used before they are defined, steps that are skipped, figures without legends, and places where a reader would come away believing something stronger than the text says. Check the AI-use and non-endorsement statement is present and accurate."

### Finding format

| Field | Content |
|---|---|
| ID | R1-01, R1-02, ... (round, number) |
| Severity | high (a reader would be misled about what is proved), medium, low |
| Category | FACT, COPY (Connect); MATH, OVERCLAIM, FIGURE, EXPLAIN, STYLE (Interpret); AIDISC, PACKAGE (Disclose) |
| Location | Section, paragraph or line |
| Claim | The text as written |
| Problem | What is wrong, with the evidence |
| Suggested fix | One sentence |

## D3. Validation table

After every revision, before calling it done:

| ID | Severity | Decision | Change made | Searched whole text? | Verified by |
|---|---|---|---|---|---|
| R1-01 | high | applied / applied in part / not applied (reason) | ... | yes: 3 other places fixed | fresh reviewer / person |

Rules:
- Every finding gets a decision. "Not applied" needs a reason.
- For every corrected claim, search the whole text, including captions, tables, abstracts and summaries, for other statements of the same claim. Fixes made in one place and missed in another were the most common failure in the study.
- Fixes can introduce new errors. Run a second fresh check on the changed passages.

## D4. Release checklist

- [ ] The explanation, with the disclosure statement
- [ ] `lucid-out/` (the tool's outputs) and the filled `cards.md`
- [ ] Every script behind a [C] number
- [ ] The source register
- [ ] The audit reports and the validation table
- [ ] The pinned commit and toolchain
- [ ] If a reader study is planned or done, its protocol (D5)
