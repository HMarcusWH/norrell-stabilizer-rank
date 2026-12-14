# An explicit product stabilizer-rank family for the qutrit Norrell state giving γ_N < 0.401549 (Lean 4)

- **Author:** Chris Hunt (independent researcher; drafted and verified with AI assistance — see Section 5 of the PDF)
- **Date:** 2026-12-08
- **Status:** Preprint, not peer reviewed
- **DOI:** `doi:10.5281/zenodo.24994447` (https://doi.org/10.5281/zenodo.24994447)
- **License:** CC-BY-4.0 (PDF, prose, figures) / MIT (Lean 4 and Python code, witness JSON)

## Summary

This reproducibility archive accompanies `norrell-product-stabilizer-rank-2026.pdf`, proving for the qutrit Norrell state `|N⟩ = (|0⟩ + |1⟩ − 2|2⟩) / √6`:

- Parametric pure-product stabilizer-rank upper bound for all `t, s ≥ 0` (`m = 3t + s`):
  `χ(|N⟩^{⊗m}) ≤ χ_prod(|N⟩^{⊗m}) ≤ R(t, s) = 3^{t+1} + ∑_{j=0}^t ∑_{l=0}^s 1[(t-j)+(s-l) ≥ 3] C(t, j) C(s, l) 3^j`.
- Pure-triple closed form for all `t ≥ 3`:
  `2 · R(t, 0) = 2 · 4^t − (t + 9)(t − 4) · 3^{t−2}`.
- Small instances match Labib & Russo (`arXiv:2605.28586v1`: `m = 1, 2, 3`), Unitary Foundation `stabrank` PR #171 / PR #194 (`m = 5`, rank `10`, `γ_N ≤ 0.41918065`), and Pullagurla (`doi:10.5281/zenodo.24829791`, 2026-12-04: `m = 8`, rank `36`, `γ_N ≤ 0.40773244`; `m = 10`, rank `92`). Note `m = 4`, rank `7` is **not** from `R(t, s)` (`R(0, 4) = 8`); it belongs to Labib & Russo / Pullagurla.
- Larger instances strictly beat Pullagurla starting at `m = 13` (rank `323`, `γ_N ≤ 0.40454198`) and reach the unique family minimum at `(t, s) = (7, 0)`: `m = 21`, rank `10,552`.
- All-`m` bound (for every `m ∈ ℕ`, not just multiples of 21):
  `χ(|N⟩^{⊗m}) ≤ χ_prod(|N⟩^{⊗m}) ≤ 10552^{⌊m/21⌋} · 2^{20}`, giving:
  - `γ_N ≤ γ_N^prod ≤ log₃(10552) / 21 ≈ 0.40154860 < 0.401549`
  - Per-copy base `10552^{1/21} ≈ 1.55448799 < 1.554488`
  - Base-2 exponent `log₂(10552) / 21 ≈ 0.63643947 < 0.636440`

## Archive contents

```text
README.md                                 This file
SHA256SUMS.txt                            SHA-256 digests of all archived files
norrell-product-stabilizer-rank-2026.pdf  4-page preprint note
norrell_product_family.tex                Matching LaTeX source
build_pdf.py                              Reproducible ReportLab + Matplotlib PDF builder
gamma_progression.png                     Figure 1 (360 DPI)
lean/
  NorrellProductFamily.lean               Complete Lean 4 proof (1,489 lines, 0 sorry, 0 native_decide)
  lean-toolchain                          Pinned Lean version: leanprover/lean4:v4.29.1
  upstream_commit.txt                     Pinned unitaryfoundation/stabrank commit (f8b92ba...)
verify/
  verify_norrell_product_family.py        Standalone zero-float Z[ω] Python verifier (stdlib only)
witnesses/
  N-m8-upper-36.json                      Draft stabrank submission (36-term exact witness + Lean link)
  N-m10-upper-92.json                     Draft stabrank submission (Lean link)
receipts/
  lean_verification_receipt.txt           Verbatim lake build + 46-declaration #print axioms log
  python_verifier_receipt.txt             Verbatim output of verify_norrell_product_family.py
  stabrank_validation_receipt.txt         Verbatim output of validate_bounds.py & stabrank_verify.py
```

## Quick reproduction

### 1. Check archive integrity
```bash
shasum -a 256 -c SHA256SUMS.txt
```

### 2. Run the standalone zero-float `ℤ[ω]` Python verifier (Python 3.9+, no packages needed, ~2 s)
```bash
python3 verify/verify_norrell_product_family.py
```
If you also have `unitaryfoundation/stabrank` checked out locally, pass `--stabrank-m5` to re-check that all 10 terms of `bounds/N-m5-upper-10.json` are already pure single-qutrit product stabilizer states:
```bash
python3 verify/verify_norrell_product_family.py --stabrank-m5 path/to/stabrank/bounds/N-m5-upper-10.json
```

### 3. Re-check the Lean 4 proof from scratch (requires `elan` / Lean 4)
```bash
git clone https://github.com/unitaryfoundation/stabrank.git
cd stabrank
git checkout f8b92ba73075de7b5b7e0ef1a1719ea0efb205a7
cp ../lean/NorrellProductFamily.lean lean_proofs/LeanProofs/NorrellProductFamily.lean
cd lean_proofs
lake exe cache get
lake build LeanProofs.NorrellProductFamily
```
Then confirm standard axioms only (`[propext, Classical.choice, Quot.sound]`):
```bash
lake env lean --stdin <<'EOF'
import LeanProofs.NorrellProductFamily
#print axioms StabRank.norrell_prodStabRank_le
#print axioms StabRank.norrell_m21_stabRank_le_10552
#print axioms StabRank.norrell_stabRankP_le_all
#print axioms StabRank.gammaNorrell_lt
#print axioms StabRank.gammaNorrellProd_lt
EOF
```

### 4. Validate the draft `stabrank` witness JSONs (optional, requires `jsonschema` & `sympy`)
```bash
python3 stabrank/verify_challenge/validate_bounds.py witnesses/N-m8-upper-36.json witnesses/N-m10-upper-92.json
python3 stabrank/verify_challenge/stabrank_verify.py witnesses/N-m8-upper-36.json witnesses/N-m10-upper-92.json
```

### 5. Rebuild the 4-page PDF note (optional, requires `reportlab`, `matplotlib`, `mpmath`)
```bash
python3 build_pdf.py
```
(Note: `norrell_product_family.tex` can also be compiled with a standard LaTeX toolchain such as `pdflatex`.)
