# Legacy

Earlier iterations, kept for history. Nothing here is needed to understand or run the current code.

| Path | What it is |
|---|---|
| [`aes-attack-v1-portable/`](aes-attack-v1-portable) | First full-size 5-round AES-128 attack (Dec 2015 – Mar 2016). Pure C on top of [tiny-AES-c](https://github.com/kokke/tiny-AES-c), before the move to AES-NI. `attack.cpp` / `hashTable.cpp` are the even earlier STL/Boost prototypes. `test.c` is upstream's test file and no longer compiles against the modified `AES128_ECB_encrypt(in, key, rounds, out)` signature. |
| [`aes-attack-memory-planning-2016.txt`](aes-attack-memory-planning-2016.txt) | Original back-of-the-envelope memory budget (struct sizes, 2^32–2^35 table entries, how to split the table into partitions). This is where the 128.5 GB design came from. |
| [`aes-attack-notes-2016.txt`](aes-attack-notes-2016.txt) | Run notes: "time to load hashtable: 17 minutes", 2^34 table entries of which 153,572,557 indices are empty, AES-256 K1 with 2^22–2^25 plaintexts, "6 round given first 128: 16 hours for 32 bits". |
| [`debug-culprit-pair-trace.txt`](debug-culprit-pair-trace.txt) | Output of `check_culprits()`: tracing one specific pair round by round through 6-round AES-256 while debugging which pair eliminated the true key. |

`aes-attack-v1-portable/TINY-AES-README.md` is tiny-AES-c's original README, kept with its public-domain [`unlicense.txt`](aes-attack-v1-portable/unlicense.txt).
