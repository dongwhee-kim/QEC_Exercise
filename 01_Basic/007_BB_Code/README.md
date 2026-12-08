# BB Code (a qLDPC Code)

# Objective
- Learn what a **quantum low-density parity-check (qLDPC) code** is: every check acts on only a few qubits, but a check may act on qubits that are far apart. The **bivariate bicycle (BB) code** of Bravyi et al. **[1]** is one kind of qLDPC code and a representative, widely studied example.
- Build BB codes **by hand** from two polynomials: their parity check matrices $H_X$ and $H_Z$, the check that every X check commutes with every Z check, and the number of logical qubits $k$ (Part 1).
- Build the syndrome extraction circuit of **[1]** in Stim, add circuit-level noise, and decode with **BP-OSD** (Part 2, Part 3).
- Compare the $[[72, 12, 6]]$ BB code with 12 rotated surface code patches of the same distance: both protect 12 logical qubits, with 144 and 852 physical qubits (Part 3).

# Prerequisite
- [2. Stabilizer Basics](../../00_Background/02_Stabilizer_Basics/README.md): $[[n, k, d]]$, CSS codes, $H_X$ and $H_Z$, $k = n - \mathrm{rank}\,H_X - \mathrm{rank}\,H_Z$.
- [005 Surface Code Stim](../005_Surface_Code_Stim/README.md): Stim circuits, detectors, observables and the detector error model (DEM).

# Terminology
- **LDPC (low-density parity-check) code**: a code whose parity check matrix is sparse: each check involves a few bits, and each bit a few checks, however long the code is **[7]**. A **qLDPC code** is a quantum code with this property for its X checks and its Z checks. The surface code is a qLDPC code too (4 qubits per check), but it encodes only 1 logical qubit per patch.
- **BB code**: a qLDPC code whose checks come from two polynomials $A$ and $B$ in two variables $x$ and $y$ (hence *bivariate*) **[1]**. Every check acts on 6 data qubits; it encodes many logical qubits ($k = 12$ for the codes here) in few physical qubits.
- **Cyclic shift matrix** $S_\ell$: the $\ell \times \ell$ matrix whose row $i$ has a single 1, in column $(i+1) \bmod \ell$. $S_\ell^a$ shifts by $a$.
- **GF(2)**: arithmetic modulo 2 ($1 + 1 = 0$). Ranks of $H_X$ and $H_Z$ are taken over GF(2).
- **Memory Z**: prepare every logical qubit in $\vert 0 \rangle$, run QEC rounds, measure every data qubit, and check whether any logical Z value flipped. It detects X (and Y) errors.
- **BP-OSD** **[3]**: belief propagation (BP) estimates how likely each error mechanism is; when BP does not find a correction that explains the syndrome, ordered statistics decoding (OSD) picks the most likely mechanisms and solves the remaining linear system over GF(2). It works for any sparse check matrix. Matching (PyMatching, used in 004 and 005) needs each error to flip at most two detectors, but in a BB code one X error on a data qubit already flips three Z checks.
- **LER**: logical error rate, the probability that at least one of the logical qubits ends with a wrong value.

# Configuration
- **QEC codes**: five BB codes of **[1]** in Part 1; $[[72, 12, 6]]$ in Parts 2 and 3
- **Comparison**: 12 rotated surface code patches of $d = 6$ ($12 \times 71 = 852$ qubits, 12 logical qubits)
- **Experiment**: memory Z, $d = 6$ QEC rounds, as in **[1]** (it uses $d$ QEC rounds for a distance-$d$ code)
- **Noise**: the circuit-based noise model of **[1]**, with one physical error rate $p$ for every operation: each CNOT is followed by one of the 15 non-identity two-qubit Paulis ($p/15$ each), a reset prepares the wrong state with probability $p$, a measurement outcome flips with probability $p$, and a qubit that no operation touches in a layer gets X, Y or Z ($p/3$ each). [1] proposes BB codes for superconducting qubits; this is its noise model.
- **Physical error rate (p)**: 0.001, 0.002, 0.003
- **Simulator**: Stim **[4]**
- **Decoders**: BP-OSD (ldpc **[6]**) for the BB code, with the settings of **[1]**: min-sum BP, at most 10,000 iterations, OSD combination sweep of order 7. PyMatching **[5]** for the surface code.
- **Sampling**: stops at 100 logical errors (as in [1]; statistical uncertainty about 10%) or $2 \times 10^6$ shots

# The BB Code
1) Two commuting shift matrices on $\ell m$ positions, laid out on an $\ell \times m$ torus:

$$x = S_\ell \otimes I_m, \qquad y = I_\ell \otimes S_m, \qquad xy = yx$$

2) Two polynomials, each a sum of three powers of $x$ or $y$ (for $[[72,12,6]]$: $\ell = m = 6$):

$$A = A_1 + A_2 + A_3 = x^3 + y + y^2, \qquad B = B_1 + B_2 + B_3 = y^3 + x + x^2$$

3) The check matrices, for $n = 2\ell m$ data qubits split into a left block and a right block of $\ell m$ each:

$$H_X = \left[\, A \;\middle|\; B \,\right], \qquad H_Z = \left[\, B^T \;\middle|\; A^T \,\right]$$

- Each row has three 1s from $A$ and three from $B$: **every check acts on 6 data qubits**, for every code size.
- X check $i$ and Z check $j$ commute when they overlap on an even number of qubits: $H_X H_Z^T = A\,(B^T)^T + B\,(A^T)^T = AB + BA = 0$ (mod 2), because $A$ and $B$ are polynomials in the commuting $x$ and $y$, so $AB = BA$.
- $k = n - \mathrm{rank}\,H_X - \mathrm{rank}\,H_Z$ over GF(2). [1] finds the distance $d$ separately (by integer programming); this module quotes it.

4) The syndrome extraction circuit of **[1]** (its Supplementary Table 5): $n$ data qubits, $n/2$ X-check and $n/2$ Z-check ancillae, $2n$ qubits in all. One QEC round has 8 layers and 7 CNOT layers:

| Layer | X-check ancillae | Z-check ancillae |
| :---: | :--- | :--- |
| 1 | reset to $\vert + \rangle$ | CNOT through $A_1$ |
| 2 | CNOT through $A_2$ | CNOT through $A_3$ |
| 3 | CNOT through $B_2$ | CNOT through $B_1$ |
| 4 | CNOT through $B_1$ | CNOT through $B_2$ |
| 5 | CNOT through $B_3$ | CNOT through $B_3$ |
| 6 | CNOT through $A_1$ | CNOT through $A_2$ |
| 7 | CNOT through $A_3$ | measure (Z basis) |
| 8 | measure (X basis) | reset to $\vert 0 \rangle$ |

- "CNOT through $A_2$": X check $i$ does a CNOT (it is the control) with the data qubit where row $i$ of $A_2$ has its 1, in the left block for an $A$ term and in the right block for a $B$ term. Z check $i$ is the target of its CNOTs and uses column $i$ of the term, in the left block for a $B$ term and in the right block for an $A$ term.
- X checks and Z checks share layers 2 to 6, so the 6 + 6 CNOTs of an X check and a Z check fit in 7 layers. The order is [1]'s **[2]**; the order decides how a fault in the middle of the circuit spreads to the data qubits.

# Overview
<img src="images/BB_vs_Surface.png" alt="BB_vs_Surface" width="100%">

- Left: physical qubits that protect 12 logical qubits. Right: LER per QEC round, memory Z, under the same noise (Answer of Part 3).

# Steps
| Step | File | Fill the code |
| :--- | :--- | :--- |
| 1. BB code (Part 1) | `bb_code.py` | (1) cyclic shift matrix, (2) the matrix of one term ($x^a$ or $y^b$), (3) $H_X$ and $H_Z$, (4) rank over GF(2) |
| 2. Circuit | `bb_circuit.py` | (5) the data qubit that a check touches through one term |
| 3. Noise | `noise.py` | (6) noise before or after each operation, (7) idle qubits of a layer |
| 4. Decoding | `decode.py` | (8) count logical errors |
| 5. Check | `check_code.py` | (Given) every block against `solution/`, one at a time, with a hint |
| 6. Run | `main.py` | (Given) Part 1: codes. Part 2: circuit and noise. Part 3: LER |

- `surface_code.py` (given) builds the surface code circuit of 005 with Stim, with its X-check ancillae reset and measured in the X basis, as in the BB circuit, so that `noise.py` treats both circuits alike.
- `bb_circuit.memory_z_circuit()` and `decode.dem_matrices()` are given: read them to see how the 8 layers, the detectors and the logical observables are written in Stim.

# To do
- Complete the code in the sections marked **Fill the code**, blocks (1) to (8).

# Getting Started
- $ python main.py > result.txt (about 9 minutes on one CPU core, about 150 MB of memory; most of it is BP-OSD at $p = 0.001$)
- Part 2 runs only when Part 1 passes, and Part 3 only when Part 2 passes.

# Answer (result.txt)
1) Part 1: blocks (1) to (4) PASS, and $k$ of all five codes equals [1]'s

| Code | $\ell, m$ | $k$ | $d$ (from [1]) | $H_X H_Z^T$ | Qubits per check | Physical qubits ($2n$) | $k$ surface code patches of distance $d$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $[[72,12,6]]$ | 6, 6 | 12 | 6 | 0 | 6 | 144 | 852 |
| $[[90,8,10]]$ | 15, 3 | 8 | 10 | 0 | 6 | 180 | 1592 |
| $[[108,8,10]]$ | 9, 6 | 8 | 10 | 0 | 6 | 216 | 1592 |
| $[[144,12,12]]$ | 12, 6 | 12 | 12 | 0 | 6 | 288 | 3444 |
| $[[288,12,18]]$ | 12, 12 | 12 | 18 | 0 | 6 | 576 | 7764 |

- A check acts on 6 data qubits in every code, from 72 to 288 data qubits: the checks stay sparse as the code grows.
- Physical qubits: $n$ data qubits and $n$ ancillae. A surface code patch of distance $d$ has $2d^2 - 1$ qubits and 1 logical qubit, so $k$ logical qubits at the same code distance need $k(2d^2 - 1)$.

2) Part 2: blocks (5) to (8) PASS, and the DEMs of the noisy circuits equal the solution's
- $[[72,12,6]]$, noise locations per QEC round: 432 CNOTs ($6n$), 144 idle data qubits ($2n$), 0 idle ancillae, 72 resets and 72 measurements ($n$): exactly the counts of [1]. Every ancilla is busy in every layer; half of the data qubits wait in layers 1 and 7, and all of them in layer 8.
- $[[72,12,6]]$, memory Z, 6 QEC rounds: 144 qubits, 252 detectors (36 Z checks $\times$ 7), 12 logical observables, 2232 error mechanisms.
- Surface code $d = 6$, one patch: 71 qubits, 209 detectors, 1 logical observable, 3208 error mechanisms.

3) Part 3: LER, memory Z, 6 QEC rounds, 12 logical qubits (full counts in `result.txt`)

| $p$ | BB $[[72,12,6]]$, 144 qubits | 12 surface code patches, $d = 6$, 852 qubits | Surface / BB |
| :---: | :---: | :---: | :---: |
| 0.001 | $2.51 \times 10^{-4}$ ($4.19 \times 10^{-5}$ per QEC round) | $1.17 \times 10^{-3}$ ($1.95 \times 10^{-4}$ per QEC round) | 4.6 |
| 0.002 | $2.97 \times 10^{-3}$ ($4.96 \times 10^{-4}$ per QEC round) | $8.43 \times 10^{-3}$ ($1.41 \times 10^{-3}$ per QEC round) | 2.8 |
| 0.003 | $2.00 \times 10^{-2}$ ($3.36 \times 10^{-3}$ per QEC round) | $3.88 \times 10^{-2}$ ($6.57 \times 10^{-3}$ per QEC round) | 1.9 |

- **Fewer qubits and a lower LER.** The BB code protects 12 logical qubits with 5.9 times fewer physical qubits than 12 surface code patches of the same distance, and its LER is lower at every $p$. This is the main point of [1], seen here at small scale: one BB code block stores 12 logical qubits, where the surface code needs one patch per logical qubit.
- **The gap grows as $p$ falls.** From $p = 0.003$ to $0.001$, the LER of the BB code falls 80 times and that of the 12 patches 33 times.
- **LER of 12 patches.** Part 3 samples one patch and computes $P_{12} = 1 - (1 - P_1)^{12}$: the 12 logical qubits fail when at least one patch fails. Per QEC round: $1 - (1 - P)^{1/6}$.
- **What the BB code costs.** Each qubit needs CNOTs with 6 others, and some of them are far apart, where the surface code needs only nearest neighbours on a square grid; [1] proposes two layers of couplers for this. Decoding is slower too: on one core, BP-OSD decoded about a thousand shots per second at $p = 0.001$, and PyMatching hundreds of thousands.

# Hint
- (1) `np.roll(np.identity(size, dtype=np.uint8), power, axis=1)` moves the 1 of row $i$ from column $i$ to column $i + $ `power`.
- (2) The variable that shifts along $\ell$ is the **first** factor of the Kronecker product: `np.kron(shift_matrix(l, a), np.identity(m, ...))` is $x^a$.
- (3) Matrices of 0s and 1s: take every sum `% 2`. `np.hstack([a, b])` is $[A \mid B]$.
- (4) Two rows of the same pivot column: XOR the pivot row into the other (`rows[r] ^= rows[pivot]`). The rank is the number of pivots.
- (5) Z check $i$ is row $i$ of $[B^T \mid A^T]$, which is column $i$ of $B$ (left block) and of $A$ (right block).
- (6) An X error flips $\vert 0 \rangle$ and a Z-basis outcome; a Z error flips $\vert + \rangle$ and an X-basis outcome.
- (8) A shot is one logical error when **any** of its 12 observables is wrong: `np.any(..., axis=1)`, then count the rows.

# Additional Information
- **Memory Z only.** [1] counts a shot as failed when the X decoding or the Z decoding fails, so its logical error rates (its Table 1) are not comparable with Part 3. The circuit of [1] is not symmetric between X and Z checks (Z checks are measured one layer before X checks), so memory X can give a different LER. Also, [1] starts each run from a perfect code state and ends with one noiseless QEC round; here the resets at the start and the final data measurement are noisy, as in 005.
- **Different decoders.** The BB code is decoded with BP-OSD and the surface code with PyMatching, the usual decoder of each code. Part 3 compares the two codes as each is normally run.
- **Distance of the circuit.** A few faults inside the circuit can spread to more data qubits. [1] reports upper bounds on the circuit's distance: at most 6 for $[[72,12,6]]$ and at most 10 for $[[144,12,12]]$, whose code distance is 12.
- **Try it: $[[144, 12, 12]]$, the "gross code".** Set `CODE = "[[144,12,12]]"`, `SURFACE_D = 12` and `P_LIST = (0.005,)` in `main.py` (12 QEC rounds; 288 qubits against $12 \times 287 = 3444$). BP-OSD is far slower on it: about 2.5 shots per second at $p = 0.003$ and 0.4 at $p = 0.005$ on one core, so one batch of 1,000 shots (`decode.BATCH`) takes about 40 minutes at $p = 0.005$, where about 10% of the shots fail, and many hours at lower $p$.
- **History.** QEC codes with sparse checks come from classical LDPC codes **[7]**; quantum bicycle codes were introduced by MacKay et al. **[8]**, and BB codes generalize them with two variables **[1]**. BP **[11]** was tried on quantum codes early **[9]**, but it often fails to converge on them: many different errors give the same syndrome (degeneracy), and the Tanner graph has short cycles. Adding OSD **[12]** after BP gave BP-OSD **[3]**, which decodes finite-length qLDPC codes well. The toric code **[10]** is the qLDPC code that BB codes resemble most: both live on a torus, but BB checks act on 6 qubits and are not geometrically local.

# References
- **[1]** Bravyi, Sergey, Andrew W. Cross, Jay M. Gambetta, Dmitri Maslov, Patrick Rall, and Theodore J. Yoder. "High-threshold and low-overhead fault-tolerant quantum memory." Nature 627.8005 (2024): 778-782.
- **[2]** Bravyi, Sergey, et al. Code of [1] (Apache-2.0 license): https://github.com/sbravyi/BivariateBicycleCodes. The CNOT order of the circuit follows its `decoder_setup.py`.
- **[3]** Panteleev, Pavel, and Gleb Kalachev. "Degenerate quantum LDPC codes with good finite length performance." Quantum 5 (2021): 585.
- **[4]** Gidney, Craig. "Stim: a fast stabilizer circuit simulator." Quantum 5 (2021): 497.
- **[5]** Higgott, Oscar, and Craig Gidney. "Sparse blossom: correcting a million errors per core second with minimum-weight matching." Quantum 9 (2025): 1600.
- **[6]** Roffe, Joschka, David R. White, Simon Burton, and Earl Campbell. "Decoding across the quantum low-density parity-check code landscape." Physical Review Research 2.4 (2020): 043423. Software: https://github.com/quantumgizmos/ldpc
- **[7]** Gallager, R. G., "Low-density parity-check codes," IRE Transactions on Information Theory, Vol. 8, No. 1, pp. 21-28, 1962.
- **[8]** MacKay, David J. C., Graeme Mitchison, and Paul L. McFadden. "Sparse-graph codes for quantum error correction." IEEE Transactions on Information Theory 50.10 (2004): 2315-2330.
- **[9]** Poulin, D. and Chung, Y., "On the iterative decoding of sparse quantum codes," Quantum Information & Computation, Vol. 8, No. 10, pp. 987-1000, 2008.
- **[10]** Kitaev, A. Yu. "Fault-tolerant quantum computation by anyons." Annals of Physics 303.1 (2003): 2-30.
- **[11]** J. Pearl, "Reverend Bayes on inference engines: A distributed hierarchical approach," in Proceedings of the Second National Conference on Artificial Intelligence (AAAI-82), Pittsburgh, PA, 1982, pp. 133-136.
- **[12]** Fossorier, Marc P. C., and Shu Lin. "Soft-decision decoding of linear block codes based on ordered statistics." IEEE Transactions on Information Theory 41.5 (1995): 1379-1396.
