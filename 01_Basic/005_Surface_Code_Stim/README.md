# Rotated Surface Code

# Objective
- Understand the **Rotated Surface Code [1, 2]**, which requires **fewer physical qubits** compared to the standard surface code
- Use **Google's Stim framework [3]** to generate stabilizer circuits, here Quantum Error Correction (QEC) circuits, and to sample their errors efficiently.
- Perform **Monte-Carlo Simulation**: Analyze the **threshold** by plotting the **Logical Error Rate (LER)** against the **Physical Error Rate (p)** for various **code distance (d)**.

# Steps (this module is being rebuilt)
1. [01 Stim Tutorial](01_Stim_Tutorial/README.md): Stim basics.
2. [02 Stim Structure](02_Stim_Structure/README.md): how a Stim surface code circuit is laid out (qubit coordinates, CNOT order, detectors).
3. `main.py` (this folder): LER vs. physical error rate and the threshold.

# Rotated Surface Code Parameters
![Rotated_Surface_Code_Parameters](images/Rotated_Surface_Code_Parameters.png)

# Overview
1) Regular to Rotated Surface Code Transformation
![Regular_Rotated_Surface_Code](images/Regular_Rotated_Surface_Code.png)
2) Rotated Surface Code Layout
<img src="images/Rotated_Surface_Code.png" alt="Rotated_Surface_Code" width="50%">

# Configuration
- **QEC Code**: Rotated Surface Code (Memory Z)
- **Decoder**: PyMatching (MWPM) **[4]**
- **Shots**: $10^6$
- **Code Distance (d)**: 3, 5, 7, 9
- **QEC Rounds**: $d$ (one logical cycle)
- **Physical Error Rate (p)**: $10^{-4}$ to $10^{-2}$, the same $p$ everywhere (circuit-level noise: depolarizing after each Clifford gate and on the data qubits before each QEC round, a bit flip after each reset and before each measurement)

# To do
- Implement the code.

# Getting Started
- $ python main.py

# Answer (surface_code_threshold.png)

# References
- **[1]** Bombín, Héctor, and Miguel A. Martin-Delgado. "Optimal resources for topological two-dimensional stabilizer codes: Comparative study." Physical Review A—Atomic, Molecular, and Optical Physics 76.1 (2007): 012305.
- **[2]** Horsman, Dominic, et al. "Surface code quantum computing by lattice surgery." New Journal of Physics 14.12 (2012): 123011.
- **[3]** Gidney, Craig. "Stim: a fast stabilizer circuit simulator." Quantum 5 (2021): 497.
- **[4]** Higgott, Oscar, and Craig Gidney. "Sparse blossom: correcting a million errors per core second with minimum-weight matching." Quantum 9 (2025): 1600.