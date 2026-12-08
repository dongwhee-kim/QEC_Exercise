# Regular Surface Code

# Objective
- Understand the Regular Surface Code **[1]**, a topological error correction code that uses a two-dimensional lattice of qubits to encode logical qubits.
- Understand the **Minimum Weight Perfect Matching (MWPM)** **[2]** decoding method (approach to graph pairing).
- When you actually use Surface Code later, you can use [PyMatching](https://github.com/oscarhiggott/PyMatching) **[3]**.

# Prerequisite
- Read the foundational paper for the Regular Surface Code **[1]**.

# Terminology
- Error threshold: Maximum tolerable error rate for successful error correction
- Encoding rate: Ratio of logical qubits to physical qubits
- Decoding complexity: Computational resources required for decoding and error correction

# Regular Surface Code Parameters
![Regular_Surface_Code_Parameters](images/Regular_Surface_Code_Parameters.png)

# Configuration
- Code distance (d): 3
- Num of syndrome extraction rounds: 3
- Memory experiments: memory Z and memory X (both are run for every trial)
- Monte-Carlo trials: 10,000 (single error test), 10,000 per memory experiment (LER test)
    - **Single error test** (is the decoder correct?): every trial injects exactly one error at a random place. A d = 3 code corrects any single error, so UE must be 0: a UE means a bug, and the injected error tells you where. The 10,000 trials inject every one of the 171 distinct single errors (117 data errors, 54 measurement errors) at least once.
    - **LER test** (how often does it fail?): random errors on every qubit in every round. Two or more errors can defeat even a correct decoder, so some trials fail, and the failure rate is the LER. 10,000 trials give about 100 failures per experiment, so the statistical uncertainty of the LER is about 10%.

# Error Model
![Error_Model](images/Error_Model.png)
- The single error test uses the rates above (they set the decoder weights).
- The LER test raises every error rate to 0.01. At the rates above a d = 3 logical error happens only about once per 8,000 trials, too rare to count in a short run.

# Overview
1) Regular Surface Code Layout - Data Qubit (White), X-ancilla Qubit (Yellow), Z-ancilla Qubit(Green)
<img src="images/Regular_Surface_Code.png" alt="Regular_Surface_Code" width="50%">

2) Z/X Stabilizer Circuits
![Z_X_Stabilizer_Circuit](images/Z_X_Stabilizer_Circuit.png)

3) Z Decoding Graph (with Weight)
![Z_Decoding_Graph](images/Z_Decoding_Graph.png)
- Layers: one per QEC round, plus a **final layer** computed from the data readout (the Z-stabilizer parities of the measured data qubits). A node is (layer, ancilla).
- Spatial edge (same layer, weight $-\ln p_{data}$): a data qubit error. Every round layer also has **boundary edges** to one boundary node.
- Temporal edge (same ancilla, consecutive layers, weight $-\ln p_{meas}$): a measurement error.
- The final layer has only temporal edges: in this error model no data error happens between the last round and the readout.
- The X decoding graph has the same shape, built from the X-ancillas.

4) Two Memory Experiments
- A memory experiment keeps one logical state for several rounds and then reads it out. One experiment checks only one logical operator:
    - **Memory Z**: start in $|0\rangle_L$ (all data qubits $|0\rangle$), read out in the Z basis. The Z stabilizers and $Z_L = Z(d2) Z(d7) Z(d12)$ catch logical X errors.
    - **Memory X**: start in $|+\rangle_L$ (H on every data qubit), read out in the X basis (H before the measurement). The X stabilizers and $X_L = X(d0) X(d1) X(d2)$ catch logical Z errors.
- Why not both in one run? In memory Z the X stabilizers start with random outcomes, and a Z-basis readout cannot give their final values. A Z error near the boundary then looks exactly like a measurement error of an X-ancilla in the first or last round. Hardware experiments therefore run both and report the LER of each.
- `main.py` runs both for every trial. A trial fails (UE) if either experiment fails.

# Steps
| Step | File | Fill the code |
| :--- | :--- | :--- |
| 1. Encoding (state preparation) | `generate_circuit.py` | Prepare $\vert 0\rangle_L$ (memory Z) or $\vert +\rangle_L$ (memory X) |
| 2. Error injection | `error_injection.py` | (Given) one error, or random errors before every round; measurement errors flip recorded bits after the run |
| 3. Error detection (syndrome extraction) | `syndrome_extraction.py` | CNOTs of the X-stabilizer circuit |
| 4. Logical measurement | `result_report.py` | Read out the data qubits in the memory basis |
| 5. Decoding and correction | `error_correction.py` | Decoding graph, detection events, MWPM, correction, logical check |

# To do
- Complete the code in the sections marked **Fill the code**.

# Getting Started
- $ python main.py > result.txt (about 7 minutes)

# Answer (result.txt)
1) Syndrome Check (one known error, rows list ancillas 0 to 5)
- Memory-Z, X error on d[4] before round 1 -> sz per round: 000000, 010100, 010100
- Memory-X, Z error on d[4] before round 1 -> sx per round: 000000, 011000, 011000

2) Single Error Test (10,000 trials)
- NE: 1081
- CE: 8919
- UE: 0

3) Logical Error Rate (LER) Test (10,000 trials per memory experiment, every error rate 0.01)
- LER_Z: 0.0094 (94 / 10000)
- LER_X: 0.0094 (94 / 10000)
- Average: 0.0094

`main.py` fixes the random seed, so the solution prints exactly these numbers. Parts 1) and 2) must match exactly. The LER may differ a little if your decoder picks a different matching when two matchings have the same total weight. For reference, the same circuit and error model in Stim, decoded with PyMatching, gives an LER of about 0.011 per experiment (you will build this in 005).

If the result differs from the above, please modify the code accordingly.

# Hint
- Compare the Z and X Stabilizer Circuits: the CNOT control and target are swapped. If every row of the memory-X syndrome check is 000000, check the CNOT direction.
- A measurement can only be made in the Z basis. To read out (or prepare) in the X basis, apply H first.
- Detection events (defects): layer 0 compares round 0 with the known start value 0, layer r compares round r with round r-1, and the final layer compares the data readout with the last round.
- An odd number of defects is paired with the boundary node.
- If two matched paths use the same edge, the two corrections on that data qubit cancel each other.

# Additional Information
- Surface Code has a high error correction threshold and is considered one of the most promising techniques for large-scale, fault-tolerant quantum computing.
- Structure of Surface Code: Family of quantum error correction codes defined on a 2D lattice of qubits with local interactions that encodes logical qubits using a larger number of physical qubits.
- Advantages of Surface Code
 1) **High Error Threshold**: It can tolerate physical qubit error rates up to approximately 1%. This high threshold is crucial, as it makes the code viable for implementation on today's noisy intermediate-scale quantum (NISQ) devices.
 2) **Local Stabilizer Measurements**: Error detection only requires nearest-neighbor interactions between qubits on the 2D lattice. This simplifies the hardware connectivity requirements.
 3) **Scalability**: The code's 2D grid structure allows itself to increase the size of the lattice, making it a clear path toward large-scale, fault-tolerant quantum computing (FTQC).
- The key difference is that the Steane code is a **block code**, where all 7 qubits are treated as a single, static block, and its whole $[[7, 1, 3]]$ circuit fits on one diagram.
- The surface code is a **topological code**. Its circuit is defined by its 2D grid layout and, most importantly, it's not a single "encode-detect-decode" circuit. Instead, it's a repeating cycle of measurements.
- The surface code is used by the [Azure Quantum Resource Estimator](https://learn.microsoft.com/en-us/azure/quantum/overview-resources-estimator#quantum-error-correction-schemes).
- Types of decoders
 1) Accuracy: MWPM (Low) < Two-pass matching < Belief-matching < Tensor network decoding
 2) Latency: MWPM (Fast) < Two-pass matching < Belief-matching < Tensor network decoding

# References
- **[1]** Fowler, Austin G., et al. "Surface codes: Towards practical large-scale quantum computation." Physical Review A—Atomic, Molecular, and Optical Physics 86.3 (2012): 032324.
- **[2]** Edmonds, Jack. "Paths, trees, and flowers." Canadian Journal of mathematics 17 (1965): 449-467.
- **[3]** Higgott, Oscar, and Craig Gidney. "Sparse blossom: correcting a million errors per core second with minimum-weight matching." Quantum 9 (2025): 1600.
