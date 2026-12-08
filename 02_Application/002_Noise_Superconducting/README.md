# Noise Model: Superconducting Qubits

# Objective
- Build the noise of a superconducting device from its own numbers: operation times, $T_1$ and $T_2$.
- Compute the QEC round time and how long each qubit waits (its idle time) in one QEC round, and turn the idle time into decoherence errors with the **Pauli twirling approximation [2]**.
- Add the error of the **dynamical decoupling (DD)** pulses that the IBM devices need.
- Add all of it to model B of 001 and compare **Google Sycamore (72-qubit)**, **Google Willow (105-qubit)**, **IBM Miami** and **IBM Berlin**: logical error rate (LER) per logical cycle and logical cycle time (LCT).

# Prerequisite
- [001 Circuit-Level Noise](../001_Circuit_Level_Noise/README.md): its `add_noise()` and model B are reused here.
- [3. QEC Round](../../00_Background/03_QEC_Round/README.md): QEC round, logical cycle and LCT.

# Terminology
- **$T_1$ (relaxation time)**: how long a qubit in $\vert 1\rangle$ takes to decay to $\vert 0\rangle$. It causes X and Y errors.
- **$T_2$ (dephasing time)**: how long a qubit keeps the phase between $\vert 0\rangle$ and $\vert 1\rangle$. It causes Z errors.
- **Idle time**: the time a qubit waits, not in any gate, measurement or reset.
- **Decoherence**: the errors a qubit gets while it waits.
- **Dynamical decoupling (DD)**: a sequence of single-qubit pulses (X, Y, X, Y) on a waiting qubit. The sequence does not change the state, and it suppresses idle errors.

# Configuration
- **QEC code**: rotated surface code, memory X and memory Z
- **Code distance (d)**: 3, 5, 7
- **QEC rounds**: $d$ (one logical cycle). The LER is per logical cycle.
- **Physical error rate (p)**: 0.001 on every device, with model B of 001: two-qubit gate $p$, single-qubit gate $0.1p$, measurement $p$, reset $p$, idle in a two-qubit gate layer $0.1p$. Only the times, $T_1$, $T_2$ and DD differ between the devices, so the comparison shows the effect of timing and coherence alone.
- **Simulator**: Google's Stim framework **[3]**
- **Decoder**: PyMatching **[4]**
- **Sampling**: stops at 1,000 logical errors or $10^7$ shots

# Device Parameters
| | Google Sycamore (72-qubit) | Google Willow (105-qubit) | IBM Miami | IBM Berlin |
| :--- | :---: | :---: | :---: | :---: |
| $T_1$ (µs) | 20 | 68 | 301 | 331 |
| $T_2$ (µs) | 30 | 89 | 232 | 270 |
| Single-qubit gate (ns) | 25 | 25 | 32 | 32 |
| Two-qubit gate (ns) | 34 | 42 | 161 | 76 |
| Measurement (ns) | 500 | 480 | 2400 | 2400 |
| Reset (ns) | 160 | 160 | 32 | 32 |
| QEC round (ns) | 921 | 1108 | sum of the operation times | sum of the operation times |
| $T_2$ measured with | repeated pulses ($T_{2,\mathrm{CPMG}}$) | repeated pulses ($T_{2,\mathrm{CPMG}}$) | one echo pulse (Hahn echo) | one echo pulse (Hahn echo) |

- All numbers are from the device table of DynaMite **[1]**. The Google QEC round times are published values; they are longer than the sum of the operations, so the qubits also wait between operations.

# Noise Model
1) QEC round and idle times. One QEC round runs reset, H, four two-qubit gate layers, H and measurement.

$$t_\mathrm{busy} = t_R + 2\,t_{1Q} + 4\,t_{2Q} + t_M, \qquad t_\mathrm{round} = \text{published value, or } t_\mathrm{busy}$$

$$t_\mathrm{idle,\,data} = t_\mathrm{round} - 4\,t_{2Q}, \qquad t_\mathrm{idle,\,ancilla} = \max\left(0,\; t_\mathrm{round} - t_\mathrm{busy}\right)$$

- A data qubit is busy only in the four two-qubit gate layers. An ancilla is busy in every operation of the round.

2) Decoherence (Pauli twirling approximation **[2]**): a qubit that waits for time $t$ gets an X, Y or Z error with

$$p_X = p_Y = \frac{1}{4}\left(1 - e^{-t/T_1}\right), \qquad p_Z = \frac{1}{2}\left(1 - e^{-t/T_2}\right) - \frac{1}{4}\left(1 - e^{-t/T_1}\right)$$

- $p_Z > p_X$ exactly when $T_2 < T_1$.
- In Stim this is `PAULI_CHANNEL_1(p_X, p_Y, p_Z)`, added at the start of each QEC round (right after the reset layer), on the data qubits with their idle time and on the ancillas with theirs.

3) DD pulses (IBM devices): while the ancillas are measured, the data qubits wait. One XYXY sequence (4 pulses) is added per 500 ns of measurement, right before each MR, and each pulse is a single-qubit gate error DEPOLARIZE1($0.1p$):

$$N_\mathrm{DD} = 4 \left\lceil t_M / 500\ \mathrm{ns} \right\rceil = 20 \ \text{pulses per QEC round}$$

- The Google devices get no DD pulses: their $T_2$ was measured with repeated pulses, so the protection is already in $T_2$.

# Overview
<img src="images/Round_Time_and_Errors.png" alt="Round_Time_and_Errors" width="100%">

- Left: one QEC round. A data qubit is busy only in the two-qubit gates (blue) and waits for the rest of the round. On the IBM devices the measurement alone takes 2.4 µs.
- Right: the error each data qubit gets per QEC round from waiting and from DD pulses, against the gate error $p$ (dashed line). All four devices get several times $p$; Google Sycamore gets 22.5 times $p$. (Temporary figure.)

# Steps
| Step | File | Fill the code |
| :--- | :--- | :--- |
| 1. Device numbers | `device_params.py` | (1) busy time of one QEC round, (2) idle times of data qubits and ancillas |
| 2. Decoherence and DD | `decoherence.py` | (3) Pauli twirling, (4) number of DD pulses |
| 3. Device noise | `device_noise.py` | (5) decoherence channel, (6) DD pulses before each MR, (7) decoherence at the start of each QEC round |
| 4. Check | `check_noise.py` | (Given) device numbers and check C |
| 5. Run | `main.py` | (Given) Part 1: device numbers. Part 2: check C. Part 3: LER and LCT |

- `generate_circuit.py`, `noise_model.py` and `sample_decode.py` are the solution of 001 (given).
- **Check C** compares the detector error model of your `add_decoherence()` with the solution's, with test rates that differ for every kind of error and with each device's own rates. It also checks that every qubit gets exactly $d$ decoherence channels and every data qubit $N_\mathrm{DD}$ pulses per QEC round.

# To do
- Complete the code in the sections marked **Fill the code**, blocks (1) to (7).

# Getting Started
- $ python main.py > result.txt (about 1 minute on one CPU core, about 200 MB of memory)
- Part 3 runs only when Part 1 and Part 2 pass.

# Answer (result.txt)
1) Part 1: device numbers (all PASS)

| | Google Sycamore | Google Willow | IBM Miami | IBM Berlin |
| :--- | :---: | :---: | :---: | :---: |
| QEC round (ns) | 921 | 1108 | 3140 | 2800 |
| Idle time, data qubit (ns) | 785 | 940 | 2496 | 2496 |
| Idle time, ancilla (ns) | 75 | 250 | 0 | 0 |
| Data qubit $p_X = p_Y$ | $9.622 \times 10^{-3}$ | $3.432 \times 10^{-3}$ | $2.065 \times 10^{-3}$ | $1.878 \times 10^{-3}$ |
| Data qubit $p_Z$ | $3.291 \times 10^{-3}$ | $1.821 \times 10^{-3}$ | $3.286 \times 10^{-3}$ | $2.723 \times 10^{-3}$ |
| Ancilla $p_X = p_Y$ | $9.357 \times 10^{-4}$ | $9.174 \times 10^{-4}$ | 0 | 0 |
| Ancilla $p_Z$ | $3.127 \times 10^{-4}$ | $4.851 \times 10^{-4}$ | 0 | 0 |
| DD pulses per QEC round | 0 | 0 | 20 | 20 |

2) Part 2: check C PASS for every $d$ and both memory experiments.

3) Part 3: LER per logical cycle at $p = 0.001$ (full counts in `result.txt`)

| Device | Memory | $d = 3$ | $d = 5$ | $d = 7$ |
| :--- | :---: | :---: | :---: | :---: |
| Google Sycamore | X | $1.65 \times 10^{-2}$ | $1.04 \times 10^{-2}$ | $5.63 \times 10^{-3}$ |
| Google Sycamore | Z | $2.90 \times 10^{-2}$ | $2.45 \times 10^{-2}$ | $1.68 \times 10^{-2}$ |
| Google Willow | X | $4.71 \times 10^{-3}$ | $1.85 \times 10^{-3}$ | $5.52 \times 10^{-4}$ |
| Google Willow | Z | $6.58 \times 10^{-3}$ | $3.08 \times 10^{-3}$ | $1.06 \times 10^{-3}$ |
| IBM Miami | X | $5.60 \times 10^{-3}$ | $2.40 \times 10^{-3}$ | $8.04 \times 10^{-4}$ |
| IBM Miami | Z | $4.32 \times 10^{-3}$ | $1.56 \times 10^{-3}$ | $5.05 \times 10^{-4}$ |
| IBM Berlin | X | $4.82 \times 10^{-3}$ | $1.98 \times 10^{-3}$ | $5.99 \times 10^{-4}$ |
| IBM Berlin | Z | $3.91 \times 10^{-3}$ | $1.42 \times 10^{-3}$ | $4.04 \times 10^{-4}$ |

| LCT (µs) | $d = 3$ | $d = 5$ | $d = 7$ |
| :--- | :---: | :---: | :---: |
| Google Sycamore | 2.76 | 4.61 | 6.45 |
| Google Willow | 3.32 | 5.54 | 7.76 |
| IBM Miami | 9.42 | 15.70 | 21.98 |
| IBM Berlin | 8.40 | 14.00 | 19.60 |

- **Which memory experiment is worse depends on $T_1$ and $T_2$.** Memory Z fails on X and Y errors of the data qubits, memory X on Z and Y errors. The Google devices ($T_2 > T_1$) get more X and Y errors, so their memory Z is worse; the IBM devices ($T_2 < T_1$) get more Z errors, so their memory X is worse. Report both.
- **Google Sycamore**: each data qubit gets $p_X + p_Y + p_Z = 2.25 \times 10^{-2}$ of decoherence per QEC round, 22.5 times $p$. From $d = 3$ to $d = 7$ the LER falls only 2.9 times in memory X and 1.7 times in memory Z.
- **Google Willow**: 2.6 times less decoherence per QEC round than Google Sycamore, and the LER falls 2.5 to 3.4 times per step of $d$ in memory X.
- **IBM Miami and IBM Berlin**: $T_1$ and $T_2$ are much longer (IBM Berlin 331 µs and 270 µs, Google Willow 68 µs and 89 µs), but the measurement takes 2.4 µs and 20 DD pulses add $2p$ per QEC round. Each data qubit gets $9.4 \times 10^{-3}$ (IBM Miami) and $8.5 \times 10^{-3}$ (IBM Berlin) of decoherence and DD error per QEC round, close to Google Willow's $8.7 \times 10^{-3}$, and the LERs at $d = 7$ of the three devices are of the same order ($4.0 \times 10^{-4}$ to $1.1 \times 10^{-3}$). Each logical cycle takes 2.5 to 2.8 times longer than on Google Willow.
- Part 1 and Part 2 must match exactly. Sampled numbers differ a little between machines and Stim versions (these come from Stim 1.15.0 and PyMatching 2.3.1), so `main.py` prints PASS when your LER is within 4 standard errors of the table above.

If the result differs from the above, please modify the code accordingly.

# Hint
- The busy time has one reset, two H layers, four two-qubit gate layers and one measurement. The ancilla idle time is never negative: on the IBM devices the round has no waiting, so it is 0.
- `PAULI_CHANNEL_1` takes three probabilities in the order $p_X$, $p_Y$, $p_Z$.
- The DD pulses go before every MR, the last one included: the data qubits wait in every QEC round.
- Check C cannot see the ancilla $p_Z$: the ancilla decoherence comes right after the ancilla reset, and a Z error on a freshly reset $\vert 0\rangle$ changes nothing.
- If the decoherence channels per qubit are not $d$, check where a QEC round starts: at the TICK that ends a reset layer (R or RX before the first round, MR at the end of every round), as in Fill the code (8) of 001.

# Additional Information
- **Decoherence of a whole round at one place.** A data qubit is in no gate between the last two-qubit gate of one round and the first of the next, so its whole idle time lies there and the model adds it at that place. Two simplifications remain: the first round is charged a full round of idle time, although the data qubits wait less before their first gate, and a data qubit at the boundary that also waits during a two-qubit gate layer gets only the idle error $0.1p$ there.
- **DD on the IBM devices.** The model counts the error of the DD pulses but keeps the Hahn-echo $T_2$, so the protection of the pulses is not credited. This is a pessimistic choice for the IBM devices.
- **Gates.** The devices' native two-qubit gate is CZ, and the two-qubit gate times above are CZ times. Stim's circuit uses CX with H gates, and the noise model gives them the same error rates.
- **Other values of $p$ and other devices.** `device_noise.device_circuit(distance, basis, device_key, p)` returns the noisy Stim circuit. It scales the gate, measurement, reset and DD pulse errors with $p$; the decoherence depends only on the device's times, $T_1$ and $T_2$. To try another device, add an entry to `DEVICES` in `device_params.py`.

# References
- **[1]** Kim, Dongwhee, Suhas Vittal, and Poulami Das. "DynaMite: Dynamic Measurement Scheduling To Accelerate Fault-Tolerant Quantum Programs." arXiv preprint arXiv:2611.05233 (2026).
- **[2]** Tomita, Yu, and Krysta M. Svore. "Low-distance surface codes under realistic quantum noise." Physical Review A 90.6 (2014): 062320.
- **[3]** Gidney, Craig. "Stim: a fast stabilizer circuit simulator." Quantum 5 (2021): 497.
- **[4]** Higgott, Oscar, and Craig Gidney. "Sparse blossom: correcting a million errors per core second with minimum-weight matching." Quantum 9 (2025): 1600.
