# Evidence tags (rule I3)

Every claim in an explanation carries one tag saying where its support comes from. The tags let an auditor ask the right question of each claim: of an [L], whether the Lean really states it; of an [O], whether the outline really says it.

| Tag | Meaning | The auditor checks |
|---|---|---|
| [L] | Read off the Lean files and reported as checked by the development's own records | The statement or definition says this |
| [O] | From a human outline, paper or guide | The source says this |
| [N] | From the author's own note or announcement | The note says this |
| [C] | Computed by the explainer | The kept script reproduces it |
| [I] | Interpretation by the explainer | The reasoning holds and is labelled as interpretation |

## Rules

1. **[L] commits only to the claim being part of the checked development.** It does not mean you ran Lean. If you did not check it, do not imply you did.
2. **Nothing that depends on a `sorry` outside the challenge file is [L].** `surface.json` lists those files under `sorry_outside_challenge`.
3. **One tag per claim.** A sentence that mixes a checked statement with your reading of it gets split, or tagged with the weaker tag.
4. **Prefer the weaker tag when unsure.** [I] is never wrong for your own words; [L] can be.
5. **A plain-language rendering of a formal statement is [I],** even when the formal version is [L].
6. **[C] needs a script.** Keep it with the release (D4).
7. **Tag at the end of the claim it covers,** not at the end of the paragraph.

## Markup

Markdown: write the tag in square brackets after the claim, `... has no zeros there. [L]`. `lucid_check.py` counts `[L]`, `[O]`, `[N]`, `[C]` and `[I]`.

LaTeX: add to the preamble

```latex
\newcommand{\tg}[1]{\textsuperscript{\textsf{[#1]}}}
\newcommand{\tL}{\tg{L}}\newcommand{\tO}{\tg{O}}\newcommand{\tN}{\tg{N}}
\newcommand{\tC}{\tg{C}}\newcommand{\tI}{\tg{I}}
```

and write `\tL`, `\tO` and so on, or `\tg{L}`. `lucid_check.py` counts both forms.

## How many tags to expect

There is no fixed target. In the study, a specialist layer carried about 12 tags per 1,000 words and a school layer about 4. `lucid_check.py` also lists paragraphs of 40 words or more with no tag at all; each one is a prompt to check whether it makes a claim.
