# Publications and what is in this repository

All papers below come from the Crypto Research Lab, Dept. of CSE, IIT Kharagpur. The [Google Scholar profile](https://scholar.google.com/citations?user=iW7jiUcAAAAJ) has the up-to-date list.

## Paper ↔ code map

| Work | Venue | Code here? | Where |
|---|---|---|---|
| **On the Practical Implementation of Impossible Differential Cryptanalysis on Reduced-Round AES** | ATIS 2017 | **Yes** | [`aes/`](../aes) |
| 6-round AES-256 (K1 given K0) extension | M.Tech thesis, 2017 (not in a paper) | **Yes** | [`aes/attack/attack_aes256_6r_k1.c`](../aes/attack/attack_aes256_6r_k1.c) |
| Mini-AES impossible differential warm-ups | B.Tech project, 2015 (not in a paper) | **Yes** | [`mini-aes/`](../mini-aes) |
| Gain: Practical Key-Recovery Attacks on Round-reduced PAEQ | SPACE 2016; extended in HaSS 2017 | No | – |
| DINAMITE: Internal Differential Match-in-the-end Attack on 8-round PAEQ | IET Information Security 2019 | No | – |

The original repository had a `PAEQ` entry, but it was only a dangling submodule pointer (commit `bc29ebe`, no `.gitmodules`) to a separate local repository that was never pushed. So the PAEQ attack code is not available here, and the pointer was removed during cleanup. If that repository turns up, it can be added as `paeq/`.

---

## Code in this repository

### On the Practical Implementation of Impossible Differential Cryptanalysis on Reduced-Round AES

**Sourya Kakarla**, Srinath Mandava, Dhiman Saha, Dipanwita Roy Chowdhury<br>
*Applications and Techniques in Information Security (ATIS 2017)*, Springer CCIS vol. 719, pp. 58–72<br>
[DOI 10.1007/978-981-10-5421-1_6](https://doi.org/10.1007/978-981-10-5421-1_6) · [Author PDF](http://sourya.co/downloads/on_the_practical_implementation_atis_2017.pdf)

> The first public implementation of Biham and Keller's impossible differential attack on 5-round AES-128. The original attack needs about 4 TB of memory. A data–memory tradeoff and custom data structures bring this down to 128.5 GB, with 2^32 chosen plaintexts per partial key and unchanged time complexity (2^31). The attack is extended to 5-round AES-192/256. Full keys were recovered in 48 h (AES-128) and 50 h (AES-256) on one server.

### Theses (IIT Kharagpur, Dual Degree B.Tech + M.Tech in CSE, 2012–2017)

* **B.Tech project (2015–16):** impossible differential attacks on Mini-AES, then the first full-scale 5-round AES-128 implementation. The repo name `btp-crypto` stands for **B**.**T**ech **P**roject.
* **M.Tech thesis (2016–17), *Cryptanalysis of AES and AES-based ciphers*:** AES-NI implementation, AES-192/256 key recovery, the 6-round AES-256 experiments, and the PAEQ work below. Nominated for the Best Master's Thesis award.

---

## Related work (code not included)

### Gain: Practical Key-Recovery Attacks on Round-reduced PAEQ

Dhiman Saha, **Sourya Kakarla**, Srinath Mandava, Dipanwita Roy Chowdhury

* *Security, Privacy, and Applied Cryptography Engineering (SPACE 2016)*, LNCS 10076. [DOI 10.1007/978-3-319-49445-6_11](https://doi.org/10.1007/978-3-319-49445-6_11)
* Extended version, *Journal of Hardware and Systems Security* 1(3), 2017, pp. 282–296. [DOI 10.1007/s41635-017-0010-5](https://doi.org/10.1007/s41635-017-0010-5)

> PAEQ is a CAESAR authenticated-encryption candidate by Biryukov and Khovratovich. It is built on AESQ, a 512-bit permutation made of four parallel AES states. Gain (**G**uess **a**nd **In**vert) is a guess-and-determine analysis that exploits limited key diffusion in the mode and inside AESQ. It gives practical key recovery on round-reduced PAEQ.

### DINAMITE: Internal Differential Match-in-the-end Attack on 8-round PAEQ

Dhiman Saha, **Sourya Kakarla**, Dipanwita Roy Chowdhury<br>
*IET Information Security* 13(4), 2019, pp. 378–388. [DOI 10.1049/iet-ifs.2018.5033](https://doi.org/10.1049/iet-ifs.2018.5033)

> Combines *internal differentials* (differences between the parallel branches of the state, rather than between two plaintexts) with guess-and-determine. The result is a "match-in-the-end" attack that reaches the full 8 rounds of PAEQ, removing the dropped-last-shuffle restriction of the earlier attack.

## BibTeX

```bibtex
@inproceedings{kakarla2017practical,
  title     = {On the Practical Implementation of Impossible Differential Cryptanalysis on Reduced-Round {AES}},
  author    = {Kakarla, Sourya and Mandava, Srinath and Saha, Dhiman and Roy Chowdhury, Dipanwita},
  booktitle = {Applications and Techniques in Information Security (ATIS 2017)},
  series    = {CCIS}, volume = {719}, pages = {58--72}, publisher = {Springer}, year = {2017},
  doi       = {10.1007/978-981-10-5421-1_6}
}
@inproceedings{saha2016gain,
  title     = {Gain: Practical Key-Recovery Attacks on Round-reduced {PAEQ}},
  author    = {Saha, Dhiman and Kakarla, Sourya and Mandava, Srinath and Roy Chowdhury, Dipanwita},
  booktitle = {Security, Privacy, and Applied Cryptography Engineering (SPACE 2016)},
  series    = {LNCS}, volume = {10076}, publisher = {Springer}, year = {2016},
  doi       = {10.1007/978-3-319-49445-6_11}
}
@article{saha2017gain,
  title   = {Gain: Practical Key-Recovery Attacks on Round-Reduced {PAEQ}},
  author  = {Saha, Dhiman and Kakarla, Sourya and Mandava, Srinath and Roy Chowdhury, Dipanwita},
  journal = {Journal of Hardware and Systems Security}, volume = {1}, number = {3}, pages = {282--296}, year = {2017},
  doi     = {10.1007/s41635-017-0010-5}
}
@article{saha2019dinamite,
  title   = {{DINAMITE}: Internal Differential Match-in-the-end Attack on Eight-Round {PAEQ}},
  author  = {Saha, Dhiman and Kakarla, Sourya and Roy Chowdhury, Dipanwita},
  journal = {IET Information Security}, volume = {13}, number = {4}, pages = {378--388}, year = {2019},
  doi     = {10.1049/iet-ifs.2018.5033}
}
```
