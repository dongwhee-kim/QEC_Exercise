# Background: Real-Time Quantum Error Correction

This background outlines the fundamental architecture and timing constraints of real-time Quantum Error Correction (QEC).

**Specifically focusing on superconducting (IBM, Google) qubit systems, with short notes on trapped-ion systems.**

Note: It is recommended to study the basics through standard textbooks or coursework before proceeding.

# Chapters (read in order)
| Chapter | Topic | Exercises |
| :--- | :--- | :--- |
| [1. Why QEC](01_Why_QEC/README.md) | Noise sources, superconducting vs. trapped-ion qubits, the error gap, error suppression vs. mitigation vs. correction | |
| [2. Stabilizer Basics](02_Stabilizer_Basics/README.md) | Pauli errors, parity checks, stabilizers, codespace, logical operators, $[[n, k, d]]$, CSS codes | [01_Basic](../01_Basic) 001 to 007 |
| [3. QEC Round](03_QEC_Round/README.md) | Syndrome extraction, QEC round time across platforms, the QEC round and its control loop, Pauli tracking, the logical cycle ($d$ QEC rounds) and the logical cycle time (LCT) | [004 Surface Code](../01_Basic/004_Surface_Code/README.md) |
| [4. Decoding](04_Decoding/README.md) | Throughput vs. latency, offline vs. real-time decoding | [004 Surface Code](../01_Basic/004_Surface_Code/README.md) |
| [5. Logical Error Rate](05_Logical_Error_Rate/README.md) | Physical error rate vs. logical error rate (LER), memory Z and memory X experiments, LER calculation, undetected error chains | [004 Surface Code](../01_Basic/004_Surface_Code/README.md), [005 Surface Code Stim](../01_Basic/005_Surface_Code_Stim/README.md) |
| [6. Toward FTQC](06_Toward_FTQC/README.md) | Lattice surgery, magic state distillation | [02_Application 004 Lattice Surgery](../02_Application/004_Lattice_Surgery/README.md) |

# References
**[1]** Google Quantum AI. 2021. Exponential suppression of bit or phase errors with cyclic error correction. Nature 595, 7867 (2021), 383. https://doi.org/10.1038/s41586-021-03588-y

**[2]** Google Quantum AI. Accessed: June 19, 2021. Quantum Computer Datasheet. https://quantumai.google/hardware/datasheet/weber.pdf.

**[3]** Paler, Alexandru, et al. "Software-based pauli tracking in fault-tolerant quantum circuits." 2014 Design, Automation & Test in Europe Conference & Exhibition (DATE). IEEE, 2014.

**[4]** Chamberland, Christopher, Pavithran Iyer, and David Poulin. "Fault-tolerant quantum computing in the Pauli or Clifford frame with slow error diagnostics." Quantum 2 (2018): 43.

**[5]** Knill, Emanuel. "Quantum computing with realistically noisy devices." Nature 434.7029 (2005): 39-44.

**[6]** Gidney, Craig. "Stim: a fast stabilizer circuit simulator." Quantum 5 (2021): 497.

**[7]** "Suppressing quantum errors by scaling a surface code logical qubit." Nature 614, no. 7949 (2023): 676-681.

**[8]** Stephens, Ashley M. "Fault-tolerant thresholds for quantum error correction with the surface code." Physical Review A 89.2 (2014): 022321.

**[9]** "Quantum error correction below the surface code threshold." Nature 638, no. 8052 (2025): 920-926.

**[10]** Das, Poulami, Aditya Locharla, and Cody Jones. "Lilliput: a lightweight low-latency lookup-table decoder for near-term quantum error correction." Proceedings of the 27th ACM International Conference on Architectural Support for Programming Languages and Operating Systems. 2022.

**[11]** Vittal, Suhas, Poulami Das, and Moinuddin Qureshi. "Astrea: Accurate quantum error-decoding via practical minimum-weight perfect-matching." Proceedings of the 50th Annual International Symposium on Computer Architecture. 2023.

**[12]** Alavisamani, Narges, et al. "Promatch: Extending the Reach of Real-Time Quantum Error Correction with Adaptive Predecoding." Proceedings of the 29th ACM International Conference on Architectural Support for Programming Languages and Operating Systems, Volume 3. 2024.

**[13]** Google Quantum AI, “Willow Spec Sheet,” Dec. 9, 2024. [Online]. Available: https://quantumai.google/static/site-assets/downloads/willow-spec-sheet.pdf.

**[14]** Kim, Dongwhee, Suhas Vittal, and Poulami Das. "DynaMite: Dynamic Measurement Scheduling To Accelerate Fault-Tolerant Quantum Programs." arXiv preprint arXiv:2611.05233 (2026).

**[15]** Tomita, Yu, and Krysta M. Svore. "Low-distance surface codes under realistic quantum noise." Physical Review A 90.6 (2014): 062320.

**[16]** Quantinuum, et al. "A 98-qubit trapped-ion quantum computer with all-to-all connectivity." Nature 655.8121 (2026): 81-86.

**[17]** Quantinuum, "Quantinuum Helios Product Data Sheet," Version 1.2, June 9, 2026. [Online]. Available: https://docs.quantinuum.com/systems/_static/assets/data_sheets/Quantinuum%20Helios%20Product%20Data%20Sheet.pdf.

**[18]** Quantinuum, "Quantinuum Systems FAQs." [Online]. Available: https://docs.quantinuum.com/systems/support/faqs.html (accessed Dec. 7, 2026).

**[19]** Gutiérrez, M., M. Müller, and Alejandro Bermúdez. "Transversality and lattice surgery: Exploring realistic routes toward coupled logical qubits with trapped-ion quantum processors." Physical Review A 99.2 (2019): 022330.

**[20]** Ryan-Anderson, C., et al. "Realization of real-time fault-tolerant quantum error correction." Physical Review X 11.4 (2021): 041058.
