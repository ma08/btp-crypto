---
title: "Breaking 5-round AES with 128 GB of RAM: open-sourcing my undergrad cryptanalysis code"
author: Sourya Kakarla
tags: [cryptography, aes, cryptanalysis, open-source, c]
---

# Breaking 5-round AES with 128 GB of RAM

*Open-sourcing the code from my B.Tech and M.Tech theses, nearly a decade later.*

Between 2015 and 2017, as a dual-degree student at IIT Kharagpur, I spent a lot of my time on a big server in the Crypto Research Lab trying to break AES. Not *real* AES. Nobody breaks full 10-round AES. I was after a 5-round version, using an attack that had existed on paper since 2000 but that, as far as we could tell, nobody had actually run.

That work became a paper at ATIS 2017, *[On the Practical Implementation of Impossible Differential Cryptanalysis on Reduced-Round AES](https://doi.org/10.1007/978-981-10-5421-1_6)*, with Srinath Mandava, Dr. Dhiman Saha and Prof. Dipanwita Roy Chowdhury. The code sat in a messy repository called `btp-crypto` (*BTP* = B.Tech Project) with directories like `ID-miniAES8`, binaries committed next to source, and a file literally named `doo`.

I've now cleaned it up, documented it, and added animations so that anyone can follow along: **[github.com/ma08/btp-crypto](https://github.com/ma08/btp-crypto)**.

![The impossible differential](../assets/impossible-differential.gif)

## The attack in four sentences

1. Take two AES states that differ in a single byte. After two rounds, all 16 bytes differ, with certainty.
2. Run two *ciphertexts* that are equal on one diagonal backward through two rounds, and at least four bytes in the middle must be equal. The two directions contradict each other, so this 4-round "differential" is **impossible**.
3. Put one extra round in front. Now, for any plaintext pair whose ciphertexts *do* collide on a diagonal, every guess of the first-round key that would push the pair into the impossible path must be wrong.
4. Collect enough such pairs, cross off enough wrong guesses, and the right key is what's left.

That's the attack by Eli Biham and Nathan Keller on 5-round AES. Its time complexity is about 2^31 encryptions, which on paper is "practical". The catch is that its precomputed lookup table needs about **4 TB of RAM**.

## Shrinking 4 TB to 128 GB

The key insight of our paper is a **data–memory tradeoff**. The lookup table tells you, for each desired pair, which ~2^8 key guesses to eliminate. Make the table smaller, and each pair eliminates fewer guesses. But you can make up for it with more pairs, and pairs only cost chosen plaintexts. Work out the math and the total work stays constant:

![Data-memory tradeoff](../assets/data-memory-tradeoff.png)

We picked a 64 GB table (2^34 entries) in exchange for 2^32 chosen plaintexts per key diagonal, up from 2^29.5. That's **32× less memory for 4.65× more data**.

The rest was data-structure work, the kind of thing nobody puts in a theory paper:

![Memory layout](../assets/memory-layout.png)

* The hash table is a single flat `uint32` array of values plus an array of cumulative counts. There are no pointers, no buckets and no allocator overhead.
* Finding the 2^33 useful pairs among 2^63 candidates is not a double loop. You bucket all 2^32 plaintexts by four bytes of their ciphertext, and every pair inside a bucket is automatically useful.
* Eliminated keys are tracked in a 2^32-bit (512 MB) bitmap.

Total: **128.5 GB**. On a 256 GB dual-Xeon server, with AES-NI for every encryption, one 32-bit chunk of the key took about 12 hours. The full AES-128 key took 48 hours. We then extended the attack to AES-192 and AES-256 (50 hours for a full 256-bit key), and later poked at a 6-round AES-256 variant.

## Watching it work

Waiting 12 hours to see whether your bitmap has one bit left is not a great way to learn. So the repo also includes the warm-up I wrote first: the same attack on **Mini-AES**, a 2×2-cell toy version of AES. With 8-bit cells, the key guess is 16 bits, so all 65,536 candidates fit in a 256×256 picture. Here is a real run, frame by frame:

![Key elimination](../assets/key-elimination.gif)

1,874 useful pairs later, one key is left, and it's the right one. The decay is a clean exponential, exactly what the math for the full attack predicts:

![Elimination curve](../assets/elimination-curve.png)

```bash
git clone https://github.com/ma08/btp-crypto && cd btp-crypto
make demo     # ~30 seconds on a laptop
```

## What I'd tell my 2016 self

* **Practical vs. theoretical is an engineering question.** "2^31 time" hid a 4 TB memory requirement. The interesting work was in making the constants fit the machine.
* **Build the toy first.** On Mini-AES a bug costs milliseconds. At full scale it costs a 12-hour run. (One toy bug, a key filter that only checked one of the two impossible patterns, quietly survived until this cleanup. The 8-bit version had it right all along.)
* **Commit your lab notes.** Some of my favorite artifacts in the repo are the raw notes: "time to load hashtable: 17 minutes", "AES 256 6 round given first 128: time taken 16 hours for 32 bits". They're in [`legacy/`](../../legacy) now.

## Credits

The code was written with **Srinath Mandava**, under the guidance of **Dr. Dhiman Saha** and **Prof. Dipanwita Roy Chowdhury** at the Crypto Research Lab, IIT Kharagpur. Parts of the AES reference code come from kokke's public-domain [tiny-AES-c](https://github.com/kokke/tiny-AES-c).

If you're a student learning cryptanalysis, I hope this saves you some nights. Issues and questions are welcome.

**Repo:** [github.com/ma08/btp-crypto](https://github.com/ma08/btp-crypto) · **Paper:** [ATIS 2017](https://doi.org/10.1007/978-981-10-5421-1_6) ([PDF](http://sourya.co/downloads/on_the_practical_implementation_atis_2017.pdf))
