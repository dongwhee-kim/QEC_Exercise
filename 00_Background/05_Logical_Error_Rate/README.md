# 5. Logical Errors & LER Calculation ($d=3$ Rotated Surface Code)

This section defines a **Logical Error** as a failure to preserve the encoded information after correction and details the step-by-step simulation workflow to calculate the **Logical Error Rate (LER)**.

**I. Physical vs. Logical Error**

Before calculating the error rate, we must distinguish between an error on a device and an error on information.
- **Physical Error**: A microscopic error (e.g., bit-flip or phase-flip) occurring on a single physical qubit. This is a frequent occurrence due to environmental noise and imperfect gates.
- **Logical Error (The Failure Event)**: A chain of physical errors that spans across the lattice, connecting opposite boundaries.
    - **Logical X Error ($X_L$ Error)**: A chain of physical X-errors connecting the **Left $\leftrightarrow$ Right** boundaries. Effect: Flips the Z-basis logical state ($|0\rangle_L \leftrightarrow |1\rangle_L$).
    - **Logical Z Error ($Z_L$ Error)**: A chain of physical Z-errors connecting the **Top $\leftrightarrow$ Bottom** boundaries. Effect: Flips the X-basis logical state ($|+\rangle_L \leftrightarrow |-\rangle_L$).
- **Physical Error Rate ($p$)**: The probability that one physical operation (gate, measurement, reset, or idle step) causes an error. Simulations often use a circuit-level depolarizing noise model with the same $p$ for every operation **[14]**.
- **Logical Error Rate (LER)**: The probability of a logical error. Always state what it is counted per: per QEC round, per logical cycle ($d$ QEC rounds), or per memory experiment.

<p align="center">
  <img src="images/Rotated_Surface_Code.png" alt="Rotated_Surface_Code" width="50%">
</p>

**II. Simulation Setup: The $d=3$ Lattice**

To verify if the Quantum Error Correction was successful, we simulate a **Distance-3 ($d=3$)** Rotated Surface Code.
- **Data Qubits** ($d$): 9 qubits carrying the logical information ($d0 \dots d8$).
- **Z-Stabilizers** (Green Circles): Measure the Z-parity of neighboring data qubits. Detect $X$ errors.
- **X-Stabilizers** (Yellow Circles): Measure the X-parity of neighboring data qubits. Detect $Z$ errors.

In a Rotated Surface Code, the lattice boundaries define the logical operators. For our $d=3$ setup:
- **Logical Z Operator ($Z_L$)**: A chain of $Z$ operators connecting the **Top (Smooth) and Bottom (Smooth)** boundaries. 
    - Path: e.g., $Z(d0) \otimes Z(d3) \otimes Z(d6)$.
- **Logical X Operator ($X_L$)**: A chain of $X$ operators connecting the **Left (Rough) and Right (Rough)** boundaries.
    - Path: e.g., $X(d6) \otimes X(d7) \otimes X(d8)$


**III. Logical Error Rate (LER) Calculation Flow**

We determine the logical error probability by comparing the measured logical parity with the expected value.

**Step 1: Initialization (State Preparation)** 
- Prepare the logical qubit in $|0\rangle_L$ (**Expected Value**).
- Physically, all 9 Data Qubits ($d0 \dots d8$) are initialized to $|0\rangle$.

**Step 2: The QEC Loop (Error Logging)**
- Run $d$ QEC rounds (one logical cycle).
- The Decoder identifies errors and updates the **X-Error Log (Pauli Frame)**.
    - Why X-Log? Since we initialized in $|0\rangle$ (Z-basis), we are protecting against bit-flips (X-errors). We must track X-errors that could form a **Left-Right chain**.

**Step 3: Logical Measurement Computation** To check if the state is still $|0\rangle_L$, we measure the Logical Z Operator ($Z_L$).
- Select Logical Chain: The $Z_L$ operator corresponds to the column $d0 - d3 - d6$ (connecting Top-Bottom).
- Bitwise XOR (Apply Correction): $M_{i}$ = $m_{i}$ $\oplus$ $\text{log}_{i}$
    - Perform a bitwise XOR between the Raw Data Measurement outcome ($m_{i}$) and the Error Log ($\text{log}_{i}$).

- Reduction XOR (Parity Check): $M_{logical}$ = $M_{0}$ $\oplus$ $M_{3}$ $\oplus$ $M_{6}$
    - Compute the final logical measurement bit ($M_{logical}$) by XORing the corrected bits along the chain.

**Step 4: Verification & LER**
- **Verification**:
    - If $M_{logical} == 0$: **Success** (Initial State is $|0\rangle_L$).
    - If $M_{logical} == 1$: **Logical Error (Fail)**.
    - Interpretation: A **Left-Right chain of X-errors** must have crossed our vertical measurement line an odd number of times, flipping the logical parity to $|1\rangle_L$.
- **LER Calculation**: $P_{logical} \approx \frac{\text{Total Failures}}{\text{Total Experiments}}$

**Memory Z and Memory X**
- Steps 1 to 4 describe a **memory-Z** experiment. It catches logical X errors only.
- To catch logical Z errors, a **memory-X** experiment prepares $|+\rangle_L$ (H on every data qubit), reads the data qubits out in the X basis (H before the measurement), tracks Z errors, and checks $X_L$.
- One experiment cannot check both: the stabilizers of the other type start with random outcomes and cannot be read out at the end. Experiments therefore report the LER of both. [01_Basic 004 Surface Code](../../01_Basic/004_Surface_Code/README.md) runs both.

### Q: Why the syndrome remains 0 (undetected) for these error chains, connecting opposite boundaries?

![Error_Chain](images/Error_Chain.png)

A "Logical Error" occurs when a chain of physical errors spans the lattice. These chains are dangerous because they commute with the stabilizers, effectively "tricking" the detection system.

**1. Logical X Error Chain ($X_L$ Error)**
- **Scenario**: A continuous chain of physical X-errors **connects the Left and Right boundaries**.
- **Example Path**: $X(d6) \to X(d7) \to X(d8)$
- **Why Syndrome is 0 (Undetected)**: 
    - Z-Stabilizers (Green) are responsible for detecting X-errors by checking the parity of their neighbors.
    - However, in this chain, every internal Z-stabilizer touches two erroneous qubits (e.g., one stabilizer touches both $d6$ and $d7$, another touches $d7$ and $d8$).
    - Since stabilizers calculate parity ($1 \oplus 1 = 0$), two errors cancel each other out locally.
    - Result: All Z-stabilizers report **Syndrome 0 (No Error, but actual Error)**.
- **Consequence**: The decoder assumes the state is clean, but the logical qubit has been bit-flipped ($|0\rangle_L \to |1\rangle_L$).

**2. Logical Z Error Chain ($Z_L$ Error)**
- **Scenario**: A continuous chain of physical Z-errors **connects the Top and Bottom boundaries**.
- **Example Path**: $Z(d0) \to Z(d3) \to Z(d6)$
- **Why Syndrome is 0 (Undetected)**:
    - X-Stabilizers (Yellow) are responsible for detecting Z-errors.
    - Similar to the case above, any internal X-stabilizer along this path interacts with two errors (entering and leaving the stabilizer's region).
    - The parity check sees an even number of errors ($1 \oplus 1 = 0$).
    - Result: All X-stabilizers report **Syndrome 0 (No Error, but actual Error)**.
- **Consequence**: The decoder detects nothing, but the logical qubit has been phase-flipped ($|+\rangle_L \to |-\rangle_L$).

# References
Numbers follow the full list in the [Background index](../README.md#references).

**[14]** Kim, Dongwhee, Suhas Vittal, and Poulami Das. "DynaMite: Dynamic Measurement Scheduling To Accelerate Fault-Tolerant Quantum Programs." arXiv preprint arXiv:2611.05233 (2026).

---
Previous: [4. Decoding](../04_Decoding/README.md) | [Background index](../README.md) | Next: [6. Toward FTQC](../06_Toward_FTQC/README.md)
