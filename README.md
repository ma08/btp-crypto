# Breaking 5-round AES on a single server

**Practical impossible-differential cryptanalysis of reduced-round AES: code from my B.Tech and M.Tech theses at IIT Kharagpur (2015–2017).**

<p align="center">
  <img src="docs/assets/impossible-differential.gif" alt="Animation of the 4-round impossible differential: a single active byte spreads to all 16 bytes going forward, while ciphertexts equal on one diagonal force 4 passive bytes going backward. The two cannot meet." width="100%">
</p>

In 2000, Biham and Keller described an attack that recovers the key of **5-round AES-128** with about 2^31 work. On paper that is practical. It had never been publicly run, because it needs about **4 TB of RAM**.

This repository holds the first public implementation of that attack. We cut the memory to **128.5 GB** with a *data–memory tradeoff* and a few tightly packed data structures. Then we ran it to full key recovery on one 256 GB server: AES-128 in 48 hours and AES-256 in 50 hours. The work was published at [ATIS 2017](https://doi.org/10.1007/978-981-10-5421-1_6) ([PDF](http://sourya.co/downloads/on_the_practical_implementation_atis_2017.pdf)).

The repository also includes the toy-scale warm-ups (*Mini-AES*), which run in seconds on a laptop. They are the easiest way to watch the attack work:

<p align="center">
  <img src="docs/assets/key-elimination.gif" alt="65,536 candidate keys of Mini-AES being eliminated pair by pair until a single key, the correct one, remains" width="420">
</p>

---

## What's inside

| Folder | What it is | Status | Read more |
|---|---|---|---|
| [`aes/attack/`](aes/attack) | **The paper's code.** 5-round AES-128 full key recovery, plus 5-round AES-192/256 (recovering K1). It also has an unpublished 6-round AES-256 extension. | Builds anywhere with AES-NI. A full run needs about 100–130 GB of RAM. | [`aes/README.md`](aes/README.md) |
| [`aes/aes-ni/`](aes/aes-ni) | Reduced-round AES-128/256 on Intel AES-NI intrinsics (supports any number of rounds) | Self-test checks the FIPS-197 vectors | [`aes/README.md`](aes/README.md#aes-ni) |
| [`mini-aes/`](mini-aes) | The same attack on scaled-down AES with 2×2 states (16-bit and 32-bit blocks) | Runs in milliseconds to seconds | [`mini-aes/README.md`](mini-aes/README.md) |
| [`docs/`](docs) | Primer on impossible differentials, publications, write-ups and figures | – | [`docs/README.md`](docs/README.md) |
| [`tools/visuals/`](tools/visuals) | Script that regenerates every figure and animation from real runs | – | – |
| [`legacy/`](legacy) | First portable-C version of the attack (2015–16) and original lab notes | Kept for history | [`legacy/README.md`](legacy/README.md) |

## Quick start

```bash
git clone https://github.com/ma08/btp-crypto.git && cd btp-crypto
make demo        # builds everything, runs the AES-NI self-test and both Mini-AES attacks (~30 s)
```

Expected output (abridged):

```
AES-128  PASS
AES-256  PASS
== Mini-AES, 4-bit cells: 5-round impossible differential attack ==
 key found partial is fb
== Mini-AES, 8-bit cells: 5-round impossible differential attack (~30 s) ==
recovered partial key (cells 0 and 3): ff ab after 1874 desired pairs
```

Requires `gcc`/`g++` and an x86-64 CPU with AES-NI (any Intel or AMD chip from roughly 2010 on). Running the full AES attacks is described in [`aes/README.md`](aes/README.md#running-the-full-attack).

## The idea in one picture

<p align="center"><img src="docs/assets/attack-5round.png" alt="5-round attack: one round of key guessing on top of a 4-round impossible differential" width="100%"></p>

1. **An impossible event.** Take two AES states that differ in one byte. After 4 rounds, their outputs can *never* be equal on a whole diagonal (animation above).
2. **Guess a bit of key.** Prepend one round. If two plaintexts differ on one diagonal, then whether they differ in exactly one byte after round 1 depends only on the **4 key bytes of that diagonal** (32 bits, not 128).
3. **Eliminate.** For each plaintext pair whose ciphertexts *are* equal on a diagonal (a *desired pair*), every 32-bit guess that would send it into the impossible path must be wrong. Cross those guesses off.
4. **Repeat** until about 500 candidates remain per diagonal. Do all 4 diagonals, then brute force the ~500^4 combinations.

The hard part is engineering. Step 3 needs a precomputed table to be fast, and in the original attack that table is **2 TB to 4 TB**. Step 4 needs 2^63 candidate pairs to be sifted down to the 2^33 desired pairs. The [AES deep dive](aes/README.md) explains how we fit it all into 128.5 GB.

```mermaid
flowchart LR
    A["Precompute<br/>hash table<br/>(2^34 entries, 96 GB)"] --> D
    B["Encrypt 2^32 chosen<br/>plaintexts<br/>(one diagonal varies)"] --> C["Bucket by ciphertext<br/>diagonal → desired pairs<br/>(32 GB desired table)"]
    C --> D["Eliminate wrong<br/>32-bit key guesses<br/>(0.5 GB bitmap)"]
    D --> E["~500 candidates<br/>per diagonal"]
    E -->|"× 4 diagonals"| F["Brute force<br/>→ full 128-bit key"]
```

## Results (from the paper)

| Target | Key recovered | Chosen plaintexts | Peak RAM | Wall time |
|---|---|---|---|---|
| 5-round AES-128 | K (full 128 bits) | 4 · 2^32 | 128.5 GB | 4 × 12 h = 48 h |
| 5-round AES-256 | K0 | 4 · 2^32 | 128.5 GB | 48 h |
| 5-round AES-256 | K1 | 4 · 2^25 | 98 GB | 2 h |
| 5-round AES-256 | K = K0‖K1 (full 256 bits) | 4 · 2^32 | 128.5 GB | 50 h |

Compared with Biham–Keller's estimate, we use **32× less memory** in exchange for **4.65× more data**. Time complexity is unchanged at 2^31.

<p align="center"><img src="docs/assets/data-memory-tradeoff.png" alt="Data-memory tradeoff chart" width="70%"></p>

## Publications

This repository contains the code for:

> **On the Practical Implementation of Impossible Differential Cryptanalysis on Reduced-Round AES**<br>
> Sourya Kakarla, Srinath Mandava, Dhiman Saha, Dipanwita Roy Chowdhury<br>
> *ATIS 2017*, Springer CCIS 719, pp. 58–72 · [DOI 10.1007/978-981-10-5421-1_6](https://doi.org/10.1007/978-981-10-5421-1_6) · [PDF](http://sourya.co/downloads/on_the_practical_implementation_atis_2017.pdf)

The same group's related work on the CAESAR candidate **PAEQ** (Gain, SPACE 2016 / HaSS 2017; DINAMITE, IET Information Security 2019) is listed in [`docs/publications.md`](docs/publications.md). That code is **not** in this repository. The page also maps each folder here to the paper or thesis it belongs to.

## Project timeline

| When | Milestone |
|---|---|
| Aug–Oct 2015 | Mini-AES with 4-bit cells, then 8-bit cells, plus the data sweep ([`mini-aes/`](mini-aes)) |
| Dec 2015 – Mar 2016 | First full-size 5-round AES-128 attack in portable C: hash table, desired pairs, partial keys ([`legacy/`](legacy)) |
| Oct 2016 | Move to AES-NI; 5-round AES-256 key recovery ([`aes/`](aes)) |
| 2017 | ATIS 2017 paper; M.Tech thesis; 6-round AES-256 experiments |
| 2026 | Cleaned up and documented for public release |

## Credits

- **Sourya Kakarla** ([@ma08](https://github.com/ma08)) and **Srinath Mandava** ([@srinath9795](https://github.com/srinath9795)) wrote the code and ran the experiments.
- **Dr. Dhiman Saha** and **Prof. Dipanwita Roy Chowdhury** (Crypto Research Lab, IIT Kharagpur) supervised the work.
- Portions of [`aes/attack/aes.c`](aes/attack/aes.c) come from kokke's public-domain [tiny-AES-c](https://github.com/kokke/tiny-AES-c). The AES-NI key expansion follows Shay Gueron's [Intel AES-NI white paper](https://www.intel.com/content/dam/doc/white-paper/advanced-encryption-standard-new-instructions-set-paper.pdf).

## Citing

If this code helps your research, please cite the ATIS 2017 paper (see [`CITATION.cff`](CITATION.cff); GitHub shows a "Cite this repository" button).

```bibtex
@inproceedings{kakarla2017practical,
  title     = {On the Practical Implementation of Impossible Differential Cryptanalysis on Reduced-Round {AES}},
  author    = {Kakarla, Sourya and Mandava, Srinath and Saha, Dhiman and Roy Chowdhury, Dipanwita},
  booktitle = {Applications and Techniques in Information Security (ATIS 2017)},
  series    = {Communications in Computer and Information Science},
  volume    = {719},
  pages     = {58--72},
  publisher = {Springer},
  year      = {2017},
  doi       = {10.1007/978-981-10-5421-1_6}
}
```

## License

GPL-2.0 (see [`LICENSE`](LICENSE)). The tiny-AES-derived files are public domain ([`legacy/aes-attack-v1-portable/unlicense.txt`](legacy/aes-attack-v1-portable/unlicense.txt)).

> **Note:** this is research code written by students in 2015–2017. It has been tidied up for reading, but not rewritten. It attacks *reduced-round* AES only. Full 10/12/14-round AES is unaffected.
