"""
Stage 2 (Part 2). The noise-free memory-Z circuit of a BB code, with the syndrome extraction circuit of [1].

Qubits: n data qubits (0 .. n/2-1 "left", n/2 .. n-1 "right"), then n/2 X-check ancillae, then n/2 Z-check ancillae:
2n qubits in total. Check i of H_X = [A | B] touches 3 left data qubits through A1, A2, A3 and 3 right data qubits
through B1, B2, B3. Check i of H_Z = [B^T | A^T] touches 3 left data qubits through B1, B2, B3 (column i of each)
and 3 right data qubits through A1, A2, A3 (column i of each).

One QEC round (what [1] calls a syndrome cycle) has 8 layers (Supplementary Table 5 of [1]; its "rounds" 1-8):
  layer 1  : reset X checks to |+> (RX);            Z checks: CNOT through A1
  layers 2-6: X checks: CNOT through A2 B2 B1 B3 A1;  Z checks: CNOT through A3 B1 B2 B3 A2
  layer 7  : X checks: CNOT through A3;             measure Z checks (M)
  layer 8  : measure X checks (MX);                 reset Z checks to |0> (R)
An X check is always the control of its CNOT (it copies X parity), a Z check always the target (it collects Z
parity). Only 7 CNOT layers measure all 6 + 6 terms because X and Z checks share layers 2-6.
The memory experiment: reset data and Z checks to |0>, d QEC rounds, measure every data qubit (memory Z).
"""
import sys

import numpy as np
import stim

import bb_code

# Term used by each layer: [1]'s schedule (layer number -> term); layers not listed: no CNOT for that check type.
X_SCHEDULE = {2: "A2", 3: "B2", 4: "B1", 5: "B3", 6: "A1", 7: "A3"}
Z_SCHEDULE = {1: "A1", 2: "A3", 3: "B1", 4: "B2", 5: "B3", 6: "A2"}


def _require_filled(block, scope, *names):
    missing = [name for name in names if name not in scope]
    if missing:
        sys.exit(f"\n[Fill the code] bb_circuit.py, block {block} is not complete yet: set {', '.join(missing)}.\n"
                 "Complete the 'Fill the code' blocks (see Steps in README.md), then run main.py again.")


def neighbour(t, check_type, i, term):
    """Index (0 .. n-1) of the data qubit that check i of type "X" or "Z" touches through one term.
    t: {"A1": matrix, ...} from bb_code.terms(); each term matrix has a single 1 in every row and every column."""
    half = t["A1"].shape[0]  # n/2 = lm
    # ======== Fill the code (5) ========
    # X check i (row i of [A | B]): through an A term, the left data qubit j where t[term][i, j] = 1;
    #                               through a B term, the right data qubit half + j where t[term][i, j] = 1.
    # Z check i (row i of [B^T | A^T]): row i of B^T is column i of B, so use t[term][:, i]:
    #                               through a B term, the left data qubit j where t[term][j, i] = 1;
    #                               through an A term, the right data qubit half + j where t[term][j, i] = 1.
    # Set `qubit` (a Python int). np.flatnonzero(vector)[0] gives the position of the single 1 of a vector.
    if check_type == "X":
        j = int(np.flatnonzero(t[term][i, :])[0])
        qubit = j if term[0] == "A" else half + j
    else:
        j = int(np.flatnonzero(t[term][:, i])[0])
        qubit = j if term[0] == "B" else half + j
    # ======== End of Fill the code (5) ========
    _require_filled("(5)", locals(), "qubit")
    return qubit


def memory_z_circuit(code, rounds):
    """(Given) Noise-free memory-Z circuit with `rounds` QEC rounds; one TICK closes every layer.
    Detectors: Z checks only (memory Z). Round 1: each Z-check outcome alone (data start in |0...0>, so every Z
    check is +1); later rounds: the outcome XOR the same check's outcome one round earlier; at the end: the parity
    of the measured data qubits of each Z check XOR its last outcome. Observables: the k logical Z operators."""
    h_x, h_z = bb_code.check_matrices(code)
    t = bb_code.terms(code)
    half = h_x.shape[0]
    n = 2 * half
    data = list(range(n))
    x_checks = list(range(n, n + half))
    z_checks = list(range(n + half, 2 * n))

    c = stim.Circuit()
    c.append("R", data + z_checks)
    c.append("TICK")
    for r in range(rounds):
        for layer in range(1, 9):
            if layer == 1:
                c.append("RX", x_checks)
            if layer in Z_SCHEDULE:
                term = Z_SCHEDULE[layer]
                c.append("CX", [q for i in range(half) for q in (neighbour(t, "Z", i, term), z_checks[i])])
            if layer in X_SCHEDULE:
                term = X_SCHEDULE[layer]
                c.append("CX", [q for i in range(half) for q in (x_checks[i], neighbour(t, "X", i, term))])
            if layer == 7:
                c.append("M", z_checks)
                for i in range(half):
                    now = stim.target_rec(-half + i)
                    # The same check one round earlier: 3 blocks of `half` records back (this round's Z block,
                    # the previous round's X block, the previous round's Z block).
                    c.append("DETECTOR", [now] if r == 0 else [now, stim.target_rec(-3 * half + i)])
            if layer == 8:
                c.append("MX", x_checks)
                c.append("R", z_checks)
            c.append("TICK")
    c.append("M", data)
    # Records now end with: last Z-check block (half), last X-check block (half), data (n).
    for i in range(half):
        c.append("DETECTOR", [stim.target_rec(-n + int(q)) for q in np.flatnonzero(h_z[i])]
                 + [stim.target_rec(-n - 2 * half + i)])
    for j, row in enumerate(bb_code.logical_z(h_x, h_z)):
        c.append("OBSERVABLE_INCLUDE", [stim.target_rec(-n + int(q)) for q in np.flatnonzero(row)], j)
    return c
