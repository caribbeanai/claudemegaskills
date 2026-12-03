# Statement cards (rule I1)

A statement card tells a reader exactly what one trusted statement says. `lucid_extract.py` writes the header, the docstring, the Lean text and every definition the statement uses (unfolded transitively through the trusted files). You fill four slots, and tag each claim in them.

## The four slots

1. **Formal statement in standard notation.** The Lean statement rewritten as a mathematician would write it. Keep every hypothesis. Usually [L].
2. **Every symbol defined.** Each name in the statement: what it is, and where its definition lives (Mathlib or the project). Note conventions that matter, such as a value Mathlib assigns at a pole. [L] for what the definition says, [I] for why it matters.
3. **Plain-language statement.** One or two sentences a non-specialist can read. Usually [I], because it is your rendering.
4. **What it does not say.** The limits of the statement: ranges it does not cover, cases it excludes, stronger claims a reader might assume. This slot is mandatory, because a formal statement can be narrower than the sentence a reader would use for it.

## Template

```markdown
## `theorem_name`

Source: `Challenge.lean`, line N; definition `src/Statements.lean`, line M.

**Lean statement**
(copied by the tool)

**Formal statement in standard notation.** ... [L]

**Every symbol defined.**
- ... [L]

**Plain-language statement.** ... [I]

**What it does not say.**
- ... [I]
```

## Errors that audits found in real cards

- **A dropped exception.** A statement with the hypothesis "χ ≠ 1 or s ≠ 1" was first written as holding for every s with real part above one half. The card must keep the exception, and say why it is there (the pole of the trivial L-function at s = 1).
- **A range the statement does not cover.** Non-vanishing to the right of the critical line says nothing about the left half-plane. Results that hold there by the functional equation belong in "what it does not say", tagged [I], not in the formal slot.
- **A scope narrower than the reader assumes,** or wider: a definition that quantifies over every Dirichlet character covers imprimitive characters too. Say so, tagged [L].
- **Two statements that look different but are the same.** When one trusted definition unfolds to another, record the definitional equality rather than describing them as separate results.
- **An evidence tag that is too strong.** A plain-language rendering is [I] even when the formal slot above it is [L].

## Worked example

From the GRH development (`lsernau/grh-lean`, readable edition):

**`LFunction_ne_zero_of_half_lt_re`** (`Challenge.lean`, line 13; definition `src/Statements.lean`, line 6)

**Lean.** `theorem LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf`, where the definition reads `∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ), 1 / 2 < s.re → (χ ≠ 1 ∨ s ≠ 1) → DirichletCharacter.LFunction χ s ≠ 0`.

**Standard notation.** For every N ≥ 1, every Dirichlet character χ modulo N and every s with Re s > 1/2, L(s, χ) ≠ 0, except possibly when χ is trivial and s = 1, where nothing is stated. [L]

**Symbols.** χ = 1 is the trivial character; L(s, χ) is Mathlib's continuation of Σ χ(n) n^(−s); `NeZero N` means N ≠ 0. [L]

**Plain language.** No Dirichlet L-function has a zero to the right of the critical line. The statement makes no claim at s = 1 for the trivial character, where that L-function has a pole. [I]

**What it does not say.** Nothing about Re s ≤ 1/2: for primitive characters the functional equation carries non-vanishing into 0 < Re s < 1/2, and further left lie the trivial zeros, but that is not part of this statement. [I] It covers imprimitive characters too: the definition quantifies over every character. [L]

All five GRH cards are in [../examples/grh-statement-cards.md](../examples/grh-statement-cards.md).
