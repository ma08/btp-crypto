# 5-round AES: the full-size attack

This folder implements the attacks from **[On the Practical Implementation of Impossible Differential Cryptanalysis on Reduced-Round AES](https://doi.org/10.1007/978-981-10-5421-1_6)** (ATIS 2017, [PDF](http://sourya.co/downloads/on_the_practical_implementation_atis_2017.pdf)):

* **5-round AES-128:** full key recovery, using the Biham–Keller impossible differential.
* **5-round AES-192/256:** K0 as for AES-128, plus K1 through a path shifted down one round.
* **6-round AES-256, K1 given K0:** an extension from the M.Tech thesis. It is *not* in the paper.

New to impossible differentials? Read [the primer](../docs/primer.md) first. It builds the intuition with pictures.

```
aes/
├── aes-ni/                     reduced-round AES-128/256 on AES-NI (any number of rounds)
│   ├── aes_intrinsic.{c,h}
│   └── main.c                  FIPS-197 self-test  →  make -C aes/aes-ni test
└── attack/
    ├── precompute_hashtable.c  Algorithm 1: build the 2^34-entry hash table (two partitions)
    ├── merge_hashtable.c       merge the partitions into hashtable.bin
    ├── attack_aes128_5r.c      Algorithms 2–4: recover K0 one diagonal at a time + brute force
    ├── attack_aes256_5r_k1.c   §4.2: recover K1 of AES-192/256 (single-byte desired pairs)
    ├── attack_aes256_6r_k1.c   extension: 6-round AES-256, K1 given K0
    ├── attack_helper.{c,h}     state↔diagonal packing, key bitmap, I/O of candidate sets
    ├── aes.{c,h}               tiny-AES-c, extended with single-round inverse helpers
    └── results/                candidate-key files from the original runs (as text)
```

---

## 1. The attack, step by step

### The 4-round impossible differential

<img src="../docs/assets/impossible-differential.png" alt="4-round impossible differential" width="100%">

Two states that differ in **one byte** become different in **all 16 bytes** after two full rounds. This holds with certainty, because MixColumns is an MDS map. From the other end, if two **ciphertexts** after round 4 (which has no MixColumns) are equal on one of the diagonals

```
Dc = { (1,8,11,14), (2,5,12,15), (3,6,9,16), (4,7,10,13) }   (byte positions 1..16, column-major)
```

then undoing round 4 gives a whole column of zero difference, and undoing round 3 gives a zero diagonal. So at least 4 bytes must be passive in the middle, where the forward direction said all 16 are active. **No pair can ever follow this path.**

### Turning it into a key-recovery attack

<img src="../docs/assets/attack-5round.png" alt="5-round attack" width="100%">

Prepend one round. Choose plaintexts that are constant everywhere except **one diagonal** from

```
Dp = { (1,6,11,16), (2,7,12,13), (3,8,9,14), (4,5,10,15) }
```

That diagonal lands in a single column after ShiftRows. So whether a pair has exactly one active byte after round 1 depends on just **4 bytes of K0**, which is a 2^32 guess (the *partial key*).

* A **chosen pair** is two such plaintexts.
* A **desired pair** is a chosen pair whose ciphertexts are equal on some diagonal of Dc. This happens with probability 4 · 2^-32 = 2^-30.
* For every desired pair, each partial key that would give **one active byte after round 1** is wrong.

### Algorithm 1: precomputation makes elimination O(1)

Instead of trying all 2^32 guesses per desired pair, precompute which inputs work. For every column pair `(a,b,c,d)`, `(a',b,c,d)` that differs only in the first byte, apply `MixColumns⁻¹`, `ShiftRows⁻¹` and `SubBytes⁻¹` to both. This takes the column back onto a plaintext diagonal. Then store the first result under the difference of the two results:

```
HashTable[ col ⊕ col' ].append(col)
```

Given a desired pair (P1, P2), the eliminated partial keys are exactly `x ⊕ P1` and `x ⊕ P2` for every `x` in `HashTable[P1 ⊕ P2]`.

### The memory problem, and the tradeoff

The full table has about 2^40 values (2^39 after removing the symmetric half), which is **2–4 TB**. The paper's observation is this. With 2^x values per index on average, a desired pair removes about 2^(x+1) keys, and the number of keys left after 2^y desired pairs is

```
2^32 · (1 − 2^-32)^(2^(x+y+1))
```

Keep `x + y = 35` and roughly **483 wrong keys survive**, whatever x is. Time is proportional to 2^(x+y), so it does not change either. **Memory and data trade off one for one.**

<img src="../docs/assets/data-memory-tradeoff.png" alt="Data-memory tradeoff" width="75%">

| x (entries/index) | table entries | table size | desired pairs | chosen plaintexts |
|---|---|---|---|---|
| 9 | 2^41 | 8 TB | 2^26 | 2^28.5 |
| 7 (Biham–Keller) | 2^39 | 2 TB | 2^28 | 2^29.5 |
| 4 | 2^36 | 256 GB | 2^31 | 2^31 |
| 3 | 2^35 | 128 GB | 2^32 | 2^31.5 |
| **2 (this code)** | **2^34** | **64 GB** | **2^33** | **2^32** |
| 1 | 2^33 | 32 GB | 2^34 | 2^32.5 |

### Data structures that fit in 128.5 GB

<img src="../docs/assets/memory-layout.png" alt="Hash table and desired table layouts" width="100%">

* **Hash table** (96 GB): a flat value array `V` (2^34 × 4 B) plus a cumulative-count array `C` (2^32 × 8 B). Bucket `i` is `V[C[i] .. C[i+1])`. There are no pointers and no per-bucket allocations. See `read_hashtable()` in `attack_helper.c`.
* **Desired table** (32 GB): all 2^32 chosen plaintexts, bucketed by the 4 bytes of one ciphertext diagonal. Any two plaintexts in the same bucket form a desired pair, so the 2^63 chosen pairs are never enumerated. See `generateDesiredPairs()`.
* **Key bitmap** (0.5 GB): one bit per 32-bit partial-key guess.

> The paper describes the desired table as two `uint32` arrays (head `H` and next `N`). The code in this repo keeps the earlier variant from the commit history: an array of packed `{uint32 plaintext; Node* next}` nodes. It is the same idea, with 12-byte nodes instead of 4-byte indices.

---

## 2. Code ↔ paper map

| Paper | Code |
|---|---|
| Algorithm 1: Compute Hash Table | `precompute_hashtable.c` → `PreComputation()` (uses `InvCipherSinglePreComp()` in `aes.c`) |
| Data-memory tradeoff, x = 2 (2^34 entries) | two partitions of 2^33 entries → `merge_hashtable.c` |
| Fig. 4: hash table `V`/`C` | `read_hashtable(countarr, hasharr)` in `attack_helper.c` |
| Algorithm 2: Desired Pair Generation | `generateDesiredPairs()` in `attack_aes128_5r.c` |
| Algorithms 3–4: desired table + key elimination | `eliminateKeys()` and `attack()` in `attack_aes128_5r.c` |
| Brute force over the surviving partial keys | `bruteforce_partial_given()` in `attack_aes128_5r.c` |
| §4.2: AES-192/256, recovering K1 (Fig. 6) | `attack_aes256_5r_k1.c`. Chosen texts are picked after round 1 and decrypted with K0 by `InvCipherSingleRound()`. A pair is desired when a single ciphertext byte collides, so 2^25 texts suffice. |
| AES-NI (paper ref. [7]) | `aes/aes-ni/aes_intrinsic.c` |
| *Not in the paper:* 6-round AES-256, K1 given K0 | `attack_aes256_6r_k1.c` |

Packing conventions (`attack_helper.c`): `bufToInt_Plain(buf, d)` packs the 4 bytes of plaintext diagonal `d` (a Dp set) into a `uint32`. `bufToInt_Cipher(buf, d)` does the same for ciphertext diagonal `d` (a Dc set). `build_key()` reassembles a 128-bit key from four partial keys.

---

## 3. Running the full attack

> You need an x86-64 Linux box with AES-NI and about **130 GB of free RAM** (the paper used a 256 GB dual Xeon E5-2697 v2). The binary files total about 80 GB on disk. They are git-ignored.

```bash
cd aes/attack
make                                   # builds all five programs

# 1) Precompute the hash table (once; reused for every key and every diagonal)
./precompute_hashtable 1               # → hashtable1.bin  (2^33 entries)
./precompute_hashtable 2               # → hashtable2.bin  (next 2^33 entries)
./merge_hashtable                      # → hashtable.bin   (2^34 entries)

# 2) Recover each 32-bit diagonal of K0 (~12 h each; independent, so run them on different machines)
./attack_aes128_5r 0                   # → partialkey0.bin (~450–520 candidates)
./attack_aes128_5r 1
./attack_aes128_5r 2
./attack_aes128_5r 3

# 3) Combine the four candidate sets and brute force the full key
./attack_aes128_5r bruteforce
```

The secret key is hard-coded as `key_global` at the top of each attack file, and the "encryption oracle" is a local AES-NI call. Change `key_global` to attack a different key.

For AES-256 K1: `./attack_aes256_5r_k1 <diag>` (2^25 chosen texts, about 2 h). For the 6-round extension: `./attack_aes256_6r_k1 <diag>`, and `./attack_aes256_6r_k1 list` prints the surviving candidates.

<a id="aes-ni"></a>
### AES-NI building block

`aes/aes-ni/aes_intrinsic.c` exposes `AES128_ECB_encrypt(pt, key, rounds, ct)` and `AES256_ECB_encrypt(...)` for **any number of rounds**. The last round has no MixColumns, as the attack model assumes. `AES256_ECB_encrypt_inclastmix` keeps MixColumns in the last round. `make -C aes/aes-ni test` checks the FIPS-197 vectors. We also checked that 5-round output matches the portable tiny-AES implementation.

---

## 4. Results in this repo

[`attack/results/`](attack/results) holds the candidate sets recovered for **diagonal 0 of K1** (AES-256) in the original runs. They were converted from the binary `partialkey0.bin` files to text, and the true key `0x2eaa112f` is marked in each:

* `aes256-k1-diag0-full-run.txt`: **502 survivors** after all desired pairs. This is in line with the ~483 predicted by the formula above and the 450–520 seen in the paper.
* `aes256-k1-diag0-early-stop.txt`: 100 survivors. This run stopped once ≤ 100 candidates remained (the threshold in `attack_aes256_5r_k1.c`).

The original lab notes on the memory budget and running times are in [`../legacy/`](../legacy).

## 5. Known rough edges

* Parameters (the key, the table size, the number of plaintexts) are compile-time constants.
* The programs assume the 64-bit LP64 model (`long` = 8 bytes), and they allocate their tables with `malloc` without checking the result.
* The repo snapshot of `precompute_hashtable.c` takes the *first* 2^34 `(a, a', b, c, d)` tuples in loop order. The paper recommends random sampling to avoid a skewed table.
