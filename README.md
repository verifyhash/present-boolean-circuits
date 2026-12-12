# PRESENT Boolean Circuits: PRESENT-80 (9,426 Gates, 2,108 ANDs, GD=126), PRESENT-128 (9,860 Gates, 2,232 ANDs) & 4-Bit S-Box / InvS-Box

Eighteen verified straight-line Boolean circuits strictly over the 2-input gate basis `{AND, XOR, XNOR}` (**zero `NOT` gates, zero `OR`/`NOR`/`NAND` gates, zero constant-`1` wire, zero dead gates**) implementing the ISO/IEC 29192-2 **PRESENT** lightweight block cipher family (Bogdanov et al., CHES 2007):

- **PRESENT-80 Encryption (`144 -> 64`, 31 rounds):** 64-bit plaintext + 80-bit master key -> 64-bit ciphertext — from **`9,426` gates (`2,108` ANDs, `GD = 188`, `AD = 62`)** through low-depth minimum-AND **`9,924` gates (`2,108` ANDs, `GD = 157`, `AD = 62`)** down to **`GD = 126` (`11,414` gates, `3,102` ANDs, `AD = 62`)**.
- **PRESENT-80 Decryption (`144 -> 64`, 31 rounds):** 64-bit ciphertext + 80-bit master key -> 64-bit plaintext — from symmetric **`9,426` gates (`2,108` ANDs, `GD = 200`, `AD = 66`)** through **`9,922` gates (`2,108` ANDs, `GD = 169`)** down to **`GD = 133` (`12,101` gates, `3,183` ANDs, `AD = 66`)**.
- **PRESENT-128 Encryption (`192 -> 64`, 31 rounds):** 64-bit plaintext + 128-bit master key -> 64-bit ciphertext — from **`9,860` gates (`2,232` ANDs, `GD = 188`, `AD = 62`)** through **`10,360` gates (`2,232` ANDs, `GD = 157`)** down to **`GD = 126` (`11,865` gates, `3,234` ANDs, `AD = 62`)**.
- **PRESENT-128 Decryption (`192 -> 64`, 31 rounds):** 64-bit ciphertext + 128-bit master key -> 64-bit plaintext — from symmetric **`9,860` gates (`2,232` ANDs, `GD = 213`, `AD = 69`)** through **`10,356` gates (`2,232` ANDs, `GD = 182`)** down to **`GD = 141` (`12,534` gates, `3,312` ANDs, `AD = 70`)**.
- **Standalone 4-Bit PRESENT S-Box & Inverse S-Box (`4 -> 4`):** Pure `{AND, XOR, XNOR}` Pareto frontiers from **`14` gates (`4` ANDs, `AD = 2`)** through `GD = 5` (`16`g / `15`g at `4` ANDs) down to the exhaustively proven minimum gate depth **`GD = 4` (`18`g / `6`A for `S`, `21`g / `7`A for `Sinv`)**.

## Complete Circuit Table (`0` NOT, `0` dead gates)

All metrics below are generated programmatically from `circuits/index.json`:

| Circuit | I/O Bits | Total Gates | AND | XOR | XNOR | NOT | Gate Depth | AND-Depth | Notes |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`present_sbox_min_gate`** | `4 -> 4` | **14** | **4** | 5 | 5 | **0** | **7** | **2** | Matches MC=4 and 14-gate size strictly over `{AND, XOR, XNOR}` (0 NOT, 0 OR/NOR/NAND) |
| **`present_sbox_min_and_gd5`** | `4 -> 4` | **16** | **4** | 10 | 2 | **0** | **5** | **2** | Minimum-AND (`4` ANDs) at `GD = 5`, `AD = 2` (`-2` GD vs `min_gate`) |
| **`present_sbox_min_gd`** | `4 -> 4` | **18** | **6** | 9 | 3 | **0** | **4** | **2** | Proven minimum `GD = 4` over `{AND, XOR, XNOR}` (`AD = 2`, `abs0GD` leaf outputs) |
| **`present_invsbox_min_gate`** | `4 -> 4` | **14** | **4** | 5 | 5 | **0** | **6** | **2** | 14-gate `4`-AND InvS-box at `GD = 6`, `AD = 2` via `w8 ^ w9 = w12` elimination |
| **`present_invsbox_min_and_gd5`** | `4 -> 4` | **15** | **4** | 6 | 5 | **0** | **5** | **2** | Minimum-AND (`4` ANDs) at `GD = 5`, `AD = 2` (`+1` gate vs `min_gate`) |
| **`present_invsbox_min_gd`** | `4 -> 4` | **21** | **7** | 9 | 5 | **0** | **4** | **2** | Proven minimum `GD = 4` over `{AND, XOR, XNOR}` (`AD = 2`, `abs0GD` leaf outputs) |
| **`present80_enc_min_gate`** | `144 -> 64` | **9,426** | **2,108** | 5,172 | 2,146 | **0** | **188** | **62** | Smallest gate & AND count (`527 × 4 = 2,108` ANDs, `0` gates for 80 round-counter flips, `-61` GD vs naive `GD=7` composition `249`) |
| **`present80_enc_min_and_low_gd`** | `144 -> 64` | **9,924** | **2,108** | 4,413 | 3,403 | **0** | **157** | **62** | Exact `2,108` ANDs at `GD = 157` (`-30` GD vs naive `GD=5` `187` via 0-GD `addRoundKey` absorption) |
| **`present80_enc_min_gd`** | `144 -> 64` | **11,414** | **3,102** | 6,618 | 1,694 | **0** | **126** | **62** | Lowest `(GD, AD)` in this release (`-30` GD vs naive `GD=4` `156`, slack-pruned 14-gate key schedule) |
| **`present80_dec_min_gate`** | `144 -> 64` | **9,426** | **2,108** | 4,750 | 2,568 | **0** | **200** | **66** | Symmetric `9,426` gates / `2,108` ANDs (14-gate `GD=6` InvS-box + 0-GD `addRoundKey` absorption) |
| **`present80_dec_min_and_low_gd`** | `144 -> 64` | **9,922** | **2,108** | 5,246 | 2,568 | **0** | **169** | **66** | Exact `2,108` ANDs at `GD = 169` (15-gate `GD=5` InvS-box + 0-GD `addRoundKey` absorption) |
| **`present80_dec_min_gd`** | `144 -> 64` | **12,101** | **3,183** | 6,217 | 2,701 | **0** | **133** | **66** | Lowest Decrypt GD (`19`-gate `6`-AND `sigma=6` InvS-box + slack-pruned `GD=4` key schedule, `-31` GD vs naive `164`) |
| **`present128_enc_min_gate`** | `192 -> 64` | **9,860** | **2,232** | 5,386 | 2,242 | **0** | **188** | **62** | Smallest gate & AND count (`558 × 4 = 2,232` ANDs, `0` gates for 80 round-counter flips, `-61` GD vs naive `GD=7` `249`) |
| **`present128_enc_min_and_low_gd`** | `192 -> 64` | **10,360** | **2,232** | 4,644 | 3,484 | **0** | **157** | **62** | Exact `2,232` ANDs at `GD = 157` (`-30` GD vs naive `GD=5` `187`) |
| **`present128_enc_min_gd`** | `192 -> 64` | **11,865** | **3,234** | 6,857 | 1,774 | **0** | **126** | **62** | Lowest `(GD, AD)` in this release (`-30` GD vs naive `GD=4` `156`, slack-pruned 14-gate key schedule) |
| **`present128_dec_min_gate`** | `192 -> 64` | **9,860** | **2,232** | 4,896 | 2,732 | **0** | **213** | **69** | Symmetric `9,860` gates / `2,232` ANDs (`AD = 69` via `delta_AD(x0) = 1` in key chain) |
| **`present128_dec_min_and_low_gd`** | `192 -> 64` | **10,356** | **2,232** | 5,392 | 2,732 | **0** | **182** | **69** | Exact `2,232` ANDs at `GD = 182` (15-gate `GD=5` InvS-box + 0-GD `addRoundKey` absorption) |
| **`present128_dec_min_gd`** | `192 -> 64` | **12,534** | **3,312** | 6,415 | 2,807 | **0** | **141** | **70** | Lowest Decrypt GD (`19`-gate `6`-AND `sigma=6` InvS-box + slack-pruned `GD=4` key schedule, `-31` GD vs naive `172`) |

> **Scope and prior-art note:** For the 4-bit PRESENT S-box itself, multiplicative complexity `MC = 4`, `AND`-depth `2`, and `14`-gate implementations (typically over bases allowing `OR`/`NOR`/`NAND`/`NOT`) are established prior art (Courtois, Hulme, & Mourouzis 2012; Stoffelen FSE 2016; Bao et al. ToSC 2019). The standalone S-box and InvS-box circuits here restrict strictly to the 2-input `{AND, XOR, XNOR}` basis (`0` NOT, `0` constant-`1` wire) and reach the exhaustively verified minimum gate depth `GD = 4` over `{AND, XOR, XNOR}`. Neither the NIST Circuit Complexity Project (`usnistgov/Circuits`) nor the University of Bristol MPC-Circuits archive (`Bristol Fashion`) publishes a full PRESENT-80 or PRESENT-128 Boolean circuit benchmark; full-cipher gate-depth savings above are therefore stated strictly against direct unabsorbed round-by-round composition (`31 × (GD_S + 1) + 1` for encryption: `249` at `GD_S=7`, `218` at `GD_S=6`, `187` at `GD_S=5`, `156` at `GD_S=4`; and `GD(K_32) + 1 + 31 × (GD_Sinv + 1)` for decryption: `164` for PRESENT-80 and `172` for PRESENT-128 at `GD_Sinv=4`) and across the Pareto frontier inside this release. No claim of proven global full-cipher gate-count or depth optimality is made.

## Algebraic Constructions

1. **Complete 16-Polarity `14`-Gate (`4`-AND, `AD = 2`) Pure-`{AND, XOR, XNOR}` S-Box Family & `0`-Gate Round-Counter Folding:**
   In PRESENT-80 (`PRESENT-128`), the 5-bit round counter `r = 1..31` is XORed into `K[19..15]` (`K[66..62]`), injecting `popcount(1..31) = 80` constant-`1` flips that rotate directly into the key-schedule S-box nibble `K[79..76]` (`K[127..124]`), realizing all `16` input polarity masks $\sigma \in \mathbb{F}_2^4$. We construct an explicit `14`-gate, `4`-AND, `AD = 2` pure-`{AND, XOR, XNOR}` circuit for $S(x \oplus \sigma) \oplus \tau_\sigma$ for every $\sigma \in \{0, \dots, 15\}$:
   - `12/16` polarities use the skeleton $w_4 = x_1 \oplus x_2$, $w_5 \in \{x_1 x_2, w_4 x_2, w_4 x_1\}$, $y_0 = w_5 \oplus (x_0 \oplus x_3)$, $w_{11} = w_4 \oplus y_0$, achieving `GD = 6` at $\sigma \in \{2, 3, 10, 11\}$ (specifically $\sigma = 2$, which is free on all `496` state S-boxes via `XOR <-> XNOR` in `addRoundKey`!) and `GD = 7` otherwise.
   - The remaining `4/16` polarities ($\sigma \in \{4, 5, 12, 13\}$) invert the $(y_0, w_{11})$ order to $w_{11} = (x_1 x_2) \oplus (x_0 \oplus x_3)$ and $y_0 = w_4 \oplus w_{11}$, achieving exact `14` gates and `GD = 6` as well.
   - Consequently, all `80` round-counter flips fold into `XOR <-> XNOR` gate polarities at **`0` extra gates and `0` constant-`1` wire**, giving exact `527 × 14 + 32 × 64 = 9,426` gates (`2,108` ANDs) for PRESENT-80 and `558 × 14 + 32 × 64 = 9,860` gates (`2,232` ANDs) for PRESENT-128.
2. **Exact `14`-Gate (`GD = 6`) & `15`-Gate (`GD = 5`) Pure-`{AND, XOR, XNOR}` Inverse S-Box (`sigma = 0, tau = 0`):**
   Exhaustive classification over $\mathbb{F}_2^4$ shows that every `4`-AND `AD = 2` implementation of `Sinv` uses a unique 2-dimensional Layer-1 quadratic subspace spanned by $q_0 = x_1 x_3$ and $q_1 = (x_0 \oplus x_2)(x_1 \oplus x_3)$. Within our `15`-gate `GD = 5` `Sinv` circuit, the two intermediate wires $w_8 = 1 \oplus x_0 \oplus x_1 \oplus x_3$ and $w_9 = 1 \oplus x_3 \oplus q_1$ satisfy $w_8 \oplus w_9 = x_0 \oplus x_1 \oplus q_1 = w_{12}$ identically, eliminating `w11 = x0 ^ x1` to yield a `14`-gate, `4`-AND, `GD = 6`, `AD = 2` pure-`{AND, XOR, XNOR}` `Sinv` at $\sigma = \tau = 0$. This matches forward encryption gate-for-gate (`9,426` gates for PRESENT-80 Decrypt, `9,860` gates for PRESENT-128 Decrypt).
3. **Exhaustively Proven Minimum-Depth (`GD = 4`, `AD = 2`) S-Box & InvS-Box via Shared Cubic Products:**
   Enumerating all reachable truth tables over `{AND, XOR, XNOR}` (`|D_0| = 4`, `|D_1| = 24`, `|D_2| = 263`) confirms that none of the three cubic output bits $(y_1, y_2, y_3)$ of `S` or `Sinv` is realizable at `GD <= 3` for any $(\sigma, \tau) \in \mathbb{F}_2^4 \times \mathbb{F}_2^4$, proving `GD = 4` is the exact minimum gate depth over `{AND, XOR, XNOR}`. Because `(y1, y3)` of `S` and `(y1, y2)` of `Sinv` share the identical degree-3 term $x_0(x_1 x_2 \oplus x_1 x_3 \oplus x_2 x_3)$, sharing a single depth-3 `AND` gate for that cubic product yields `18` gates (`6` ANDs, `GD = 4`, `AD = 2`) for `S` at $\sigma = 0$, and `21` gates (`7` ANDs) standalone / `19` gates (`6` ANDs, $\sigma = 6$) for `Sinv`.
4. **Zero-Gate-Depth `addRoundKey` Output-Reassociation Absorption (`-30` to `-31` GD at `0` Extra Gates) & Slack-Aware Key-Schedule Sizing:**
   Every critical output of our `S` and `Sinv` circuits has internal fanout `0` and form $y_j = u_j \oplus v_j$ (or `XNOR`) with $\mathrm{GD}(u_j) = D - 1$ and $\mathrm{GD}(v_j) \le D - 2$. Because the PRESENT-80 key schedule has maximum sequential S-box depth `2` (`4` in PRESENT-128), round keys $K_r$ arrive strictly ahead of the cipher state on rounds `r = 3..32` in encryption (and `r = 31..1` in decryption). Reassociating $(u_j \oplus v_j) \oplus k' = u_j \oplus (v_j \oplus k')$ evaluates $v_j \oplus k'$ in parallel with $u_j$ at **`0` extra gates and `0` extra Gate Depth**:
   - Encryption achieves `GD = 126` (`1 + 4 + 1 + 30 × 4`, saving `-30` GD vs naive `156`), `GD = 157` at exact minimum `2,108` / `2,232` ANDs (`-30` GD vs `187`), and `GD = 188` at exact minimum `9,426` / `9,860` gates (`-61` GD vs naive `14g GD=7` `249`).
   - Decryption absorbs all `31` post-`Sinv` `addRoundKey` layers at `0` GD (`GD = 133` vs naive `164` for PRESENT-80; `GD = 141` vs naive `172` for PRESENT-128).
   - In `min_gd` circuits, slack-aware key-schedule sizing retains `GD = 4` S-boxes only on depth-critical key-schedule rounds and uses `14`-gate `4`-AND S-boxes everywhere slack permits (saving `227` gates and `98` ANDs on PRESENT-128 Decrypt alone with `0` depth penalty).

## Specification & Bit-Order Convention

- **Standard:** Bogdanov et al. (CHES 2007) / ISO/IEC 29192-2:2012, 31 rounds + final post-whitening key `K_32`.
- **S-box (`x1:x4 -> y1:y4`):** LSB-first 4-bit nibble (`x1` = bit 0, `x4` = bit 3), `S = [C,5,6,B,9,0,A,D,3,E,F,8,4,7,1,2]`, `Sinv = [5,E,F,8,C,1,2,D,B,4,6,3,0,7,9,A]`.
- **Cipher input wiring (`p1:p64` or `c1:c64`, `k1:k80` or `k1:k128`):** LSB-first (`p1` = bit 0, `p64` = bit 63; `k1` = bit 0, `k80`/`k128` = MSB of the key register). Round keys are `K[79..16]` (PRESENT-80) and `K[127..64]` (PRESENT-128).
- **Cipher output wiring (`y1:y64`):** LSB-first 64-bit ciphertext (encryption) or plaintext (decryption).

## Verification & Reproducibility

Every circuit is verified by the bundled zero-dependency Python verifier against exhaustive 16/16 truth tables (for all 6 S-box/InvS-box circuits), all 4 official Bogdanov et al. (CHES 2007) Appendix I PRESENT-80 KATs, all 4 PRESENT-128 KATs, `256` bitsliced random vectors with Enc/Dec round-trip checks, exact programmatic gate/depth/dead-gate tallies, filename/index SHA-256 parity, and a last-gate must-fail mutation control:

```bash
sha256sum -c SHA256SUMS
python3 verify_present_circuits.py
```

## References

- **A. Bogdanov, L. R. Knudsen, G. Leander, C. Paar, A. Poschmann, M. J. B. Robshaw, Y. Seurin, & C. Vikkelsoe** (2007), *PRESENT: An Ultra-Lightweight Block Cipher*, Cryptographic Hardware and Embedded Systems — CHES 2007, LNCS 4727, pp. 450–466, Springer.
- **ISO/IEC 29192-2:2012**, *Information technology — Security techniques — Lightweight cryptography — Part 2: Block ciphers*.
- **N. T. Courtois, D. Hulme, & T. Mourouzis** (2012), *Solving Circuit Optimisation Problems in Cryptography and Cryptanalysis*, SHARCS 2012; *Multiplicative Complexity and Solving Generalized Brent Equations with SAT Solvers*, Computation Tools 2012.
- **K. Stoffelen** (2016), *Optimizing S-Box Implementations for Several Criteria Using SAT Solvers*, Fast Software Encryption — FSE 2016, LNCS 9783, pp. 140–160, Springer.
- **Z. Bao, J. Guo, S. Ling, & Y. Sasaki** (2019), *PEIGEN — A Platform for Evaluation, Implementation, and Generation of S-boxes*, IACR Transactions on Symmetric Cryptology, 2019(1):330–394.
- **N. P. Smart et al.**, *Bristol Fashion MPC Circuits*; **NIST Circuit Complexity Project** (`usnistgov/Circuits`).

## License

MIT License — see [LICENSE](LICENSE).
