# 3. QEC Cycle

## 3.1 QEC Overview & Time Constraints

![QEC_Overview](images/QEC_Overview.png)

![Z_X_Stabilizer_Circuit](images/Z_X_Stabilizer_Circuit.png)

### FTQCs 'periodically (Steps ❶  $\rightarrow$ ❽)' extract information about errors and corrects them in real-time

In superconducting systems, Quantum Error Correction (QEC) relies on parity qubits to periodically extract information from data qubits via Z- or X-type stabilizer circuits (Surface Code has **degree-4**, four data qubits mapped to one parity qubit). This process, known as **syndrome extraction**, projects continuous errors into discrete Pauli errors. These cycles repeat from initialization until the data qubits are measured (called logical measurement), with each iteration termed a QEC cycle (or round). And the measurement outcome of the parity qubits is called a **syndrome**.

However, maintaining this loop is a strict race against time. On the existing device technology (Google Sycamore), the syndrome extraction circuit completes in approximately **1 µs** **[1, 2]** (**[13] completes in 1.1us**). This imposes a hard time constraint: if the decoding software cannot keep up with the data generation rate (throughput), the backlog grows indefinitely, causing buffer overflow. Consequently, designing accurate, real-time decoders is a critical area of research.

**Why 'd' rounds? To tolerate errors during syndrome extraction**

**Note: Current Software-based MWPM decoding latency exceeds 1 µs. In fact, Google's paper reported an average decoding latency of 63 µs at distance-5, sustained for up to a million cycles using software-based parallel processing [9].**

#### Summary: Cycle Definitions & Hardware Mapping
- **Stabilizer Circuit Execution (Steps ❶  $\rightarrow$ ❻)**: Physically executing gates and measurements.
- **QEC Cycle / Round (Physical Loop) (Steps ❶  $\rightarrow$ ❻)**: The hardware loop that repeats every cycle.
- **Round Budget (Steps ❶ $\to$ ❼): ≈ 1 µs**: Steps ❶ to ❻ repeat every round, and Step ❼ streams the round's syndrome to the decoder. The decoder must process syndromes at least as fast as they arrive (**throughput**), or a backlog grows. Its **latency** matters only when the next operation waits for a correction: Step ❽ occurs only at round 'd' or when strictly necessary (e.g., executing T-gates). See [4. Decoding](../04_Decoding/README.md).

**Detailed Description: The ≈ 1 µs QEC Round and Its Feedback Path**

**I. Control Path (Downlink): Executing the circuit instructions. (Time: Part of the cycle schedule)**
- Step ❶. Pulse Generation (Digital): The Control Processor (FPGA) triggers the cycle by generating digital waveforms for stabilizer gates and readout pulses.
- Step ❷. D/A Conversion: DACs convert these digital streams into analog baseband signals with high precision.
- Step ❸. RF Conditioning (Analog): Signals are upconverted to microwave frequencies and sent to the Qubits.

**II. Readout Path (Uplink): Extracting error information. (Time Budget: ~300 ns – 500 ns [7])**
- Step ❹. Readout Acquisition: The microwave signals interact with the qubits and resonators. The reflected signals, carrying the state information, travel back up the amplification chain.
- Step ❺. A/D Conversion: ADCs digitize the incoming RF signals for processing.
- Step ❻. State Discrimination (Syndrome Extraction): The FPGA performs real-time demodulation and integration on the raw data. **Outcome**: It determines the qubit states (0 or 1) and generates the syndrome.

**III. Feedback Path (Logical Layer): Calculating and applying corrections. This step occurs in parallel or is deferred**
- Step ❼. Syndrome Transmission (Every Round): The extracted syndrome bits (e.g., 01...10) are **transmitted immediately** from the FPGA to the Host (Decoder) via a low-latency interface (e.g., PCIe) **every round**.
- Step ❽. Correction (Pauli Frame Update) (Virtual/Deferred): The Decoder calculates error locations. Instead of sending physical correction commands every round (which causes latency), the Decoder **internally updates the Pauli Frame** (software tracking). **[4, 5]**. 
    - **Correction Data Format**: The error state for **each data qubit** is maintained as a **2-bit code**: 00 (No Error), 01 (X Error), 10 (Z Error), or 11 (Y Error).
    - **Deferred Transmission**: Crucially, this correction data is **NOT transmitted to the FPGA every round**. It accumulates in the software Pauli Frame and is sent only when strictly necessary—before executing non-Clifford gates (e.g., T-gates).

## 3.2 Decoding Architecture: Pauli Tracking [3-5] & Time Axis

![Pauli_Tracking](images/Pauli_Tracking.png)

To keep each round at about **1 µs**, we avoid applying physical correction pulses (e.g., applying a physical $X$ gate) inside the loop. Instead, we utilize **Pauli Tracking** and accumulate error information over time.

**I.Virtual Correction (Zero Latency)**
- **Concept**: Instead of physically "fixing" the qubit state with a microwave pulse, the Control Processor (FPGA) updates a classical software reference frame.
- **Mechanism**: If the Decoder identifies an error (e.g., "X-error on Data Qubit $d1$"), the system merely records this in the **Pauli Frame**.
- **Benefit**: The QEC cycle proceeds immediately without the delay of pulse modulation.

**II. The Time Axis: Waiting for $d$ Rounds**

Single-shot measurements are unreliable due to physical measurement errors. Therefore, we do not make a final decision based on a single cycle. We make a final decision based on a single **logical cycle**.
- **Logical cycle**: The fundamental unit of time required to reliably execute a single logical operation (e.g., a logical gate or measurement), which typically spans 'd' rounds of syndrome extraction.
- **Accumulation**: We repeat the QEC cycle for $d$ rounds (where $d$ is the code distance of Surface Code).
- **Spacetime Volume**: The Host/Decoder collects the syndrome history over these $d$ rounds, creating a 3D spacetime decoding graph ($2D$ space $+ 1D$ time). **$m = (d - 1)$ rounds are required to match the code's error correction capability [8].**
    - **Space-like Event**: Data qubit errors
    - **Time-like Event**: Measurement errors in syndrome extraction
    - **Space-Time-like Event**: Gate errors in syndrome extraction
- **Delayed Correction**: The Decoder solves the matching problem (MWPM) utilizing **(X/Z) decoding graph** across this entire window to identify the most probable error chain.
- **Application: Delayed Correction Strategy**
    - **Rounds $1 \dots (d-1)$ (Accumulation)**: The syndrome data is streamed to the Host (Step ❼) every round. The Decoder identifies errors and updates the **Pauli Frame** in software. **Crucially, Step ❽ (Physical Feedback) does NOT occur during these rounds.** No physical corrections are applied to the qubits, and the FPGA proceeds to the next round immediately. 
    - **Round $d$ (Accumulation (Pauli-Tracking) 'or' Real Correction on Physical Data Qubits before Executing non-Clifford Gates (e.g., T-gates))**: Upon the final measurement of the data qubits, the **accumulated Pauli Frame** is applied to the raw measurement results. **Only at this stage is Step ❽ effectively realized**-physical corrections are applied to the data qubits only before executing non-Clifford gates.

![Pauli_Tracking_Timeline](images/Pauli_Tracking_Timeline.png)

- **Summary**: While syndrome data is sent to the Host every round (Step ❼) to build the full spacetime syndrome history, the Decoder determines the final correction (Step ❽) only after accumulating $d$ rounds of data. **Final correction has two cases (Pauli Tracking (Clifford Gates) 'or' Real Correction on Physical Data Qubits (before non-Clifford Gates))**

**Exercise**: [01_Basic 004 Surface Code](../../01_Basic/004_Surface_Code/README.md) builds this loop by hand: stabilizer circuits, 3 rounds, a space-time decoding graph, and MWPM.

# References
Numbers follow the full list in the [Background index](../README.md#references).

**[1]** Google Quantum AI. 2021. Exponential suppression of bit or phase errors with cyclic error correction. Nature 595, 7867 (2021), 383. https://doi.org/10.1038/s41586-021-03588-y

**[2]** Google Quantum AI. Accessed: June 19, 2021. Quantum Computer Datasheet. https://quantumai.google/hardware/datasheet/weber.pdf.

**[3]** Paler, Alexandru, et al. "Software-based pauli tracking in fault-tolerant quantum circuits." 2014 Design, Automation & Test in Europe Conference & Exhibition (DATE). IEEE, 2014.

**[4]** Chamberland, Christopher, Pavithran Iyer, and David Poulin. "Fault-tolerant quantum computing in the Pauli or Clifford frame with slow error diagnostics." Quantum 2 (2018): 43.

**[5]** Knill, Emanuel. "Quantum computing with realistically noisy devices." Nature 434.7029 (2005): 39-44.

**[7]** "Suppressing quantum errors by scaling a surface code logical qubit." Nature 614, no. 7949 (2023): 676-681.

**[8]** Stephens, Ashley M. "Fault-tolerant thresholds for quantum error correction with the surface code." Physical Review A 89.2 (2014): 022321.

**[9]** "Quantum error correction below the surface code threshold." Nature 638, no. 8052 (2025): 920-926.

**[13]** Google Quantum AI, “Willow Spec Sheet,” Dec. 9, 2024. [Online]. Available: https://quantumai.google/static/site-assets/downloads/willow-spec-sheet.pdf.

---
Previous: [2. Stabilizer Basics](../02_Stabilizer_Basics/README.md) | [Background index](../README.md) | Next: [4. Decoding](../04_Decoding/README.md)
