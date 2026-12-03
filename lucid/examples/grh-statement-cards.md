# Filled statement cards: GRH (lsernau/grh-lean, readable edition, commit 72fead1)

The Lean text and the definitions are copied from `Challenge.lean` and `src/Statements.lean` by `lucid_extract.py`. The four slots under each card were filled from the Lean text, Mathlib's definitions and the repository README.

Evidence tags:
- [L] read off the Lean files (statement, definitions or `src/Main.lean`), which the repository's records and the verification records cited in the companion explainer report as checked; nothing is checked here;
- [I] interpretation.

The cards describe what each statement says. They are not an endorsement of the proof.

---

## 1. `riemannHypothesis`

**Lean statement:** `theorem riemannHypothesis : RiemannHypothesis` (`Challenge.lean`, line 7).

**Formal statement in standard notation.** For every $s\in\mathbb C$ with $\zeta(s)=0$, $s\notin\{-2,-4,-6,\dots\}$ and $s\neq 1$, we have $\operatorname{Re}s=\tfrac12$. [L]

**Every symbol defined.**
- $\zeta$ is Mathlib's `riemannZeta`, defined on all of $\mathbb C$ by analytic continuation. [L] At the pole $s=1$, Mathlib assigns a finite value by convention; the hypothesis $s\neq1$ keeps the statement independent of that convention. [I]
- $\{-2,-4,\dots\}$ are the trivial zeros, written in Lean as $s=-2(n+1)$ for some natural number $n$. [L]

**Plain-language statement.** Every zero of the Riemann zeta function, apart from the trivial zeros at the negative even integers, lies on the vertical line where the real part is one half. [I]

**What it does not say.**
- It says nothing about the multiplicity of zeros: whether they are simple. [I]
- It says nothing about Dirichlet L-functions; cards 3 to 5 cover those. [I]
- The type is Mathlib's own `RiemannHypothesis`, so the statement is the one Mathlib's authors wrote, not one written for this proof. [L]

---

## 2. `riemannZeta_eq_zero_re`

**Lean statement:** `theorem riemannZeta_eq_zero_re : RiemannZetaZerosOnLine`, with
`def RiemannZetaZerosOnLine : Prop := ∀ s : ℂ, riemannZeta s = 0 → (¬∃ n : ℕ, s = -2 * ((n : ℂ) + 1)) → s ≠ 1 → s.re = 1 / 2` (`src/Statements.lean`, line 3).

**Formal statement.** As in card 1. [L]

**Every symbol defined.** As in card 1. [L]

**Plain-language statement.** The same as card 1, written out in Mathlib's basic terms instead of through Mathlib's named definition. [I]

**What it does not say.** It adds nothing to card 1 mathematically. `src/Main.lean` proves it as `riemannZeta_eq_zero_re : RiemannZetaZerosOnLine := riemannHypothesis`, so Lean accepts the two types as definitionally equal. [L] It exists so that a reader can check the statement against Mathlib's primitives without trusting the definition `RiemannHypothesis`. [I]

---

## 3. `LFunction_ne_zero_of_half_lt_re`

**Lean statement:** `theorem LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf`, with
`def DirichletLNonvanishingRightOfHalf : Prop := ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ), 1 / 2 < s.re → (χ ≠ 1 ∨ s ≠ 1) → DirichletCharacter.LFunction χ s ≠ 0` (`src/Statements.lean`, line 6).

**Formal statement.** For every modulus $N\ge1$, every Dirichlet character $\chi$ modulo $N$, and every $s$ with $\operatorname{Re}s>\tfrac12$, we have $L(s,\chi)\neq0$, except possibly when $\chi$ is the trivial character and $s=1$, where nothing is stated. [L]

**Every symbol defined.**
- A Dirichlet character modulo $N$ is a multiplicative function on $(\mathbb Z/N\mathbb Z)$ with complex values that vanishes off the units; `χ = 1` is the trivial (principal) character. [L]
- $L(s,\chi)$ is Mathlib's `DirichletCharacter.LFunction`, the analytic continuation of $\sum_{n\ge1}\chi(n)n^{-s}$. [L]
- `[NeZero N]` means $N\neq0$. [L]

**Plain-language statement.** No Dirichlet L-function has a zero to the right of the critical line. The statement makes no claim at $s=1$ for the trivial character, where that L-function has a pole. [I]

**What it does not say.**
- Nothing about $\operatorname{Re}s\le\tfrac12$. For primitive characters the functional equation carries non-vanishing into $0<\operatorname{Re}s<\tfrac12$; further left lie the trivial zeros. That step is not part of this statement. [I]
- It covers imprimitive characters too: the definition quantifies over every character. [L]

---

## 4. `LFunction_eq_zero_re`

**Lean statement:** `theorem LFunction_eq_zero_re : DirichletLZerosOnLine`, with
`def DirichletLZerosOnLine : Prop := ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N) (s : ℂ), 0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2` (`src/Statements.lean`, line 10).

**Formal statement.** For every $N\ge1$, every Dirichlet character $\chi$ modulo $N$ and every $s$ with $0<\operatorname{Re}s<1$: if $L(s,\chi)=0$ then $\operatorname{Re}s=\tfrac12$. [L]

**Every symbol defined.** As in card 3. [L]

**Plain-language statement.** Inside the critical strip, every zero of every Dirichlet L-function lies on the critical line. [I]

**What it does not say.** Nothing about zeros with $\operatorname{Re}s\le0$: the hypothesis $0<\operatorname{Re}s$ excludes them. [L] Imprimitive characters have extra zeros on the line $\operatorname{Re}s=0$, coming from the Euler factors removed from their primitive counterparts, so the restriction to the strip is needed. [I]

---

## 5. `LFunction_eq_zero_re_of_isPrimitive`

**Lean statement:** `theorem LFunction_eq_zero_re_of_isPrimitive : PrimitiveDirichletLZerosOnLine`, with
`def PrimitiveDirichletLZerosOnLine : Prop := ∀ (N : ℕ) [NeZero N] (χ : DirichletCharacter ℂ N), χ.IsPrimitive → ∀ s : ℂ, 0 < s.re → s.re < 1 → DirichletCharacter.LFunction χ s = 0 → s.re = 1 / 2` (`src/Statements.lean`, line 14).

**Formal statement.** Card 4 restricted to primitive characters. [L]

**Every symbol defined.** A character is primitive when it is not induced from a character of smaller modulus (its conductor equals $N$). [L]

**Plain-language statement.** The same as card 4 for primitive characters, the case most often stated in textbooks. [I]

**What it does not say.** It is a special case of card 4. It is stated separately so that a reader who knows the textbook form can match it directly. [I]
