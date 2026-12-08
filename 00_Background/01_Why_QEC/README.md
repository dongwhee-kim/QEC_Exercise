# 1. What is QEC? Why is it needed?

![Qubits_Are_Noisy](images/Qubits_Are_Noisy.png)
**Source: UT Austin - QUANTUM COMP SYS SW/ARCH PERSP (ECE 382V, Prof. Poulami Das)**

**Key Challenges in Quantum Computing** - Quantum states are inherently **fragile**, suffering from information loss due to environmental **decoherence** and **computational errors** stemming from sources such as imperfect gate operations and measurements.

**Quantum Error Characterization**
- **Gate Error**: A deviation from the ideal quantum gate operation, causing incorrect quantum states due to noise or other imperfections. Error-rates typically in the range of **0.006-0.064% (Single-qubit gate) and 0.15-0.51% (Two-qubit gate [CZ]) [13]**.
- **Decoherence Error**: Occurs when a quantum system interacts with its environment, causing the loss of quantum information stored in superposition or entanglement. It is typically characterized by two time constants, **$T_1$ (Relaxation)** and **$T_2$ (Dephasing)** times.
    - **In simulations**: decoherence during an idle time $t$ is approximated by random Pauli errors (Pauli twirling approximation **[15]**): $p_X = p_Y = \frac{1}{4}(1 - e^{-t/T_1})$ and $p_Z = \frac{1}{2}(1 - e^{-t/T_2}) - \frac{1}{4}(1 - e^{-t/T_1})$. The longer a qubit waits, the more errors it collects, so the length of a QEC round matters (see [3. QEC Round](../03_QEC_Round/README.md)).
- **Measurement Error**: The discrepancy between the actual quantum state and the classical outcome obtained after measurement. This includes errors from state projection failure or detector inefficiencies. State $$|1\rangle$$ more prone to errors than state $$|0\rangle$$ **[2]**. Error-rates typically in the range of **0.56-0.98% [13]**.
    - **Speed vs. accuracy**: a superconducting readout integrates a weak microwave signal over time. A shorter readout separates the 0 and 1 signals less well, and a longer readout gives the qubit more time to relax from 1 to 0 ($T_1$). Vendors calibrate the readout time to minimize the sum, e.g., 500 ns on Google Sycamore; a readout 10 times shorter has a 123 times higher error rate there **[14]**.
- **Correlated Error**: Errors that affect multiple qubits simultaneously or where an error on one qubit is dependent on the state or operation of another. These errors violate the standard assumption that errors occur independently.

    1) **Spectator Error**: Errors induced on a qubit (the spectator) that is not currently being operated on, often caused by the interaction with neighboring qubits undergoing gate operations.

    2) **Crosstalk Error**: Unintended coupling between qubits or control lines, where a signal intended for one qubit affects another (e.g., driving Qubit A inadvertently rotates Qubit B).
- **Leakage Error (Not a Pauli Error)**: A type of error where the qubit transitions out of the computational subspace (states $|0\rangle$ and $|1\rangle$) into **higher energy levels (e.g., $|2\rangle$)**, rendering standard quantum error correction protocols ineffective without specific leakage reduction techniques (e.g., Leakage Reduction Circuit (LRC)).

**Superconducting vs. Trapped-Ion Qubits**

| | Superconducting | Trapped ion |
| :--- | :--- | :--- |
| Qubit | A circuit on a chip, at a fixed position, coupled to its neighbors | One ion held by electric fields in a small trap. A two-qubit gate needs both ions in the same trap, so ions are moved between traps (quantum charge-coupled device, QCCD) **[17, 19]** |
| Coherence | $T_1$, $T_2$ of tens to hundreds of µs: Google Sycamore 20 / 30 µs, Google Willow (105-qubit) 68 / 89 µs, IBM Nighthawk r1 (June 2026 calibration) 232 to 331 µs **[14]** | $T_1$ longer than one minute, $T_2$ of seconds (Quantinuum) **[17, 18]** |
| Operation errors (mean) | Single-qubit gate 0.035%, two-qubit gate 0.33%, measurement 0.77% (Google Willow) **[13]** | Single-qubit gate 0.0025%, two-qubit gate 0.079%, state preparation and measurement 0.033% (Quantinuum Helios) **[16]** |
| Operation time | Gates 25 to 161 ns, measurement 0.5 to 2.4 µs **[14]** | Two-qubit gate about 70 µs (Quantinuum Helios) **[16]**; in a QCCD model, gates 5 to 40 µs, measurement about 400 µs, each step of moving an ion between traps 5 to 100 µs **[19]** |

Trapped-ion operations are hundreds of times slower, but the qubits stay coherent tens of thousands of times longer and each operation makes fewer errors. Superconducting operations are fast, but the qubits decohere within microseconds.

![Error_Gap](images/Error_Gap.png)
**Source: UT Austin - QUANTUM COMP SYS SW/ARCH PERSP (ECE 382V, Prof. Poulami Das)**

**Bridging the Error Gap**
- Current physical qubits suffer from relatively high **physical error rates** (typically **$\sim 10^{-3}$** per operation; $p$ in the figure).
- However, practical applications (e.g., large-scale factorization or chemical simulations) demand extremely high reliability, often requiring error rates as low as **$10^{-15}$** per operation. No physical qubit comes close, so programs run on logical qubits, and their **logical error rate (LER)** must be this low.
- To bridge this massive gap and build a useful Fault-Tolerant Quantum Computer (FTQC), we must efficiently handle errors in three fundamental ways - Quantum Error Suppression, Quantum Error Mitigation, and Quantum Error Correction.

![IBM_Quantum_Development_Roadmap](images/IBM_Quantum_Development_Roadmap.webp)
**Source: [IBM Quantum Roadmap 2025](https://www.ibm.com/quantum/blog/ibm-quantum-roadmap-2025)**

![Error_Suppression_Mitigation_Correction](images/Error_Suppression_Mitigation_Correction.png)

**Quantum Error Suppression**
- Attempts to prevent errors before they happen.
- Quantum hardware is designed to be more resistant to noise.
- Focuses on hardware-level noise reduction.
- The most basic level of handling errors.
- E.g., Dynamic Decoupling

**Quantum Error Mitigation (used in NISQ era)**
- Attempts to reduce the effect of errors after they happen.
- Runs quantum circuits multiple times to estimate the error-free outcome.
- Focuses on post-processing.
- Useful for today's noisy quantum devices.
- E.g., Gate Cancellations, Instruction Reordering, Efficient-mapping to reduce SWAPs, Circuit Cutting / Circuit Knitting, State Transformation (e.g., Apply X gates before measurement), Noise Matrix, Zero-noise extrapolation, Probabilistic error cancellation, Quasi-probability method, Virtual distillation method, Subspace expansion method.

[Quantum Error Correction (QEC, required for FTQC)](https://research.ibm.com/topics/quantum-error-correction)
- Attempts to detect and fix errors as they occur.
- Spreads a qubit's value across multiple physical qubits for redundancy.
- Focuses on real-time error detection and correction.
- More complex but necessary for fault-tolerant quantum computing.
- E.g., Shor Code, Surface Code, QLDPC Code

# References
Numbers follow the full list in the [Background index](../README.md#references).

**[2]** Google Quantum AI. Accessed: June 19, 2021. Quantum Computer Datasheet. https://quantumai.google/hardware/datasheet/weber.pdf.

**[13]** Google Quantum AI, “Willow Spec Sheet,” Dec. 9, 2024. [Online]. Available: https://quantumai.google/static/site-assets/downloads/willow-spec-sheet.pdf.

**[14]** Kim, Dongwhee, Suhas Vittal, and Poulami Das. "DynaMite: Dynamic Measurement Scheduling To Accelerate Fault-Tolerant Quantum Programs." arXiv preprint arXiv:2611.05233 (2026).

**[15]** Tomita, Yu, and Krysta M. Svore. "Low-distance surface codes under realistic quantum noise." Physical Review A 90.6 (2014): 062320.

**[16]** Quantinuum, et al. "A 98-qubit trapped-ion quantum computer with all-to-all connectivity." Nature 655.8121 (2026): 81-86.

**[17]** Quantinuum, "Quantinuum Helios Product Data Sheet," Version 1.2, June 9, 2026. [Online]. Available: https://docs.quantinuum.com/systems/_static/assets/data_sheets/Quantinuum%20Helios%20Product%20Data%20Sheet.pdf.

**[18]** Quantinuum, "Quantinuum Systems FAQs." [Online]. Available: https://docs.quantinuum.com/systems/support/faqs.html (accessed Dec. 7, 2026).

**[19]** Gutiérrez, M., M. Müller, and Alejandro Bermúdez. "Transversality and lattice surgery: Exploring realistic routes toward coupled logical qubits with trapped-ion quantum processors." Physical Review A 99.2 (2019): 022330.

---
[Background index](../README.md) | Next: [2. Stabilizer Basics](../02_Stabilizer_Basics/README.md)
