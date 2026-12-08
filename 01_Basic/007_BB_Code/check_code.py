"""
Stage 5. Check your Fill the code blocks against solution/ (exact), one block at a time, with a hint for each.

Part 1: (1) shift matrices, (2) term matrices, (3) H_X and H_Z of the five codes, (4) GF(2) rank on random
        matrices; then k of the five codes against [1].
Part 2: (5) the noise-free circuit of [[72,12,6]] (instruction by instruction); (6) and (7) the detector error
        model (DEM) of the noisy BB circuit and of the noisy surface code circuit (every mechanism and its
        probability, relative tolerance 1e-9); (8) count_logical_errors on hand-made arrays.
"""
import importlib.util
import pathlib

import numpy as np

import bb_circuit
import bb_code
import decode
import noise
import surface_code

HERE = pathlib.Path(__file__).resolve().parent


def solution_module(name):
    """solution/<name>.py (or this folder's file when run inside solution/), loaded under its own name."""
    path = HERE / f"{name}.py" if HERE.name == "solution" else HERE / "solution" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"solution_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def part1():
    """List of (name, ok, hint)."""
    sol = solution_module("bb_code")
    out = []
    ok = all(np.array_equal(bb_code.shift_matrix(s, a), sol.shift_matrix(s, a)) for s in (3, 6, 12) for a in range(s))
    out.append(("(1) shift_matrix", ok, "row i must have its 1 in column (i + power) mod size (np.roll, axis=1)"))
    ok = all(np.array_equal(bb_code.term_matrix(t, c["l"], c["m"]), sol.term_matrix(t, c["l"], c["m"]))
             for c in sol.CODES.values() for t in c["A"] + c["B"])
    out.append(("(2) term_matrix", ok, "x^a = kron(S_l^a, I_m) and y^b = kron(I_l, S_m^b): x is the FIRST factor"))
    ok = all(all(np.array_equal(mine, theirs) for mine, theirs in zip(bb_code.check_matrices(c),
                                                                      sol.check_matrices(c)))
             for c in sol.CODES.values())
    out.append(("(3) check_matrices", ok, "H_X = [A | B], H_Z = [B^T | A^T], every sum mod 2"))
    rng = np.random.default_rng(7)
    mats = [rng.integers(0, 2, size=(r, c), dtype=np.uint8) for r, c in [(5, 9), (9, 5), (12, 12), (30, 40)]]
    mats += [np.vstack([m, m[:2] ^ m[2:4]]) for m in mats]  # dependent rows
    ok = all(bb_code.gf2_rank(m) == sol.gf2_rank(m) for m in mats)
    out.append(("(4) gf2_rank", ok, "rank over GF(2): row additions are XOR; count pivots, one per independent row"))
    if all(item[1] for item in out):
        ks = {name: bb_code.logical_qubits(*bb_code.check_matrices(c)) for name, c in bb_code.CODES.items()}
        ok = all(ks[name] == c["k"] for name, c in bb_code.CODES.items())
        out.append(("k of the five codes = [1]", ok, "k = n - rank(H_X) - rank(H_Z)"))
    return out


def merged_dem(circuit):
    """{(detectors, observables): probability} of the DEM without decomposition, identical symptoms merged."""
    h, l_matrix, priors = decode.dem_matrices(circuit)
    h, l_matrix = h.tocsc(), l_matrix.tocsc()
    return {(tuple(h[:, j].indices), tuple(l_matrix[:, j].indices)): priors[j] for j in range(h.shape[1])}


def same_dem(a, b):
    return a.keys() == b.keys() and all(abs(a[k] - b[k]) <= 1e-9 * max(a[k], b[k]) for k in a)


def part2(p=1e-3):
    """List of (name, ok, hint)."""
    sol_code, sol_circuit = solution_module("bb_code"), solution_module("bb_circuit")
    sol_noise, sol_surface = solution_module("noise"), solution_module("surface_code")
    sol_decode = solution_module("decode")
    out = []
    code = bb_code.CODES["[[72,12,6]]"]
    t = bb_code.terms(code)
    ok = all(bb_circuit.neighbour(t, kind, i, term) == sol_circuit.neighbour(t, kind, i, term)
             for kind in "XZ" for i in range(36) for term in bb_code.TERMS)
    ok = ok and bb_circuit.memory_z_circuit(code, 2) == sol_circuit.memory_z_circuit(code, 2)
    out.append(("(5) neighbour", ok, "X check: row i of the term (A -> left block, B -> right block); "
                                     "Z check: column i of the term (B -> left block, A -> right block)"))
    if not ok:
        return out
    clean = bb_circuit.memory_z_circuit(code, code["d"])
    sc_clean = surface_code.memory_z_circuit(3, 3)
    ok6 = sol_noise.gate_noise_rules() == noise.gate_noise_rules()
    out.append(("(6) gate_noise_rules", ok6, "R and M are Z-basis (X flips them), RX and MX are X-basis (Z flips "
                                             "them); measurement noise BEFORE, reset and CNOT noise AFTER"))
    layer = [inst for inst in clean.flattened()][:1]
    ok7 = (noise.idle_qubits(range(5), layer[:0]) == [0, 1, 2, 3, 4]
           and noise.idle_qubits(range(144 + 2), layer) == sol_noise.idle_qubits(range(144 + 2), layer))
    out.append(("(7) idle_qubits", ok7, "idle = every qubit of all_qubits that no operation of the layer targets"))
    if ok6 and ok7:
        ok = (same_dem(merged_dem(noise.add_uniform_noise(clean, p)), merged_dem(sol_noise.add_uniform_noise(clean, p)))
              and same_dem(merged_dem(noise.add_uniform_noise(sc_clean, p)),
                           merged_dem(sol_noise.add_uniform_noise(sol_surface.memory_z_circuit(3, 3), p))))
        out.append(("DEM of the noisy circuits = solution/", ok, "check blocks (6) and (7)"))
    predicted = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 1], [0, 1, 1], [0, 0, 0]], dtype=np.uint8)
    actual = np.array([[0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 1, 1], [1, 1, 0]], dtype=np.uint8)
    ok = decode.count_logical_errors(predicted, actual) == sol_decode.count_logical_errors(predicted, actual) == 3
    out.append(("(8) count_logical_errors", ok, "count SHOTS with at least one wrong observable (np.any over axis 1)"))
    return out
