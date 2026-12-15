# Proof

## Setting

A map $F:\mathbb F_2^4\to\mathbb F_2^n$ has differential branch number

$$\mathrm{DBN}(F)=\min_{x\ne y}\bigl(\mathrm{wt}(x\oplus y)+\mathrm{wt}(F(x)\oplus F(y))\bigr).$$

This is the minimum distance of the systematic code $C_F=\{(x,F(x))\}$ of length $4+n$ with 16 codewords. Conversely every binary systematic code with 16 codewords arises this way after a permutation of coordinates. Write $S_2(4,d)$ for the shortest length of such a code with minimum distance $d$, and $g_2(4,d)=\sum_{i=0}^{3}\lceil d/2^i\rceil$ for the Griesmer bound, which every linear $[n,4,d]$ code satisfies.

**Theorem.** The largest differential branch number of a map from 4 to 14 bits is 9, and from 4 to 15 bits it is 10. Equivalently, $S_2(4,9)=18<19=g_2(4,9)$ and $S_2(4,10)=19<20=g_2(4,10)$.

## Upper bound

Let $C$ have 16 codewords of length $L$ and minimum distance $r$. Summing the distance over the 240 ordered pairs of distinct codewords gives at least $240r$. Each coordinate with $a$ ones contributes $2a(16-a)\le128$ to the same sum. Hence $240r\le128L$.

* $L=18$ gives $r\le 9$ and $L=19$ gives $r\le10$.
* Distance 10 needs $L\ge 2400/128=18.75$, so $L\ge19$.
* A code of distance 9 and length $L$ becomes one of distance 10 and length $L+1$ after appending an overall parity bit: every extended codeword has even weight, so every distance becomes even and 9 becomes 10. So distance 9 needs $L\ge18$.

## Construction

Take a Hadamard matrix of order 20 with a constant first column and write $+1\mapsto0$, $-1\mapsto1$. Deleting the first column leaves 20 binary words of length 19, pairwise at distance exactly 10. The table `rows` in [Hadamard.lean](../Branch/Hadamard.lean) is one such set.

On the four low coordinates the 20 rows show 15 different patterns, and $0100$ (input 4) never occurs. Keep one row for each pattern that occurs and add the word $w^\ast=71188$. Its low bits are $0100$, and its distances to the 15 rows are 10 (twelve times), 12 (twice) and 14 (once). The 16 words

| input | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| codeword | 358832 | 193377 | 386754 | 199411 | **71188** | 249221 | 398822 | 317527 |

| input | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| codeword | 179416 | 361849 | 498442 | 420907 | 443068 | 273357 | 221534 | 110767 |

form a systematic code of length 19 and minimum distance 10 (bit 0 is the low bit). Deleting the top coordinate gives length 18 and minimum distance 9. Reading bits 4 to 18 as the output gives a map from 4 to 15 bits with branch number 10, and bits 4 to 17 give a map to 14 bits with branch number 9.

The same recipe worked for each order-20 Hadamard matrix we tried: Paley type I ($q=19$), Paley type II ($q=9$) and a Williamson matrix. That observation is computational and is not part of the formal proof.

A second, inequivalent witness found by a SAT search is also verified ([Witness.lean](../Branch/Witness.lean)). There every codeword has exactly one partner at distance 12, while 15 of the Hadamard codewords are mutually at distance 10.

## What this settles and what it does not

* Table 1 of Canteaut and Rasoolzadeh (ePrint 2026/3157) gives the intervals 8–9 and 9–10 for these two cases. The theorem fixes the differential values $\mathrm{MDBN}(4,14)=9$ and $\mathrm{MDBN}(4,15)=10$. The linear values $\mathrm{MLBN}(14,4)$ and $\mathrm{MLBN}(15,4)$ in the same cells are not addressed and remain open.
* Guerrini, Meneghetti and Sala left open whether systematic codes of distance 9 or 10 can violate the Griesmer bound (the case $r=3$ of their Theorem 38). For dimension 4 both do. The $(19,16,10)$ code in Example 1 of Bellini, Guerrini, Meneghetti and Sala is not systematic. The construction above is systematic.
* Alderson (arXiv 2604.03784) shows that every binary code of size $2^k$ with $d\le8$ meets the Griesmer bound. So $d=9$ is the first distance at which a systematic code can fall below it, and at $k=4$ it does.
