# Noise Model: Trapped Ions (QCCD)

Status: 🆕 planned. It builds on [001 Circuit-Level Noise](../001_Circuit_Level_Noise/README.md) and [002 Noise Model: Superconducting Qubits](../002_Noise_Superconducting/README.md).

# QCCDSim
This module follows the QCCD model of **QCCDSim [1]**.
- Paper: Murali, Prakash, Dripto M. Debroy, Kenneth R. Brown, and Margaret Martonosi. "Architecting noisy intermediate-scale trapped ion quantum computers." 2020 ACM/IEEE 47th Annual International Symposium on Computer Architecture (ISCA). IEEE, 2020: 529-542. [IEEE Xplore](https://ieeexplore.ieee.org/document/9138945)
- Code: [github.com/prakashmurali/QCCDSim](https://github.com/prakashmurali/QCCDSim)
- The QCCDSim repository has no license file, so this module does not copy its code. It re-implements the operation model described in the paper, with the operation times given there.

# Objective
- Model a trapped-ion QCCD machine: ions sit in traps connected by junctions, and a two-qubit gate needs both ions in the same trap, so ions are split from a chain, moved, and merged into another trap.
- Schedule the ion moves of one QEC round of the rotated surface code with the QCCD model of QCCDSim **[1]**, and add up the operation times: one QEC round takes milliseconds, not microseconds.
- Turn that time into decoherence errors (the same formula as 002, with $T_1$ and $T_2$ of seconds), add shuttling errors, and compare LER and logical cycle time (LCT) with the superconducting devices of 002.

# References
- **[1]** Murali, Prakash, Dripto M. Debroy, Kenneth R. Brown, and Margaret Martonosi. "Architecting noisy intermediate-scale trapped ion quantum computers." 2020 ACM/IEEE 47th Annual International Symposium on Computer Architecture (ISCA). IEEE, 2020: 529-542. Code: https://github.com/prakashmurali/QCCDSim
