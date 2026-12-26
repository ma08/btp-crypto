# Mini-AES: the attack at toy scale

Before attacking AES we built the whole impossible-differential pipeline on **Mini-AES**. Mini-AES keeps AES's structure but shrinks the state to a **2×2 grid of cells**. The attack runs in milliseconds, the key space is small enough to *see* (as a 256×256 image), and each step can be checked by hand.

<p align="center"><img src="../docs/assets/key-elimination.gif" alt="Key elimination animation" width="420"></p>

| Folder | Cell size | Block / key | S-box | MixColumns | Partial key guessed |
|---|---|---|---|---|---|
| [`nibble/`](nibble) | 4 bits | 16 / 16 bits | Phan's Mini-AES S-box ([`sbox.txt`](nibble/sbox.txt)) | `[[3,2],[2,3]]` over GF(2^4), x^4+x+1 | 8 bits (2 nibbles) |
| [`byte/`](byte) | 8 bits | 32 / 32 bits | the AES S-box | `[[3,2],[2,3]]` over GF(2^8), the AES polynomial | 16 bits (2 bytes) |

The nibble version follows R. C.-W. Phan's [Mini Advanced Encryption Standard (Mini-AES): A Testbed for Cryptanalysis Students](https://doi.org/10.1080/0161-110291890885) (Cryptologia, 2002). Both versions use an AES-style key schedule: `w0' = w0 ⊕ S(w3) ⊕ round`, then `wi' = wi ⊕ w(i-1)'`.

## The attack (5 rounds)

The cells are stored column-major: `[c0 c1 | c2 c3]` means column 0 = `(c0, c1)` and column 1 = `(c2, c3)`. The *diagonal* `(c0, c3)` moves into column 0 under ShiftRows.

1. **Chosen pairs:** plaintexts that vary only on the diagonal `(c0, c3)`, with both cells different.
2. **Desired pairs:** the 5-round ciphertexts are equal on exactly one diagonal: `(c0, c3)` equal and `(c1, c2)` different, or the other way round.
3. **The impossible differential (rounds 2–5):** if exactly one cell is active after round 1, the next two rounds make every cell active. But a desired pair forces a whole column to be passive after round 4. That is a contradiction.
4. **Key elimination:** for each desired pair, encrypt one round under every guess of the 2 key cells on the diagonal. Any guess that gives *exactly one* active cell in column 0 after round 1 is wrong. Keep going until one guess is left.

```bash
make -C mini-aes/nibble && (cd mini-aes/nibble && ./idAttack)
#  37                        ← desired pairs used
#  key found partial is fb   ← true key {15,6,15,11}: cells 0 and 3 = f, b ✓

make -C mini-aes/byte && (cd mini-aes/byte && ./idAttack 27)
#  27 62339894 65535
#  recovered partial key (cells 0 and 3): ff ab after 1874 desired pairs   ← true key {ff,03,0f,ab} ✓
```

`./idAttack <n> [trace.bin]` caps the search at 2^n chosen pairs. The optional trace file records, for each of the 65,536 guesses, the index of the desired pair that eliminated it. [`tools/visuals/make_visuals.py`](../tools/visuals/make_visuals.py) uses it to draw the animation above and the curve below.

<p align="center"><img src="../docs/assets/elimination-curve.png" alt="Remaining keys vs desired pairs" width="75%"></p>

The curve follows a clean geometric decay. Each desired pair removes about 0.8 % of the surviving guesses. This is the same `2^k · (1 − p)^n` behaviour the full AES attack relies on, where it predicts ~483 survivors. The tail flattens at the end, because the last few wrong keys are only removed by the rare pairs that hit them.

### Data sweep

[`byte/sweep.sh`](byte/sweep.sh) reruns the attack with a cap of 2^20 to 2^27 chosen pairs. [`byte/output.txt`](byte/output.txt) holds the original 2015 results: `log2(cap)  chosen pairs used  keys eliminated`.

<p align="center"><img src="../docs/assets/mini-aes-data-sweep.png" alt="Keys remaining vs chosen pairs" width="70%"></p>

## Other programs

| Program | What it does |
|---|---|
| `analysis.c` | For every one of the 65,536 keys (nibble version), counts how many of the first 8,192 chosen pairs are desired pairs. This checks that the desired-pair rate does not depend on the key. |
| `xorAll.c` | Varies one cell over all values and XORs the reduced-round ciphertexts. This is a quick integral/"square" property experiment. |

## Changes made when open-sourcing

* `nibble/miniAES.c`: removed the debug `printf`s inside `aesEncryption()`. They printed every intermediate state and swamped the output.
* `nibble/idAttack.c`: the key filter now rejects *both* "exactly one active cell" patterns (`c0` only or `c1` only), as the byte version always did. With only one pattern checked, the attack stalled with 4 candidates left. With both, it recovers the key from 37 desired pairs.
* `byte/idAttack.c`: added the optional trace file and a human-readable final line.
