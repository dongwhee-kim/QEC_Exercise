# Quantum Error Correction (QEC) Exercise (Will continue to update)

# This project is licensed under the terms of the MIT

## Author

**Dongwhee Kim**
- [```Google Scholar```](https://scholar.google.com/citations?user=8xzqA8YAAAAJ&hl=ko&oi=ao)
- [```ORCiD```](https://orcid.org/0009-0007-1673-1931?fbclid=PAAabkpwNHesKweJ6F2eGZDnFa2sch2211hf6ZY825YKuli5V7lcN7VIfT0CA)
- [```LinkedIn```](https://www.linkedin.com/in/dongwhee-kim-5753a8290)

I would like to express my gratitude to the people at [```ACES (Architectures for Emerging Systems) research group```](https://www.poulamidas.com/)

This will greatly aid your studies on Quantum Error Correction Codes

## How to Use This Repository
1. Read [00_Background](00_Background/README.md). Its chapter table shows which chapter each exercise needs.
2. Work through [01_Basic](01_Basic) in order. Each module README gives the objective, an overview figure, and the steps.
3. Complete the code in the sections marked **Fill the code**, then run `python main.py` inside the module folder.
4. Compare your output with the **Answer** section of the module README. If it differs, compare your code with the `solution/` folder.

By hand first, tool second: in 004 you build the surface code yourself (syndrome extraction circuit and matching decoder), and in 005 you build it again with Stim and PyMatching, so you can see what each tool does for you.

## Curriculum Map
```mermaid
flowchart TB
    subgraph BG["00_Background"]
        direction LR
        B1["1 Why QEC"] --> B2["2 Stabilizer Basics"] --> B3["3 QEC Cycle"] --> B4["4 Decoding"] --> B5["5 Logical Error Rate"] --> B6["6 Toward FTQC"]
    end
    subgraph BASIC["01_Basic: build each code yourself"]
        direction LR
        M1["001 Repetition Code"] --> M2["002 Shor Code"] --> M3["003 Steane Code"] --> M4["004 Surface Code<br/>(by hand, Qiskit)"] --> M5["005 Surface Code Stim<br/>(same code, Stim)"] --> M7["007 QLDPC Code"]
        M3 -.-> M6["006 Color Code"]
        M5 -.-> M6
    end
    subgraph APP["02_Application"]
        direction LR
        A1["001 Stim Tutorial"] --> A2["002 Stim Structure"] --> A3["003 Stim Manual<br/>Error Injection"]
        A4["004 Lattice Surgery"] --> A5["005 Compilation"]
    end
    BG --> BASIC --> APP
    classDef ready stroke-width:3px
    classDef wip stroke-dasharray:5 5
    class M1,M2,M3,M4 ready
    class M5,M6,M7,A1,A2,A3,A4,A5 wip
```
Solid boxes are ready exercises. Dashed boxes are being rebuilt into the exercise format or are planned.

## Modules
✅ ready (Fill the code, `solution/`, Answer) · 🔧 being rebuilt into that format · 🆕 planned

### 01_Basic
| | Module | What you build | Tool | Answer to reproduce | Classical twin ([ECC-exercise](https://github.com/dongwhee-kim/ECC-exercise)) |
| :---: | :--- | :--- | :--- | :--- | :--- |
| ✅ | [001 Repetition Code](01_Basic/001_Repetition_Code/README.md) | Encoding, one bit-flip or phase-flip error, majority-vote correction | Qiskit | NE ≈ 250, CE ≈ 750, UE 0 | (3, 1) repetition code |
| ✅ | [002 Shor Code](01_Basic/002_Shor_Code/README.md) | Concatenated encoding; bit-flip correction inside each block, then phase-flip correction across blocks | Qiskit | NE ≈ 100, CE ≈ 900, UE 0 | Two levels of protection, as in [DDR5 on-die + rank-level ECC](https://github.com/dongwhee-kim/ECC-exercise/tree/main/02_Application/02_DDR5_ODECC_RLECC) |
| ✅ | [003 Steane Code](01_Basic/003_Steane_Code/README.md) | X and Z checks taken from the Hamming code | Qiskit | NE ≈ 143, CE ≈ 857, UE 0 | [[7, 4, 3] Hamming code](https://github.com/dongwhee-kim/ECC-exercise/tree/main/01_Basic/01_7_4_Hamming_code) |
| ✅ | [004 Surface Code](01_Basic/004_Surface_Code/README.md) | Stabilizer circuits, repeated syndrome rounds, decoding graph, minimum-weight matching | Qiskit, NetworkX | Single error: NE 9, CE 91, UE 0. LER at p = 0.01: 0.0090 (memory Z), 0.0097 (memory X) | [Parity-check matrix H](https://github.com/dongwhee-kim/ECC-exercise/tree/main/01_Basic/04_G_H_Matrix_transformation) |
| 🔧 | [005 Surface Code Stim](01_Basic/005_Surface_Code_Stim/README.md) | The rotated surface code in Stim; LER vs. physical error rate for several distances (threshold) | Stim, PyMatching, sinter | Threshold plot | |
| 🆕 | [006 Color Code](01_Basic/006_Color_Code/README.md) | Planned | | | |
| 🔧 | [007 QLDPC Code](01_Basic/007_QLDPC_Code/README.md) | Being rewritten: the [[144, 12, 12]] bivariate bicycle code built from its two polynomials | Stim, BP-OSD | | [CRC code](https://github.com/dongwhee-kim/ECC-exercise/tree/main/01_Basic/05_CRC_code) (a cyclic shift is a circulant matrix) |

Until 005 is rebuilt, read 02_Application 001 and 002 for the Stim basics before 005.

### 02_Application
| | Module | What it is |
| :---: | :--- | :--- |
| 🔧 | [001 Stim Tutorial](02_Application/001_Stim_Tutorial/README.md) | Stim's getting-started notebook as a script |
| 🔧 | [002 Stim Structure](02_Application/002_Stim_Structure/README.md) | How a Stim surface code circuit is laid out: qubit coordinates, CNOT order, detectors |
| 🔧 | [003 Stim Manual Error Injection](02_Application/003_Stim_Manual_Error_Injection/README.md) | Errors added to a Stim circuit by hand, one operation at a time |
| 🔧 | [004 Lattice Surgery](02_Application/004_Lattice_Surgery/README.md) | Reading notes: Pauli-based computation, lattice surgery, magic state distillation |
| 🔧 | [005 Compilation](02_Application/005_Compilation/README.md) | Reading notes: the compilation pipeline (circuit, mapping, scheduling) |

## Additional Resource - [Classical Error Correction Codes Exercise and Simulator](https://github.com/dongwhee-kim/ECC-exercise)

Study the basics and applications of **Classical Error Correction Codes** (Hamming, Cyclic Redundancy Check, Reed-Solomon) with these **exercises** and **simulators** to help you build a strong foundation

## Environmental Setup (Conda Recommended)
```bash
$ conda create --name [conda name]
$ (Every time) conda activate [conda name]
$ conda install pip
$ python environmental_setup.py
```
The 004 Answer was reproduced with Python 3.12.12, numpy 1.26.4, qiskit 2.3.0, qiskit-aer 0.17.2, and networkx 3.6.1.
