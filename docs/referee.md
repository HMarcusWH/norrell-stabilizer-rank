# Track D · Independent refereeing

A participant receives `challenge.json`, an object mapping opaque IDs to
[explicit witnesses](witness.md). Return a JSON object with exactly those IDs
and one verdict per ID. Use `ACCEPT` for a valid identity with distinct nonzero
terms, `REJECT` for a demonstrated defect and `UNRESOLVED` for a timeout or
uncertain result. Record the reason for each rejection separately. A verified
term count is an upper bound.

## Organizing a run

Use an unshared working directory outside the checkout. The following example
uses a POSIX shell and a new random seed for each challenge. Run from the
repository root.

```bash
private=$(mktemp -d)
python -c 'import secrets,sys; sys.stdout.buffer.write(secrets.token_bytes(32))' > "$private/seed"
python -m benchmark.referee generate --seed-file "$private/seed" --out "$private/run"
```

Record the challenge SHA-256, seed-keyed HMAC commitment and benchmark commit before releasing
**only** `challenge.json`. Keep `key.json` and the seed private until verdicts
are fixed. A plain digest of the short key would allow guessing its contents. The output directory must be new. For an independent implementation
comparison, disclose use of the public checker or other shared code. A second
party can replay generation with the same seed after disclosure.

```bash
python -m benchmark.referee score "$private/run/key.json" verdicts.json
```

Report true accepts, true rejects, false accepts, false rejects and unresolved
cases separately. In particular a reviewer who abstains on every case has
zero correct calls. Missing, repeated or extra IDs invalidate a submission.

## Controls

Each of the archived seven-copy and twelve-copy constructions (26 and 230
terms) supplies four valid and four defective variants. All variants permute
sites and terms and apply site-specific shifts that fix A and send B to
ωᵏB. This maps Pⱼ to Pⱼ₊ₖ and moves the phase on B into the term coefficient.
Defects flip a coefficient sign, multiply one coefficient by ω, remove a term
with the count adjusted, or duplicate a word. The generator checks every
label against exact reconstruction before writing output. A resource limit
aborts generation.

The families and transformations are public. This measures sensitivity to
these particular errors. It cannot establish general referee reliability
or the novelty of a construction.
