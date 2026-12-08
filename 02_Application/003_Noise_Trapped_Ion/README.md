# Noise Model: Trapped Ions (QCCD)

# Objective
- Learn how a trapped-ion machine with many small traps runs the surface code: a two-qubit gate needs both ions in one trap, so ions are split from their trap, moved through segments and junctions, and merged into another trap.
- Compute the time of one such move and how long each qubit waits (its idle time) in one QEC round on the QCCD machine of Jones and Murali **[1]**: one QEC round takes about 4 ms.
- Turn the idle time into dephasing (Z) errors, place them where the qubits wait, and see why only memory X is affected.
- Compare the logical error rate (LER) and logical cycle time (LCT) with the superconducting devices of [002](../002_Noise_Superconducting/README.md).

# Prerequisite
- [001 Circuit-Level Noise](../001_Circuit_Level_Noise/README.md): its `add_noise()` and model B are reused here.
- [002 Noise Model: Superconducting Qubits](../002_Noise_Superconducting/README.md): the same steps (QEC round, idle time, errors per QEC round) for another platform.
- [3. QEC Round](../../00_Background/03_QEC_Round/README.md): QEC round, logical cycle and LCT.

# Terminology
- **Trap**: a small region of the chip that holds a short chain of ions with electric fields. Any two ions in the same trap can do a two-qubit gate.
- **QCCD (quantum charge-coupled device)**: many small traps connected by transport **segments** and **junctions** (places where segments meet). Ions are moved from trap to trap.
- **Trap capacity**: the largest number of ions one trap holds. With capacity 2, a trap holds one qubit and keeps one place free for an ion that comes in.
- **Split / merge**: moving an ion out of its trap into a segment / from a segment into a trap.
- **Shuttle**: moving an ion along one segment.
- **MS gate (Mølmer-Sørensen gate)**: the two-qubit gate of trapped ions. A CNOT is one MS gate plus single-qubit rotations.
- **Dephasing**: the phase between $\vert 0\rangle$ and $\vert 1\rangle$ drifts while a qubit waits, which gives Z errors. $T_2$ is its time scale.

# Configuration
- **QEC code**: rotated surface code, memory X and memory Z
- **Code distance (d)**: 3, 5, 7
- **QEC rounds**: $d$ (one logical cycle). The LER is per logical cycle.
- **Machine**: the QCCD grid with trap capacity 2 of **[1]**, the design it finds best for the surface code.
- **Physical error rate (p)**: 0.001 with model B of 001, the same as in 002: two-qubit gate $p$, single-qubit gate $0.1p$, measurement $p$, reset $p$, idle in a two-qubit gate layer $0.1p$. Only the times and $T_2$ change, so the comparison with 002 shows the effect of timing and coherence alone. ([1] instead lowers its gate errors and its dephasing together; see Additional Information.)
- **Simulator**: Google's Stim framework **[4]**
- **Decoder**: PyMatching **[5]**
- **Sampling**: stops at 1,000 logical errors or $5 \times 10^7$ shots

# QCCD Parameters
| Operation | Time (µs) |
| :--- | :---: |
| Two-qubit MS gate | 40 |
| Single-qubit rotation | 5 |
| Measurement | 400 |
| Reset | 50 |
| Shuttle through one segment | 5 |
| Split, merge | 80 each |
| Junction entry, junction exit | 100 each |
| **QEC round** (grid, trap capacity 2) | **4085** |
| $T_2$ | 2.2 s |

- The operation times are Table 1 of **[1]**, which takes them from Gutiérrez et al. **[3]**. Table 1 gives junction entry and exit in one row of 100 µs; this module reads it as 100 µs each, the same way as its row for split and merge (80 µs each). Read as 100 µs for the whole crossing, as in [3] and in **[2]**, one move takes 270 µs instead of 370 µs.
- QEC round: Table 2 of [1] gives 4085 µs for $d$ = 3, 6 and 12, from its compiler's schedule. On this machine it does not grow with $d$ (Figures 8 and 9 of [1]), so this module uses 4085 µs for $d$ = 5 and 7 too.
- $T_2 = 2.2$ s is the value used in [1] and [3]. The relaxation time $T_1$ of trapped-ion qubits is far longer and is left out.

# Noise Model
1) One move to a neighbouring trap: split, shuttle, enter and leave the junction, shuttle, merge.

$$t_\mathrm{move} = t_\mathrm{split} + t_\mathrm{shuttle} + t_\mathrm{entry} + t_\mathrm{exit} + t_\mathrm{shuttle} + t_\mathrm{merge}$$

2) Busy time and idle times, as in 002 (an H gate is one rotation, a CNOT is one MS gate):

$$t_\mathrm{busy} = t_R + 2\,t_\mathrm{rot} + 4\,t_\mathrm{MS} + t_M$$

$$t_\mathrm{idle,\,data} = t_\mathrm{round} - 4\,t_\mathrm{MS}, \qquad t_\mathrm{idle,\,ancilla} = \max\left(0,\; t_\mathrm{round} - t_\mathrm{busy}\right)$$

- Most of the idle time is spent moving ions: [1] reports 13.5 ms of ion movement for 5 QEC rounds at $d = 3$ (Table 3), 2.7 ms per QEC round.
- The rotations that turn an MS gate into a CNOT are not counted; counting them (3 or 4 rotations of 5 µs per CNOT) would shorten the ancilla idle time by about 2%.

3) Dephasing **[1, 3]**: a qubit that waits (or is moved) for time $t$ gets a Z error with

$$p_Z = \frac{1}{2}\left(1 - e^{-t/T_2}\right)$$

- This is the Pauli twirling equation of 002 with $T_1 \to \infty$: $p_X = p_Y = 0$.

4) Where the Z errors go (Stim `Z_ERROR`):
- **Data qubits**: once per QEC round, at its start (right after the reset layer), as in 002.
- **Ancillas**: an ancilla is moved to the trap of each of its data qubits for the CNOTs ([1], Sec. 4.3). Its idle time is split into five equal parts, one in each gap around the four CNOT layers: right before the first and right after each of the four. Five Z errors of $p_Z(t/5)$ add up exactly to $p_Z(t)$.
- Why not at the start of the round, as in 002: there the ancilla has just been reset to $\vert 0\rangle$, and a Z error on $\vert 0\rangle$ does nothing. In 002 this dropped only the Z part of a short wait (0 to 250 ns), and the X and Y part still flipped $\vert 0\rangle$. Here every ancilla error is a Z error, so it must go where the ancilla holds a superposition or passes the error on.

# Overview
<img src="images/QEC_Round_QCCD.png" alt="QEC_Round_QCCD" width="100%">

- One QEC round of an X-type ancilla on the QCCD machine (temporary figure). The operations take 620 µs of the 4085 µs; the ancilla waits or moves in the five gaps, and a data qubit waits for everything but its four MS gates.

# Steps
| Step | File | Fill the code |
| :--- | :--- | :--- |
| 1. QCCD numbers | `device_params.py` | (1) one move to a neighbouring trap, (2) busy time of one QEC round, (3) idle times of data qubits and ancillas |
| 2. Dephasing | `dephasing.py` | (4) Z error probability |
| 3. Trapped-ion noise | `device_noise.py` | (5) dephasing of the data qubits per QEC round, (6) dephasing of the ancillas per gap |
| 4. Check | `check_noise.py` | (Given) QCCD numbers, check C, and the memory Z check |
| 5. Run | `main.py` | (Given) Part 1: QCCD numbers. Part 2: checks. Part 3: LER and LCT |

- `generate_circuit.py`, `noise_model.py` and `sample_decode.py` are the solution of 001 (given).
- **Check C** compares the detector error model of your `add_dephasing()` with the solution's, with test rates that differ for data qubits and ancillas and with the machine's own rates. It also checks that every data qubit gets $d$ Z errors and every ancilla $5d$.
- **Memory Z check**: Part 2 lists the error mechanisms that dephasing changes in memory Z and how many of them lie in a part of the decoding graph that holds the logical observable.

# To do
- Complete the code in the sections marked **Fill the code**, blocks (1) to (6).

# Getting Started
- $ python main.py > result.txt (about 5 minutes on one CPU core, about 200 MB of memory)
- Part 3 runs only when Part 1 and Part 2 pass.

# Answer (result.txt)
1) Part 1: QCCD numbers (PASS)

| | QCCD grid, trap capacity 2 |
| :--- | :---: |
| One move to a neighbouring trap | 370 µs |
| QEC round | 4085 µs |
| Operations of one QEC round without moving ions ($t_\mathrm{busy}$) | 620 µs |
| Idle time, data qubit | 3925 µs |
| Idle time, ancilla | 3465 µs (five gaps of 693 µs) |
| Data qubit $p_Z$ per QEC round | $8.913 \times 10^{-4}$ |
| Ancilla $p_Z$ per QEC round | $7.869 \times 10^{-4}$ (five gaps of $1.575 \times 10^{-4}$) |
| LCT, $d$ = 3 / 5 / 7 | 12.3 / 20.4 / 28.6 ms |

2) Part 2: check C PASS for every $d$ and both memory experiments. Memory Z: dephasing changes 20, 156 and 500 error mechanisms ($d$ = 3, 5, 7), none of them in a part of the decoding graph that holds the logical observable.

3) Part 3: LER per logical cycle at $p = 0.001$ (full counts in `result.txt`)

| Memory | $d = 3$ | $d = 5$ | $d = 7$ |
| :---: | :---: | :---: | :---: |
| X | $9.90 \times 10^{-4}$ | $1.96 \times 10^{-4}$ | $2.82 \times 10^{-5}$ |
| Z | $4.30 \times 10^{-4}$ | $5.41 \times 10^{-5}$ | $5.66 \times 10^{-6}$ |

Next to Google Willow (105-qubit) of 002, at the same $p$ and $d = 7$:

| | QCCD grid, trap capacity 2 | Google Willow (105-qubit) |
| :--- | :---: | :---: |
| QEC round | 4085 µs | 1108 ns |
| $T_2$ | 2.2 s | 89 µs |
| Decoherence per data qubit per QEC round | $8.9 \times 10^{-4}$ | $8.7 \times 10^{-3}$ |
| LER, memory X | $2.82 \times 10^{-5}$ | $5.52 \times 10^{-4}$ |
| LER, memory Z | $5.66 \times 10^{-6}$ | $1.06 \times 10^{-3}$ |
| LCT | 28.6 ms | 7.76 µs |

- **Dephasing does not touch memory Z.** A Z error never flips the logical observable of memory Z, so memory Z has the LER of model B alone; Part 2 shows it in the detector error model. Memory X carries all the dephasing: its LER is 2.3, 3.6 and 5.0 times that of memory Z at $d$ = 3, 5 and 7. The gap grows with $d$ because each step of $d$ lowers memory X less (5.0 and 7.0 times) than memory Z (8.0 and 9.6 times).
- **Slow but coherent.** One QEC round takes about 3,700 times longer than on Google Willow, but $T_2$ is about 25,000 times longer. Each data qubit gets $8.9 \times 10^{-4}$ of dephasing per QEC round, about one tenth of Google Willow's decoherence. At the same $p$ and $d = 7$, the LER is 20 times lower in memory X and about 190 times lower in memory Z.
- **The logical cycle is slow.** At $d = 7$ one logical cycle takes 28.6 ms, about 3,700 times longer than on Google Willow. A program needs that time for every logical step, and a decoder has milliseconds for each QEC round.
- Part 1 and Part 2 must match exactly. Sampled numbers differ a little between machines and Stim versions (these come from Stim 1.15.0 and PyMatching 2.3.1), so `main.py` prints PASS when your LER is within 4 standard errors of the table above. Memory Z at $d = 7$ stops at $5 \times 10^7$ shots with 283 logical errors.

If the result differs from the above, please modify the code accordingly.

# Hint
- One move has six steps: split, shuttle, junction entry, junction exit, shuttle, merge.
- A data qubit is busy only in the four MS gates. An ancilla is busy in every operation of the round.
- Use the same unit for $t$ and $T_2$: the times are in µs and $T_2$ = 2.2 s = $2.2 \times 10^6$ µs.
- Fill (5) and (6) each add one `Z_ERROR`. `add_dephasing()` (given) calls Fill (5) once per QEC round and Fill (6) five times per QEC round.
- On a Z-type ancilla, gaps 1 and 5 do nothing: before the first CNOT it is still $\vert 0\rangle$, and after the last CNOT a Z error does not change its Z-basis measurement. On an X-type ancilla every gap acts like a measurement error.

# Additional Information
- **Where the 4085 µs comes from.** The compiler of [1] puts each qubit in its own trap and moves each ancilla to the trap of its next data qubit, with one ion at a time in each segment and each junction. Table 2 of [1] shows that its round time matches the best time the authors computed by hand. The schedule itself is not in the paper, so this module takes the QEC round as given. **Try it**: write your own scheduler on a grid of traps with the times above and these rules, and see how close you get to 4085 µs; or try trap capacity 5 or 12, which [1] finds slower (Figure 9).
- **Gate improvement in [1].** [1] lowers all gate errors and the dephasing of idle qubits together by one factor (1X to 10X; 5X is about $10^{-3}$ per gate, so 1X is about $5 \times 10^{-3}$). To follow it with factor $f$, use $p = 5 \times 10^{-3} / f$ and $T_2 \times f$.
- **Heating.** Moving ions heats their motion and lowers the fidelity of later gates. [1] and [2] model it as $F = 1 - \Gamma\tau - A(2\bar{n} + 1)$ but give no values for $\Gamma$ and $A$, so this module keeps the gate errors of 001. [1] also considers cooling the ions before each two-qubit gate: heating is then left out, and each two-qubit gate takes 850 µs longer.
- **[2]** is the earlier QCCD study of Murali et al. for near-term programs (no QEC code). It introduced the split, move and merge model with junctions that [1] applies to the surface code. Its simulator (QCCDSim) has no license file, so no code from it is used.
- **Simplifications.** The idle time of a whole round is added at one place for data qubits and in five equal parts for ancillas; the real schedule of [1] spreads it differently. The QEC round for $d$ = 5 and 7 is assumed to equal Table 2's value.
- **Other values of $p$ and other machines.** `device_noise.device_circuit(distance, basis, device_key, p)` returns the noisy Stim circuit. To try another machine (another QEC round, $T_2$ or operation times), add an entry to `DEVICES` in `device_params.py`.

# References
- **[1]** Jones, Scott, and Prakash Murali. "Architecting Scalable Trapped Ion Quantum Computers using Surface Codes." Proceedings of the 31st ACM International Conference on Architectural Support for Programming Languages and Operating Systems, Volume 2 (ASPLOS '26). ACM, 2026: 175-190.
- **[2]** Murali, Prakash, Dripto M. Debroy, Kenneth R. Brown, and Margaret Martonosi. "Architecting noisy intermediate-scale trapped ion quantum computers." 2020 ACM/IEEE 47th Annual International Symposium on Computer Architecture (ISCA). IEEE, 2020: 529-542. Code (QCCDSim): https://github.com/prakashmurali/QCCDSim
- **[3]** Gutiérrez, M., M. Müller, and Alejandro Bermúdez. "Transversality and lattice surgery: Exploring realistic routes toward coupled logical qubits with trapped-ion quantum processors." Physical Review A 99.2 (2019): 022330.
- **[4]** Gidney, Craig. "Stim: a fast stabilizer circuit simulator." Quantum 5 (2021): 497.
- **[5]** Higgott, Oscar, and Craig Gidney. "Sparse blossom: correcting a million errors per core second with minimum-weight matching." Quantum 9 (2025): 1600.
