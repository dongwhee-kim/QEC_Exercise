# 2. Stabilizer Basics

Every code in 01_Basic is built from the same few ideas. This chapter collects them and points to the module where you build each one.

## 2.1 Pauli Errors
- **X (bit flip)**: $|0\rangle \leftrightarrow |1\rangle$.
- **Z (phase flip)**: $|1\rangle \to -|1\rangle$, so $|+\rangle \leftrightarrow |-\rangle$.
- **Y** $= iXZ$: a bit flip and a phase flip together.
- **Discretization**: any single-qubit error is a combination of $I, X, Y, Z$. Measuring the parity checks below projects it onto one of them, so a code that corrects X and Z errors on a qubit corrects any error on that qubit.
- **Exercise**: [001 Repetition Code](../../01_Basic/001_Repetition_Code/README.md) corrects X errors; with Hadamard gates added, the same circuit corrects Z errors.

## 2.2 Parity Checks
- **Classical**: a parity check is the XOR of a few bits. The repetition code $000 / 111$ checks $b_0 \oplus b_1$ and $b_1 \oplus b_2$; one flipped bit makes the checks point to it. A classical code is written as a parity-check matrix $H$, one row per check.
- **Quantum**: reading the data qubits would destroy the superposition. Instead, an extra qubit (an **ancilla**) measures the parity of a group of data qubits, e.g. $Z \otimes Z$. The outcome says whether the two qubits agree, never what they are.
    - $a|00\rangle + b|11\rangle$ gives $Z \otimes Z = +1$ for any $a, b$: the check leaves the encoded information alone.

## 2.3 Stabilizers and the Codespace
- A **stabilizer** is a product of Pauli operators $S$ with $S|\psi\rangle = |\psi\rangle$ for every valid (encoded) state $|\psi\rangle$.
- A code on $n$ physical qubits is defined by $n - k$ independent, commuting stabilizer **generators**. The states with $+1$ on every generator form the **codespace**; it holds $k$ logical qubits.
- Measuring a generator gives one **syndrome** bit: 0 for $+1$, 1 for $-1$.
- An error flips the syndrome bit of every generator it **anticommutes** with and leaves the others. For the codes here: an X error flips a Z-type generator if it hits an odd number of that generator's qubits (and a Z error flips an X-type generator the same way).
- **Example** (3-qubit bit-flip code, generators $Z_0 Z_1$ and $Z_1 Z_2$): $X_0 \to$ syndrome 10, $X_1 \to$ 11, $X_2 \to$ 01.

## 2.4 Logical Operators and Code Distance
- A **logical operator** commutes with every stabilizer (the syndrome cannot see it) but is not itself a product of stabilizers: it changes the encoded information. $X_L$ flips $|0\rangle_L \leftrightarrow |1\rangle_L$; $Z_L$ flips $|+\rangle_L \leftrightarrow |-\rangle_L$.
- The **code distance** $d$ is the number of qubits in the smallest logical operator. A code of distance $d$ detects up to $d - 1$ errors and corrects up to $\lfloor (d-1)/2 \rfloor$.
- **Notation** $[[n, k, d]]$: $n$ physical qubits, $k$ logical qubits, distance $d$. Classical codes use single brackets, $[n, k, d]$.

## 2.5 CSS Codes
- In a **CSS code** every generator is all-X or all-Z. Z-type generators detect X errors, X-type generators detect Z errors, and the two are decoded separately.
- The generators form two classical parity-check matrices, $H_X$ and $H_Z$. Every X-type generator must commute with every Z-type generator: $H_X H_Z^T = 0 \pmod 2$.
- The number of logical qubits is $k = n - \text{rank}(H_X) - \text{rank}(H_Z)$ (ranks over GF(2), i.e., with XOR arithmetic).
- **Example**: the Steane code uses the parity-check matrix of the classical $[7, 4, 3]$ Hamming code for both $H_X$ and $H_Z$, so $k = 7 - 3 - 3 = 1$.

## 2.6 Measuring a Stabilizer
- **Z-type** (e.g., $Z \otimes Z \otimes Z \otimes Z$): ancilla in $|0\rangle$, a CNOT from each data qubit (control) to the ancilla (target), measure the ancilla.
- **X-type** (e.g., $X \otimes X \otimes X \otimes X$): ancilla in $|0\rangle$, H, a CNOT from the ancilla (control) to each data qubit (target), H, measure the ancilla.
- Both circuits are drawn in [3. QEC Round](../03_QEC_Round/README.md).

## Codes in 01_Basic
| Module | Code | $n$ | $k$ | $d$ | Generators (X-type + Z-type) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| [001](../../01_Basic/001_Repetition_Code/README.md) | Repetition (bit flip) | 3 | 1 | 3 against X errors (1 against Z errors) | 0 + 2 |
| [002](../../01_Basic/002_Shor_Code/README.md) | Shor | 9 | 1 | 3 | 2 + 6 |
| [003](../../01_Basic/003_Steane_Code/README.md) | Steane | 7 | 1 | 3 | 3 + 3 |
| [004](../../01_Basic/004_Surface_Code/README.md) | Regular surface code | 13 | 1 | 3 | 6 + 6 |
| [005](../../01_Basic/005_Surface_Code_Stim/README.md) | Rotated surface code | 9 | 1 | 3 | 4 + 4 |
| [007](../../01_Basic/007_QLDPC_Code/README.md) | Bivariate bicycle (BB) | 144 | 12 | 12 | 72 + 72 (rank 66 + 66) |

## Check Yourself
<details>
<summary>Q1. In the 3-qubit bit-flip code, why is a Z error on one qubit a problem?</summary>

$Z_0$ commutes with $Z_0 Z_1$ and $Z_1 Z_2$, so the syndrome stays 00. It also turns $a|000\rangle + b|111\rangle$ into $a|000\rangle - b|111\rangle$: it is a logical operator of weight 1. Against Z errors the distance is 1.
</details>

<details>
<summary>Q2. In 004, why is $Z(d2)\,Z(d7)\,Z(d12)$ a logical operator?</summary>

It overlaps every X-type generator on an even number of qubits ($c_x[2]$ on $d2, d7$; $c_x[5]$ on $d7, d12$; none on the others), so it commutes with all of them, and it commutes with every Z-type generator. It is not a product of the Z-type generators, so it changes the encoded state. Its weight is 3 = $d$.
</details>

<details>
<summary>Q3. Why must $H_X H_Z^T = 0 \pmod 2$?</summary>

Entry $(i, j)$ counts, mod 2, the qubits shared by X-type generator $i$ and Z-type generator $j$. An odd count means the two generators anticommute, and then they cannot both have $+1$ on the same state.
</details>

---
Previous: [1. Why QEC](../01_Why_QEC/README.md) | [Background index](../README.md) | Next: [3. QEC Round](../03_QEC_Round/README.md)
