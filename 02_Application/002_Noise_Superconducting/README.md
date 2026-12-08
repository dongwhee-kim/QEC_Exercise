# Noise Model: Superconducting Qubits

Status: 🆕 planned. It builds on [001 Circuit-Level Noise](../001_Circuit_Level_Noise/README.md).

# Objective
- Build the noise of a superconducting device from its own numbers: operation times, $T_1$, $T_2$, and the length of one QEC round.
- Turn the idle time of each qubit into decoherence errors with the Pauli twirling approximation **[2]**, and add them to model B of 001 (with the dynamical decoupling pulses of the IBM devices).
- Compare Google Sycamore, Google Willow, IBM Miami and IBM Berlin **[1]**: logical error rate (LER) per logical cycle and logical cycle time (LCT) of the rotated surface code.

# References
- **[1]** Kim, Dongwhee, Suhas Vittal, and Poulami Das. "DynaMite: Dynamic Measurement Scheduling To Accelerate Fault-Tolerant Quantum Programs." arXiv preprint arXiv:2611.05233 (2026).
- **[2]** Tomita, Yu, and Krysta M. Svore. "Low-distance surface codes under realistic quantum noise." Physical Review A 90.6 (2014): 062320.
