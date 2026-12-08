# Background: Real-Time Quantum Error Correction

This background outlines the fundamental architecture and timing constraints of real-time Quantum Error Correction (QEC).

**Specifically focusing on superconducting (IBM, Google) qubit systems.**

Note: It is recommended to study the basics through standard textbooks or coursework before proceeding.

# Chapters (read in order)
| Chapter | Topic | Exercises |
| :--- | :--- | :--- |
| [1. Why QEC](01_Why_QEC/README.md) | Noise sources, the error gap, error suppression vs. mitigation vs. correction | |
| [2. Stabilizer Basics](02_Stabilizer_Basics/README.md) | Pauli errors, parity checks, stabilizers, codespace, logical operators, $[[n, k, d]]$, CSS codes | [01_Basic](../01_Basic) 001 to 007 |
| [3. QEC Cycle](03_QEC_Cycle/README.md) | Syndrome extraction, the QEC round and its control loop, Pauli tracking, the logical cycle ($d$ rounds) | [004 Surface Code](../01_Basic/004_Surface_Code/README.md) |
| [4. Decoding](04_Decoding/README.md) | Throughput vs. latency, offline vs. real-time decoding | [004 Surface Code](../01_Basic/004_Surface_Code/README.md) |
| [5. Logical Error Rate](05_Logical_Error_Rate/README.md) | Logical errors, memory Z and memory X experiments, LER calculation, undetected error chains | [004 Surface Code](../01_Basic/004_Surface_Code/README.md), [005 Surface Code Stim](../01_Basic/005_Surface_Code_Stim/README.md) |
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
