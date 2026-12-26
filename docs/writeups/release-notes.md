# v1.0: Public release

*Suggested text for the GitHub release (tag `v1.0`).*

This is the first public, documented release of the code behind **[On the Practical Implementation of Impossible Differential Cryptanalysis on Reduced-Round AES](https://doi.org/10.1007/978-981-10-5421-1_6)** (ATIS 2017). It was written in 2015–2017 as part of a B.Tech project and an M.Tech thesis at IIT Kharagpur.

![Key elimination](https://raw.githubusercontent.com/ma08/btp-crypto/master/docs/assets/key-elimination.gif)

## Highlights

- **5-round AES-128 full key recovery** with 128.5 GB of RAM instead of ~4 TB, using a data–memory tradeoff ([details](../../aes/README.md)).
- **5-round AES-192/256**: K0 and K1 recovery. Plus an unpublished **6-round AES-256** (K1 given K0) experiment.
- **Mini-AES** toy versions that run in seconds: `make demo`.
- A from-scratch **[primer](../primer.md)**, a **code ↔ paper map**, and **animations generated from real runs**.

## What changed from the 2017 snapshot

- Reorganized into `aes/`, `mini-aes/`, `docs/`, `tools/` and `legacy/`. History is kept (`git log --follow` works).
- Removed committed binaries and scratch files. Converted the binary candidate-key outputs to readable text in `aes/attack/results/`.
- Added Makefiles everywhere and a top-level `make` / `make demo`.
- The attack programs now take command-line modes (`<diag>`, `bruteforce`, `list`) instead of commented-out calls in `main()`.
- `precompute_hashtable` takes the partition number and writes `hashtable1.bin` / `hashtable2.bin`, matching what `merge_hashtable` reads.
- Fixes: duplicate `build_key` that stopped `attack_aes128_5r` from linking; `close()` called on `FILE*` in the merge tool; debug-only early return in the AES-128 brute force; Mini-AES (nibble) debug output; Mini-AES (nibble) key filter now checks both single-active-cell patterns.
- AES-NI self-test now checks the FIPS-197 vectors for AES-128 and AES-256.
- Added `CITATION.cff`.

## Requirements

`gcc`/`g++` and an x86-64 CPU with AES-NI. The full AES attacks need about 100–130 GB of RAM and roughly 12 h per 32-bit key diagonal. The Mini-AES demos run anywhere.
