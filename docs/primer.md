# A primer on impossible differential cryptanalysis

*About a 10-minute read. No prior cryptanalysis assumed. If you know what a block cipher is, you are ready.*

## 1. Differences, not values

A block cipher like AES scrambles a 128-bit block with a secret key. Looking at one ciphertext tells you nothing. Cryptanalysts look at **pairs**: encrypt two plaintexts `P` and `P'`, and follow their **difference** `ΔP = P ⊕ P'` through the cipher.

Differences behave predictably in places where values do not:

| AES step | What happens to the difference |
|---|---|
| AddRoundKey (XOR key) | **Unchanged.** The key cancels: `(x⊕k) ⊕ (x'⊕k) = x ⊕ x'` |
| ShiftRows | **Moved** to a known position |
| SubBytes (S-box) | Zero stays zero. Non-zero stays non-zero, but its *value* becomes unpredictable |
| MixColumns | Mixes the 4 bytes of a column. A column with *any* non-zero byte comes out with **all 4 bytes non-zero** (the MDS property, when 1 byte goes in) |

So if we only track *which bytes are non-zero* (**active**, shown in color) and which are zero (**passive**, shown in grey), the propagation is deterministic. This is called a **truncated differential**.

## 2. Something that never happens

Ordinary differential cryptanalysis looks for differences that happen *often*. **Impossible** differential cryptanalysis looks for differences that happen **never**, with probability exactly 0.

<img src="assets/impossible-differential.gif" alt="Miss-in-the-middle animation" width="100%">

For AES, Biham and Keller found this one:

* **Forward:** start with **one active byte**. After round 1's MixColumns, a full column is active. After round 2, **all 16 bytes** are active, with certainty.
* **Backward:** suppose the two outputs after 4 rounds (the last one has no MixColumns) are **equal on a diagonal**. Undo round 4 and that diagonal lines up into one zero column. Undo round 3's MixColumns: a zero column stays zero. Undo ShiftRows: **4 bytes must be zero** in the middle.
* The two directions disagree about the same state: 16 active versus at least 4 passive. **This differential is impossible.** The technique is called *miss-in-the-middle*.

## 3. From "impossible" to "this key is wrong"

Add one more round on top. Now we have 5 rounds:

<img src="assets/attack-5round.png" alt="5-round attack" width="100%">

Pick plaintext pairs that differ only on **one diagonal** (4 bytes). After the first round's ShiftRows, those 4 bytes sit in a single column. So whether the pair has exactly one active byte after round 1 depends on just **those 4 bytes of the first round key**: 2^32 possibilities, not 2^128.

Now collect **desired pairs**: pairs whose ciphertexts happen to be equal on a diagonal. For such a pair, the last 4 rounds look exactly like the impossible differential's bottom half. So if a key guess says *"this pair had one active byte after round 1"*, that guess has just predicted the impossible. **It is wrong.** Cross it off.

Every desired pair crosses off a slice of the 2^32 guesses. With enough desired pairs, only a handful survive, including the real key. Do this for all 4 diagonals and you have the whole first round key, which for AES-128 *is* the key.

You can watch this happen on a toy cipher, where the key space is 2^16 and fits in a 256×256 picture:

<p align="center"><img src="assets/key-elimination.gif" alt="Key elimination" width="380"></p>

## 4. Why nobody had run it

On paper the 5-round attack costs about 2^31 encryptions: minutes to hours of compute. In practice it hides two problems:

1. **The lookup table.** To cross off keys quickly, you precompute, for every input difference, which column values lead to a single active byte. That table has about 2^39–2^40 entries: **2–4 TB of RAM**.
2. **Finding desired pairs.** With 2^32 chosen plaintexts there are 2^63 pairs, and only 1 in 2^30 is desired. You cannot loop over them.

Our ATIS 2017 paper solved both:

* **Data–memory tradeoff.** A smaller table removes fewer keys per pair, so use more pairs. The math (see [aes/README.md](../aes/README.md#the-memory-problem-and-the-tradeoff)) shows that time stays the same while memory falls 32× (to a 64 GB table) and data grows 4.65×.
* **Bucketing instead of pairing.** Hash every plaintext by its 4 ciphertext-diagonal bytes. Any two plaintexts in the same bucket form a desired pair, found in linear time.
* **Compact layouts.** A flat value array plus cumulative counts for the table, a linked list packed into an array for the buckets, and a 0.5 GB bitmap for the keys. **128.5 GB total.**

The result is a full 128-bit key recovered in about 48 hours on one server.

## Further reading

* E. Biham, N. Keller. *Cryptanalysis of Reduced Variants of Rijndael.* 3rd AES Conference, 2000.
* E. Biham, A. Biryukov, A. Shamir. *Cryptanalysis of Skipjack Reduced to 31 Rounds Using Impossible Differentials.* EUROCRYPT 1999. [doi:10.1007/3-540-48910-X_2](https://doi.org/10.1007/3-540-48910-X_2)
* R. C.-W. Phan. *Mini Advanced Encryption Standard (Mini-AES): A Testbed for Cryptanalysis Students.* Cryptologia, 2002. [doi:10.1080/0161-110291890885](https://doi.org/10.1080/0161-110291890885)
* S. Kakarla, S. Mandava, D. Saha, D. Roy Chowdhury. *On the Practical Implementation of Impossible Differential Cryptanalysis on Reduced-Round AES.* ATIS 2017. [doi:10.1007/978-981-10-5421-1_6](https://doi.org/10.1007/978-981-10-5421-1_6)
