# Circuit-Level Noise

# Objective
- Add **circuit-level noise** to a noise-free circuit of Google's Stim framework **[2]** by hand, one operation at a time: resets, gates, measurements, and qubits that wait (idle).
- Prove that your noise is exactly Stim's built-in noise by comparing **detector error models (DEMs)**.
- Build a noise model in which every operation has its own error rate, with idle errors. The device noise models of 002 (superconducting) and 003 (trapped ion) start from it.
- See that the same physical error rate $p$ gives different logical error rates (LERs) under different noise models.

# Prerequisite
- 01_Basic/005: [01 Stim Tutorial](../../01_Basic/005_Surface_Code_Stim/01_Stim_Tutorial/README.md) and [02 Stim Structure](../../01_Basic/005_Surface_Code_Stim/02_Stim_Structure/README.md) (how a Stim surface code circuit is laid out).

# Terminology
- **Circuit-level noise**: every operation of the circuit can fail, each with its own error rate. 004 used a simpler model: data errors before each QEC round and measurement errors only.
- **Idle error**: an error on a qubit that waits while other qubits are in a gate.
- **Detector**: a parity of measurement outcomes that is 0 when there is no error, for example the same ancilla in two consecutive QEC rounds.
- **Detector error model (DEM)**: Stim's list of the independent error mechanisms of a noisy circuit. Each line has a probability and the detectors (D) and logical observables (L) that it flips.

# Configuration
- **QEC code**: rotated surface code, memory Z and memory X
- **Code distance (d)**: 3, 5, 7
- **QEC rounds**: $d$ (one logical cycle). The LER is per logical cycle.
- **Physical error rate (p)**: 0.002. At this rate the LER clearly falls as $d$ grows, and $d = 7$ still gives enough logical errors in under a minute.
- **Decoder**: PyMatching **[3]**, built from the DEM of the same noisy circuit
- **Sampling**: stops at 1,000 logical errors (statistical uncertainty about 3%) or $10^7$ shots

# Noise Models
| Operation | Noise | Where | Model A (Stim built-in) | Model B |
| :--- | :--- | :--- | :---: | :---: |
| Reset (R, RX, and the reset part of MR) | Flip | After | $p$ | $p$ |
| Measurement (M, MX, and the measurement part of MR) | Flip | Before | $p$ | $p$ |
| Single-qubit gate (H) | DEPOLARIZE1 | After | $p$ | $0.1p$ |
| Two-qubit gate (CX) | DEPOLARIZE2 | After | $p$ | $p$ |
| Idle: a used qubit that is not in the CX of a layer | DEPOLARIZE1 | In that layer | 0 | $0.1p$ |
| Data qubits at the start of each QEC round | DEPOLARIZE1 | After the reset layer | $p$ | 0 |
| Flip error used for resets and measurements | | | X_ERROR (Z_ERROR in the X basis) | DEPOLARIZE1 |

- **Model A** is the noise of Stim's built-in arguments `after_reset_flip_probability`, `before_measure_flip_probability`, `after_clifford_depolarization` (single- and two-qubit gates) and `before_round_data_depolarization`, all set to $p$. 005 uses it.
- **Model B** uses the per-operation weights of DynaMite **[1]** without decoherence. 002 adds the decoherence of each device on top of it.
- A flip error of rate $p$ always flips the outcome. DEPOLARIZE1 of rate $p$ applies X, Y or Z with probability $p/3$ each, and only two of the three flip a Z-basis outcome (X and Y), so the outcome flips with probability $2p/3$.

# Overview
<img src="images/Noise_Locations.png" alt="Noise_Locations" width="90%">

- The first QEC round of one X stabilizer with model B. A real X stabilizer acts on four data qubits; two are drawn. Each layer ends with a TICK. (Temporary figure.)
- In the full circuit a qubit idles in a CX layer only when no CX of that layer uses it: 20 idle locations per QEC round at $d = 3$ (Part 1 prints them).

# Steps
| Step | File | Fill the code |
| :--- | :--- | :--- |
| 1. Noise-free circuit | `generate_circuit.py` | (Given) Stim's circuit; data qubits, ancillas, used qubits |
| 2. Circuit-level noise | `noise_model.py` | (1) flip error of each basis, (2) reset, (3) measurement, (4) reset part of MR, (5) single-qubit gate, (6) two-qubit gate, (7) idle, (8) start of each QEC round |
| 3. Exact check | `check_noise.py` | (Given) checks A and B: compare DEMs |
| 4. Sampling and decoding | `sample_decode.py` | (9) count the logical errors of a batch |
| 5. Run | `main.py` | (Given) Part 1: checks. Part 2: LER table |

- **Check A**: your `add_noise()` with model-A settings vs Stim's built-in noise. Every error type gets its own rate (1, 2, 3, 4, 5 $\times 10^{-3}$), so a swapped rate fails too.
- **Check B**: your `add_noise()` with model-B settings vs `solution/noise_model.py`.

# To do
- Complete the code in the sections marked **Fill the code**, blocks (1) to (9).

# Getting Started
- $ python main.py > result.txt (about 2 minutes on one CPU core, about 200 MB of memory)
- Part 1 takes a few seconds. `main.py` runs Part 2 only when every check of Part 1 passes.

# Answer (result.txt)
1) Part 1: check A PASS and check B PASS for every $d$ and both memory experiments. Idle locations per QEC round: 20 ($d = 3$), 36 ($d = 5$), 52 ($d = 7$).

2) Part 2: LER per logical cycle at $p = 0.002$ (full counts in `result.txt`)

| Model | Memory | $d = 3$ | $d = 5$ | $d = 7$ |
| :---: | :---: | :---: | :---: | :---: |
| A | Z | $3.10 \times 10^{-3}$ | $1.03 \times 10^{-3}$ | $2.83 \times 10^{-4}$ |
| A | X | $3.40 \times 10^{-3}$ | $1.13 \times 10^{-3}$ | $3.42 \times 10^{-4}$ |
| B | Z | $1.61 \times 10^{-3}$ | $4.15 \times 10^{-4}$ | $9.76 \times 10^{-5}$ |
| B | X | $1.74 \times 10^{-3}$ | $4.55 \times 10^{-4}$ | $9.38 \times 10^{-5}$ |

- At the same $p$, model A's LER is 1.9 to 2.0 times model B's at $d = 3$ and 2.9 to 3.6 times at $d = 7$. A value of $p$ alone does not tell how noisy a device is: always state the noise model with the LER.
- Part 1 must match exactly. Sampled numbers differ a little between machines and Stim versions (these come from Stim 1.15.0 and PyMatching 2.3.1), so `main.py` prints PASS when your LER is within 4 standard errors of the table above, and INCONCLUSIVE when either side has fewer than 100 logical errors.

If the result differs from the above, please modify the code accordingly.

# Hint
- Noise goes **before** a measurement and **after** a reset or a gate. An error right after a measurement does not change the recorded outcome.
- If check A reports mechanisms only in the first QEC round and the final data readout, `p_meas` and `p_reset` may be swapped: in the middle rounds the two give the same detection events.
- Idle errors go only on **used** qubits. `circuit.num_qubits` is the largest qubit index plus one and also counts indices that no operation uses ($d = 3$: 26 indices, 17 used). The DEM check cannot see errors on unused qubits (they flip no detector), but the idle count of Part 1 can.
- A QEC round starts at the TICK that ends a reset layer: R or RX before the first round, MR at the end of every round. The last MR shares its layer with the final data measurement, so model A adds no data error after it.
- The DEM check proves that your noise gives the same detection events as the reference, which is all a decoder sees. It cannot tell DEPOLARIZE1 or DEPOLARIZE2 placed just before a gate from the same noise just after it (depolarizing noise looks the same on both sides of H and CX), or an X error from a Y error just before a Z-basis measurement.

# Additional Information
- One fault inside the syndrome extraction circuit can flip detectors of two different ancillas in two different QEC rounds at once. The DEM lists such mechanisms, and the decoding graph that PyMatching builds from it gets diagonal edges, which the graph of 004 did not have.
- Model A has no idle errors. Its data error at the start of every QEC round is the only error on data qubits that are not in a gate.
- Apart from the flip errors of model A, every noise of models A and B treats X, Y and Z errors alike. The decoherence of 002 does not: its X and Z errors have different rates. H turns a Z error into an X error, so such noise changes when it moves across H, and 002 has its own exact check.

# References
- **[1]** Kim, Dongwhee, Suhas Vittal, and Poulami Das. "DynaMite: Dynamic Measurement Scheduling To Accelerate Fault-Tolerant Quantum Programs." arXiv preprint arXiv:2611.05233 (2026).
- **[2]** Gidney, Craig. "Stim: a fast stabilizer circuit simulator." Quantum 5 (2021): 497.
- **[3]** Higgott, Oscar, and Craig Gidney. "Sparse blossom: correcting a million errors per core second with minimum-weight matching." Quantum 9 (2025): 1600.
