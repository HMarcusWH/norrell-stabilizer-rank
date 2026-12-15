# Exact product witnesses

Run the checker from the repository root with Python's standard library.

```bash
python -m benchmark.witness "round 1/norrell_work/phase_search/N-m7-mixed-upper-26.json"
python -m benchmark.witness "round 2/block_search/N-m12-fiber-upper-230.json"
```

These files give upper bounds of 26 and 230 terms. The checker reads the literal terms, imports no campaign solvers and writes no receipts. It checks an identity over the entire tensor. It cannot certify optimality, novelty or the producer's running time.

## File format

The smallest example uses the identity $A=P_0-B$.

```json
{
  "schema": "norrell-product-witness/v1",
  "copies": 1,
  "rank_bound": 2,
  "denominator": 1,
  "atom_order": ["P0","P1","P2","B"],
  "terms": [
    [[1,0],[0]],
    [[-1,0],[3]]
  ]
}
```

Use these six keys in new files. Encode UTF-8 JSON with unique keys. All numbers are integers. Each term `[[a,b],word]` contributes a product with coefficient $(a+b\omega)/d$, with $d$ the common positive denominator and $\omega^2+\omega+1=0$. Each word contains exactly `copies` zero-based indices into the specified atom order. Coefficients must be nonzero. Merge identical words and drop exact zeros before reporting the remaining count as `rank_bound`.

The target is $A^{\otimes m}$, where $m$ is the positive copy count, $A=(1,1,-2)$, $B=(-1,-1,-1)$ and $P_k=A+\omega^kB$. All vectors here are unnormalized. Absorb changes of scalar into your coefficients.

| Schema | Required atom order | Coverage |
|---|---|---|
| `norrell-product-witness/v1` | `["P0","P1","P2","B"]` | Both campaigns' explicit mixed and fiber constructions |
| `norrell-product-witness/v2` | `["P0","P1","P2","B","E0","E1","C10","C11","C12","C20","C21","C22"]` | All 12 single-qutrit stabilizer rays |

For v2, $E_0=(1,0,0)$, $E_1=(0,1,0)$ and $C_{uv}=(1,\omega^u,\omega^v)$. The three computational rays are represented by $E_0,E_1,P_0$. The nine full-support rays are quadratic phases on the three coordinates. Their exponents at sites 1 and 2 can be chosen independently since the map from the linear and quadratic coefficients to these two values is invertible modulo three. The $u=0$ rays already appear as $B,P_1,P_2$ up to scalar. Consequently distinct product words correspond to distinct product rays.

## Verification and limits

The checker changes one tensor factor at a time into the independent basis $A,B$ for v1 or $A,B,E_0$ for v2. After each step it adds coefficients of matching words and removes zeros. In v2 it clears a factor of three at every site using

$$
3(1,x,y)=(x-y)A+(-2x-y)B+(3-3x)E_0.
$$

The sole surviving word must be all $A$ with coefficient $d$ for v1 or $3^m d$ for v2. Each check uses integer pairs throughout. Historical construction notes such as block sizes are advisory. The checker derives the identity from the terms themselves.

The CLI prints `copies` and `rank_bound` as JSON on success. Exit code 2 reports invalid inputs, failed identities or file errors. Exit code 3 means the reference budget was exceeded and the result is inconclusive. The file limit is 8 MiB. The checker accepts up to 64 copies, 100,000 input terms and 256 bits per coefficient component or denominator. An intermediate expansion is capped at 250,000 distinct words before zero removal. Site order affects intermediate size, which can grow exponentially. For larger constructions or compact certificates, supply a separate exact audit and document its scope.
