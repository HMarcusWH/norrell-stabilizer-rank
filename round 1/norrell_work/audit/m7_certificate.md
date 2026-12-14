# Kernel-checked seven-copy amplitude certificate

Lean 4.35.0 accepted an exact identity for every one of the `3^7=2187` qutrit amplitudes of the new 26-term witness. The theorem is:

```lean
theorem all_qutrit_amplitudes (x : Fin 2187) :
    evalAt x = (27 * norrellAt x, 0)
```

The local atoms are explicitly represented as vectors over the Eisenstein integers:

| Atom ID | Atom | Coordinates 0 and 1 | Coordinate 2 |
|---:|---|---|---|
| 0 | `P0` | `0` | `-3` |
| 1 | `P1` | `1-omega` | `-2-omega` |
| 2 | `P2` | `2+omega` | `-1+omega` |
| 3 | `B` | `-1` | `-1` |

Here `A=(1,1,-2)`, `B=(-1,-1,-1)`, and `Pk=A+omega^k B`. The arithmetic uses exact integer pairs `(a,b)` for `a+b*omega`, with

\[
(a,b)(c,d)=(ac-bd,\ ad+bc-bd).
\]

This implements `omega^2+omega+1=0`. The 26 coefficient pairs and seven-atom words are embedded literally from the finalized witness JSON. A pair `(a,b)` in that file represents coefficient `(a+b*omega)/27`. Therefore the generated theorem multiplies the target by 27.

## Why 128 kernel checks cover 2187 amplitudes

Every listed atom has equal amplitudes at coordinates zero and one. The target `A` has the same equality. Consequently a seven-qutrit amplitude depends only on the seven Booleans recording which coordinates equal two. There are exactly `2^7=128` possible Boolean patterns.

The generated theorem `every_binary_pattern` takes seven arbitrary Booleans, splits on all their cases, and closes each exact integer identity using Lean's kernel-checked `decide` tactic. The theorem `all_qutrit_amplitudes` instantiates these seven Booleans with the base-three digits of an arbitrary `x : Fin 2187`. This establishes the identity for every qutrit basis index, rather than sampling 128 of the 2187 indices. The first tensor factor is the most significant base-three digit.

Additional generated theorems check the explicit atom tables, the term count of 26, and the validity of all atom IDs and word lengths. They also check that every coefficient pair is nonzero.

The complete compiler axiom report is:

```text
'NorrellSeven.explicit_atoms' does not depend on any axioms
'NorrellSeven.term_count' does not depend on any axioms
'NorrellSeven.valid_terms' does not depend on any axioms
'NorrellSeven.every_binary_pattern' depends on axioms: [propext]
'NorrellSeven.all_qutrit_amplitudes' depends on axioms: [propext]
```

The run exited successfully. It uses no `sorry`, `sorryAx`, `native_decide`, or `Lean.ofReduceBool`.

## Scope

This is a finite tensor-amplitude identity in explicit Eisenstein arithmetic. Under the usual embedding of `omega` as a primitive complex cube root of unity, it gives an exact complex-vector identity. The paper establishes that the local atoms `P0,P1,P2,B` are stabilizer vectors; that separate fact gives the mathematical interpretation as a 26-product-stabilizer construction.

The new Lean file itself does **not** import the paper's `IsStab`, product-stabilizer predicates, span/rank definitions, or tensor-product infrastructure. It therefore is not a new fully formalized theorem that product stabilizer rank is at most 26. It certifies the principal finite arithmetic witness needed for such a theorem. The Lean source also does not claim optimality of 26.

The code generator is `emit_m7_certificate.py`, written as a task-specific adapter for this witness. It is separate from the existing Encabulator recurrence emitter used elsewhere in this audit.

## Provenance and reproduction

The finalized source witness is `../phase_search/N-m7-mixed-upper-26.json`, SHA-256:

```text
f2c42f9bfa77a13025e847a6d7122543026863b194079ce9ffaf807dde2c51d5
```

The emitted `evidence/NorrellSevenAmplitude.lean` has SHA-256:

```text
d45f5248edd001b631a09c74ace19ccf384e60218572c830dec5deecb4d9290d
```

Compiler: Lean `4.35.0`, commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`.

To regenerate and compile from this directory:

```sh
python emit_m7_certificate.py --lean /path/to/lean
```

The witness path defaults to the packaged file above; `--witness` overrides it. The compiler defaults to `LEAN` from the environment, then `lean` on `PATH`. The emitter rejects a witness with a different hash, checks the data shape, generates the Lean file, runs Lean, and saves `evidence/m7_lean.log` and `evidence/m7_lean_receipt.json`.
