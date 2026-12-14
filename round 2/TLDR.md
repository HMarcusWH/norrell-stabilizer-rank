# TL;DR — RACR × Riemann Encabulator, round two

We ran the Norrell-state campaign again using the RACR framework and the actual Encabulator's exact-algebra machinery.

**The mathematics improved.** A reusable local identity produced five better full decompositions: 11 copies in 138 terms, 12 in 230, 13 in 322, 16 in 1,198, and 19 in 4,684. The exported witnesses passed independent exact checks. The key rewrite and new primitive amplitude identities also passed Lean.

**The discoveries were reusable.** New witnesses became new primitives, which improved further constructions. The final catalogue improves 59 of our previous bounds through 100 copies and 659 through 1,000. Those are derived finite bounds, not hundreds of independent discoveries. Removal tests confirm that three of the new primitive sizes contribute to later improvements.

**The asymptotic exponent did not improve:** it remains log₃(10,552)/21 ≈ 0.4015485973. The 57.1 million phase-search parameter evaluations found no stronger generic bound in their declared domains.

**RACR did not demonstrate a consistent speedup over the strong baseline.** On 180 held-out exact-algebra systems, six policies across three permutations all certified the same answers. Median CPU was 0.282 seconds for RACR and 0.262 seconds for fixed modular screening plus exact fallback. RACR was slightly faster in two permutations and slower in the third; calibration added 0.582 seconds. Every one of the 3,240 emitted evaluation certificates was independently replayed.

The Encabulator operations are mathematical programs with no LLM call inside them. AI assistance designed the campaign and adapters; exact code generated coefficients and Lean text, and independent arithmetic plus Lean checked the results.

The package contains the paper, previous campaign, new code, witnesses, compact constructions, Lean files, frozen benchmark, raw results, unsuccessful searches, and replay instructions. The formal scope is arithmetic/amplitude and projection identities; upstream stabilizer-rank library integration remains outstanding.
