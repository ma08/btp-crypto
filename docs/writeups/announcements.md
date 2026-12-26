# Announcement drafts

Short-form copy for the public release. Edit freely. Attach `docs/assets/key-elimination.gif` or `docs/assets/impossible-differential.gif` wherever media is allowed.

---

## X / Twitter thread

**1/**
In 2016 I broke 5-round AES on a single server.

The attack had been on paper since 2000, but needed ~4 TB of RAM, so nobody had run it. We got it down to 128 GB.

I've finally open-sourced the code, with animations explaining how it works 🧵
github.com/ma08/btp-crypto
[attach impossible-differential.gif]

**2/**
The core trick is an *impossible differential*.

Two AES states differing in 1 byte → after 2 rounds, all 16 bytes differ.
Two ciphertexts equal on a diagonal → going backwards, 4 bytes must be equal.

Both can't be true. So any key guess that implies it is wrong.

**3/**
Each "desired pair" of ciphertexts crosses off a slice of the 2^32 key guesses. Repeat until only the real key is left.

Here's that happening for real on a toy AES with 65,536 keys:
[attach key-elimination.gif]

**4/**
The hard part was memory, not math.

The lookup table needs 2–4 TB. We showed that you can shrink the table and use more plaintexts instead, and the total time doesn't change.

4 TB → 128.5 GB. 2^29.5 → 2^32 plaintexts. Same 2^31 work.

**5/**
Plus some unglamorous data structures: a flat array for the table, plaintexts bucketed by ciphertext bytes so 2^33 useful pairs pop out of 2^63, and a 512 MB bitmap for keys.

Result: a full AES-128 key in 48 h, AES-256 in 50 h.

**6/**
Paper (ATIS 2017) with Srinath Mandava, Dhiman Saha and Dipanwita Roy Chowdhury: doi.org/10.1007/978-981-10-5421-1_6

Code + primer + toy version that runs in 30 s on a laptop: github.com/ma08/btp-crypto

(Reduced-round AES only. Your HTTPS is fine.)

---

## LinkedIn

**I'm open-sourcing the cryptanalysis code from my B.Tech and M.Tech theses at IIT Kharagpur.** 🔐

Back in 2015–2017, with Srinath Mandava and under the guidance of Dr. Dhiman Saha and Prof. Dipanwita Roy Chowdhury, I built what we believe was the first public implementation of Biham and Keller's impossible differential attack on 5-round AES.

The attack was "practical" on paper (2^31 operations), but it required ~4 TB of RAM. Our contribution was a data–memory tradeoff and a set of compact data structures that brought it down to 128.5 GB. That was enough to recover full AES-128 and AES-256 keys on a single server in about two days. The work was published at ATIS 2017.

Nearly a decade later, I've cleaned up the repo so that it's actually readable:
✅ a from-scratch primer on impossible differential cryptanalysis
✅ animations generated from real attack runs
✅ a toy-scale version that runs in 30 seconds on a laptop
✅ a code-to-paper map for anyone reproducing the results

The biggest lesson still holds for the AI systems work I do today: the gap between "theoretically feasible" and "actually runs" is almost always an engineering problem.

🔗 Code: https://github.com/ma08/btp-crypto
📄 Paper: https://doi.org/10.1007/978-981-10-5421-1_6

#Cryptography #AES #OpenSource #Security #IITKharagpur

---

## Hacker News (Show HN)

**Title:** Show HN: Breaking 5-round AES with 128 GB of RAM (2016 thesis code, now open source)

**Text:**
This is the code from my undergrad/master's theses (IIT Kharagpur, 2015–17). It implements Biham and Keller's impossible differential attack on 5-round AES, which has 2^31 time complexity but needed ~4 TB of RAM, and so had never been publicly run.

We traded memory for data (a 64 GB lookup table plus 2^32 chosen plaintexts instead of 2^29.5) and used a few compact array layouts, which got the whole thing to 128.5 GB. Full AES-128 key recovery took 48 h on one server using AES-NI. Paper: ATIS 2017.

I recently cleaned it up and added a primer, animations generated from real runs, and a Mini-AES version that runs in ~30 s (`make demo`). Happy to answer questions about the attack or the implementation. Obviously this is reduced-round AES only; full AES is unaffected.

---

## One-liners (GitHub "About", bios, slides)

* *First public implementation of the impossible differential attack on 5-round AES: 4 TB → 128 GB of RAM. ATIS 2017.*
* *Practical impossible-differential cryptanalysis of 5-round AES-128/256, with a toy Mini-AES version you can run in 30 s.*

**Suggested GitHub topics:** `cryptography` `cryptanalysis` `aes` `impossible-differential` `block-cipher` `aes-ni` `security-research` `c`
