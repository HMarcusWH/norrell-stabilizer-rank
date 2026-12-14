# Norrell family: exact audit and Encabulator recurrence certificates

## Results and scope

This audit independently establishes two useful facts about the paper's stated construction family:

1. Its correction coefficient is nonzero at every degree at least three, not only through the finite range checked by the supplied verifier.
2. Its per-copy term count has a unique global minimum at `(t,s)=(7,0)`, with 10,552 terms on 21 copies. A complete proof needs only 44 finite cases and an explicit monotonicity argument.

The audit also ran the actual Encabulator theorem library on three independently derived linear models. It inferred each minimal recurrence, verified it against the model, rejected a deliberately corrupted law, and generated Lean source through the repository's existing emitter. Lean 4.35.0 accepted all three generated recurrence theorems and a separate coefficient-nonvanishing lemma.

The minimum here is **within the original `(t,s)` family**. It is not a lower bound on product stabilizer rank, does not exclude other constructions, and does not establish that the 10,552-term decomposition is shortest. The new Lean files certify recurrences of the supplied integer state models. They do not rebuild or replace the paper's complete stabilizer-rank formalization.

## What actually ran

The unmodified Encabulator checkout was commit `f8169b150b069919f16097961994059162c61d1e`. The following source files were used directly:

| Source | SHA-256 | Role |
|---|---|---|
| `companions/theorems/src/lib.rs` | `7727f4f961763ddcaa496b85d3836d669220ec1ba6909a65a1112bf8e0959649` | Native recurrence discovery, all-time model verification, and minimality verification |
| `research/theorems/formalize.py` | `a646e3864a338151d98add03ecde777f84bb359a41cd97dcd27940c36209a803` | Programmatic Lean theorem emission |

`recurrence_runner.rs` calls `conjecture(samples, 8)`, then `verify(A,c,x,taps)` and `verify_minimal(A,c,x,taps)`. Discovery uses 32 exact samples per model. The subsequent verifier uses the matrix and initial state, not the sample prefix. Its Cayley–Hamilton argument extends the finite model check to all nonnegative times. Minimality is supported by a nonsingular leading Hankel block; an independent SymPy calculation found determinant exactly one for every model below.

Taps are listed in increasing shift order: `[a0,...,ar]` means `sum_j aj y(n+j)=0`.

| Model | Inferred taps | Order | Native verification | Minimality | Corrupted law rejected | Leading Hankel determinant |
|---|---|---:|---|---|---|---:|
| Inclusion–exclusion coefficient, starting at zero | `[0,3,6,4,1]` | 4 | true | true | true | 1 |
| Same coefficient, starting at one | `[3,6,4,1]` | 3 | true | true | true | 1 |
| Pure-triple term count | `[108,-135,63,-13,1]` | 4 | true | true | true | 1 |

Compilation used Rust `1.94.0 (4a4ef493e 2026-03-02)` and Lean `4.35.0`, commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`. The generated file imports only `Init`. Compilation exited with code zero. Its complete axiom report was:

```text
'orbit_inclusion_exclusion' depends on axioms: [propext, Quot.sound]
'orbit_inclusion_exclusion_shifted' depends on axioms: [propext, Quot.sound]
'orbit_pure_triple_count' depends on axioms: [propext, Quot.sound]
'correction_nonzero_from_recurrence' depends on axioms: [propext, Quot.sound]
```

The first three theorems were emitted by Encabulator's existing `formalize.theorem` function. The fourth was written for this audit. No `sorryAx` or `Lean.ofReduceBool` appears in these axiom reports. Minimality was checked by the native Rust routine and independently corroborated by the integer determinants; it was not emitted as a separate Lean minimality theorem.

## Correction coefficients: model, recurrence, and nonvanishing

Write the inclusion–exclusion correction coefficient as

\[
c_n=-\sum_{\substack{3\le k\le n\\3\mid k}}\binom nk(-1)^{n-k}.
\]

Its first eleven values are

\[
0,0,0,-1,4,-10,19,-28,28,-1,-80.
\]

### A state model derived from the binomial sum

Define the three residue sums

\[
d_r(n)=\sum_{\substack{0\le k\le n\\k\equiv r\pmod3}}
\binom nk(-1)^{n-k},\qquad r=0,1,2.
\]

Pascal's identity gives `d_r(n+1)=d_{r-1}(n)-d_r(n)`, with subscripts taken modulo three. Thus, with

\[
P=\begin{pmatrix}0&0&1\\1&0&0\\0&1&0\end{pmatrix},
\qquad T=P-I,
\]

we have `d(n+1)=T d(n)` and `d(0)=(1,0,0)`. Set `a_n=(-1)^n`. Removing the `k=0` term from the residue sum gives `c_n=a_n-d_0(n)`.

The exact model supplied to Encabulator was therefore

\[
A=\begin{pmatrix}
-1&0&0&0\\
0&-1&0&1\\
0&1&-1&0\\
0&0&1&-1
\end{pmatrix},
\qquad x_0=\begin{pmatrix}1\\1\\0\\0\end{pmatrix},
\qquad h=\begin{pmatrix}1&-1&0&0\end{pmatrix}.
\]

The state has coordinates `(a,d0,d1,d2)` and output `h x_n=c_n`. This model comes from the binomial definition rather than being fitted to the observed sequence. The script additionally checked all 32 discovery samples against direct iteration of this model.

The discovered recurrence is

\[
c_{n+4}+4c_{n+3}+6c_{n+2}+3c_{n+1}=0,
\qquad n\ge0,
\]

with characteristic polynomial

\[
X(X+1)(X^2+3X+3).
\]

There is a zero eigenvalue because the three residue sums add to `(1-1)^n`, which is one at zero and zero thereafter. Starting at `n=1` removes this transient coordinate. For the shifted sequence `y_n=c_{n+1}`, the model is

\[
A'=\begin{pmatrix}-1&0&0\\0&-2&-1\\0&1&-1\end{pmatrix},
\qquad x'_0=\begin{pmatrix}-1\\-1\\1\end{pmatrix},
\qquad h'=\begin{pmatrix}1&-1&0\end{pmatrix}.
\]

Its coordinates are `(a,d0,d1)` at the original time `n+1`, using `d2=-d0-d1`. Encabulator finds the minimal cubic law

\[
y_{n+3}+4y_{n+2}+6y_{n+1}+3y_n=0.
\]

### A global obstruction to cancellation

Since `P^3=I`, direct expansion gives

\[
T^3=(P-I)^3=3(P-P^2).
\]

Every entry of `T^3` is divisible by three. Consequently all three `d_r(n)` are divisible by three for every `n>=3`, and

\[
\boxed{c_n\equiv(-1)^n\pmod3\quad(n\ge3).}
\]

In particular, no correction coefficient with index at least three can vanish. This replaces any need to search higher degrees for a zero coefficient in this family.

The same conclusion follows from the recurrence: modulo three it becomes `c_{n+4}=-c_{n+3}`, starting from `c_3=-1`. The separate Lean lemma proves nonvanishing for any integer sequence satisfying that recurrence and initial value. The combinatorial-to-matrix derivation above remains a mathematical argument; it has not been formalized in the new Lean file. The script also checked the residue identity directly for 1,000 terms, which is corroboration of the proof rather than its justification.

## Closed form for the original two-parameter count

The original family has `t` triple blocks and `s` single blocks, hence `m=3t+s` copies, and term count

\[
R(t,s)=3^{t+1}+
\sum_{\substack{0\le j\le t,\ 0\le\ell\le s\\(t-j)+(s-\ell)\ge3}}
\binom tj\binom s\ell3^j.
\]

The unrestricted sum is `4^t 2^s`. The excluded contributions with zero, one, or two omissions are

\[
3^t\left(1+\frac t3+s+
\frac{t(t-1)}{18}+\frac{ts}{3}+\frac{s(s-1)}2\right).
\]

Subtracting those contributions and adding `3^{t+1}` yields the exact identity

\[
\boxed{
18R(t,s)=18\,4^t2^s-
3^t\big[(t+3s)^2+5t+9s-36\big].
}
\]

The derivation applies to every pair of nonnegative integers. The script additionally checked the identity on the complete `0<=t,s<40` grid against the original binomial sum.

For `s=0`, this specializes to

\[
R(t,0)=4^t-\frac{3^t}{18}(t^2+5t-36).
\]

### An independent counting model for the pure-triple sequence

Use the state consisting of `4^n` and the coefficients of `z^0,z^1,z^2` in `(3+z)^n`. It starts at `(1,1,0,0)` and has transition

\[
A_R=\begin{pmatrix}
4&0&0&0\\
0&3&0&0\\
0&1&3&0\\
0&0&1&3
\end{pmatrix},
\qquad x_{R,0}=\begin{pmatrix}1\\1\\0\\0\end{pmatrix},
\qquad h_R=\begin{pmatrix}1&2&-1&-1\end{pmatrix}.
\]

The output counts the unrestricted terms, adds the triple-average contribution, and subtracts the zero-, one-, and two-omission terms. Thus it is exactly `R(n,0)`. The coordinates defined as polynomial coefficients also make sense at `n=0,1` without negative-power conventions.

Encabulator discovers and verifies

\[
R_{n+4}-13R_{n+3}+63R_{n+2}-135R_{n+1}+108R_n=0,
\]

whose characteristic polynomial is `(X-4)(X-3)^3`.

## Complete proof of the global family optimum

Let

\[
\beta=10552^{1/21},\qquad
B=\frac{194311}{125000}=1.554488.
\]

For context, `beta` is approximately `1.5544879884654011980`, and the corresponding base-three exponent is approximately `0.40154859734687670288`. These decimals are descriptive only. Every comparison used below is an exact rational or integer comparison.

### The finite part: 44 pairs

Put `n=t+s`. There are exactly 44 pairs with `1<=n<=8`. For each such pair, the script computes the original binomial count and checks

\[
R(t,s)^{21}\ge10552^{3t+s}.
\]

Equality occurs only at `(t,s)=(7,0)`; all other 43 comparisons are strict. These comparisons avoid logarithms and floating-point exponents entirely. The full certificate stores each pair, its copy count, its term count, and the exact nonnegative difference `R(t,s)^21-10552^(3t+s)`.

The counts below are in order `s=0,1,...,n`, with `t=n-s` and `m=3n-2s`:

| `n=t+s` | `R(n-s,s)` for increasing `s` |
|---:|---|
| 1 | 9, 3 |
| 2 | 27, 9, 3 |
| 3 | 82, 28, 10, 4 |
| 4 | 256, 92, 36, 16, 8 |
| 5 | 835, 323, 139, 67, 35, 19 |
| 6 | 2881, 1211, 565, 287, 153, 83, 45 |
| 7 | 10552, 4790, 2368, 1238, 664, 358, 192, 102 |
| 8 | 40750, 19646, 10066, 5330, 2854, 1526, 810, 426, 222 |

### The infinite part: every `n>=9`

The exact constant checks are

\[
10552<B^{21},\qquad B^3<4,\qquad B^2>2,
\qquad R(8,0)=40750>B^{24}.
\]

Define

\[
D(n,s)=n^2+5n-36+4s(n+s+1),
\]

\[
E(n,s)=\frac1{18}\left(\frac34\right)^n
\left(\frac23\right)^sD(n,s),
\qquad a=\frac4{B^3},\quad b=\frac2B.
\]

The closed form above gives

\[
\frac{R(n-s,s)}{B^{3n-2s}}
=a^n\left(\frac ba\right)^s[1-E(n,s)].
\]

Here `a>1` and `b/a=B^2/2>1`.

First, for `n>=9`, the error term `E(n,s)` decreases as `s` increases. Indeed,

\[
D(n,s+1)-D(n,s)=4(n+2s+2),
\]

so `E(n,s+1)<=E(n,s)` is equivalent to

\[
D(n,s)-8(n+2s+2)\ge0.
\]

Set `n=9+k`. The left-hand side is exactly

\[
k^2+15k+2+4ks+4s^2+24s,
\]

which is positive for all `k,s>=0`. Therefore `E(n,s)<=E(n,0)`.

Second, the pure-triple error `E(n,0)` decreases for every `n>=8`. Its consecutive comparison is equivalent to

\[
4(n^2+5n-36)-3((n+1)^2+5(n+1)-36)\ge0.
\]

The left-hand side is `n^2-n-54`. Substituting `n=8+k` gives `k^2+15k+2>0`. The initial value is

\[
E(8,0)=\frac{68\cdot3^8}{18\cdot4^8}<1.
\]

It follows that all `1-E(n,0)` for `n>=8` are positive and increase with `n`. Since `a>1`, the expression

\[
\frac{R(n,0)}{B^{3n}}=a^n[1-E(n,0)]
\]

strictly increases for `n>=8`. Its value at eight already exceeds one. Combining both monotonicities, for every `n>=9` and `0<=s<=n` we obtain

\[
\frac{R(n-s,s)}{B^{3n-2s}}
\ge \frac{R(n,0)}{B^{3n}}>1.
\]

Thus `R(t,s)>B^{3t+s}>beta^{3t+s}` throughout the infinite tail. Together with the 44 finite comparisons, this proves the claimed unique global minimum for the original family.

Both shifted polynomial expansions were independently checked symbolically with SymPy. All four inequalities defining the rational comparison constant and the initial error bound were checked using exact rational arithmetic. The infinite coverage follows from the displayed proof; it is not inferred from a finite grid.

## Reading the paper's all-copy bound

The supplied Lean source explicitly handles every copy count. Its theorem `norrell_prodStabRank_le_all` uses `m=21*(m/21)+m%21`, the 21-copy construction, and a two-term decomposition per leftover copy. Its intermediate bound is

\[
\chi_{\rm prod}(N^{\otimes m})
\le10552^{\lfloor m/21\rfloor}2^{m\bmod21}
\le10552^{\lfloor m/21\rfloor}2^{20}.
\]

The source then transfers this to ordinary stabilizer rank and proves the corresponding limsup bound. This is a genuine all-`m` argument in the submitted source, rather than a limit established only along multiples of 21. Inspection found no missing remainder case in that argument.

The original Lean 4.29.1 project and its dependencies were not rebuilt in this audit. The successful new Lean 4.35.0 run concerns only the recurrence file described above. The original paper's global optimization proposition is separate from the main rank/exponent theorem; the complete family-optimum proof here supplies its own infinite-tail coverage without relying on an informal assertion that boundary checks propagate.

## Reproduction and files

From an environment with Python, SymPy, Rust, Lean, and the given Encabulator checkout, run:

```sh
python run_audit.py --repo /path/to/encabulator --rustc /path/to/rustc --lean /path/to/lean
```

The flags are optional when the compilers are on `PATH`. `ENCABULATOR_ROOT`, `RUSTC`, and `LEAN` provide environment overrides. In the portable package the default source location is `vendor/encabulator` under the package root. The script validates the two pinned source hashes and does not require Git metadata in the packaged source directory.

`run_audit.py` compiles the original Rust theorem library into a local temporary artifact, compiles the small runner, executes all three models, imports the original Python emitter, emits the Lean file, compiles it, and performs the exact count and tail-certificate checks. It does not modify the Encabulator repository.

Relevant artifacts:

- `run_audit.py`: reproducible orchestration and exact checks.
- `recurrence_runner.rs`: calls the actual native Encabulator APIs.
- `coefficient_nonzero_tail.lean.txt`: separately written modular nonvanishing lemma appended after the emitted proofs.
- `evidence/models_and_results.json`: all three matrices, output rows, initial states, samples, inferred laws, Hankel determinants, and native decisions.
- `evidence/NorrellRecurrences.lean`: three emitted recurrence proofs and one additional modular lemma.
- `evidence/lean.log`: complete compiler output and axiom reports.
- `evidence/finite_optimality_certificate.json`: all 44 finite cases with exact integer differences.
- `evidence/audit_manifest.json`: source hashes, tool versions, symbolic tail differences, and coefficient divisibility certificate.

The matrix models were derived in this audit from the paper's binomial and counting definitions. They were not part of the Encabulator repository, and they were not learned by reading the paper automatically. Encabulator's implemented contribution was recurrence discovery, exact model checking, minimality checking, and deterministic Lean generation once these structured models were supplied.

A separate finite Lean certificate was subsequently produced for the newly discovered 26-term, seven-copy witness. Its scope and reproduction instructions are documented in `m7_certificate.md`; this uses a task-specific emitter rather than Encabulator's existing recurrence emitter.
