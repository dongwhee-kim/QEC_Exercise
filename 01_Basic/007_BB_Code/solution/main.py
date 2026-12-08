"""
01_Basic 007: the bivariate bicycle (BB) code, a quantum LDPC (qLDPC) code [1].

Part 1. By hand: build H_X and H_Z of five BB codes of [1] from their polynomials, check that every X check
        commutes with every Z check, count the logical qubits k over GF(2), and count physical qubits.
Part 2. The syndrome extraction circuit of [1] in Stim and the noise rule: checks against solution/, and the noise
        locations per QEC round.
Part 3. LER of [[72,12,6]] (BP-OSD) and of 12 rotated surface code patches of d = 6 (PyMatching), memory Z,
        d = 6 QEC rounds, at p = 0.001, 0.002, 0.003.
Run: python main.py > result.txt   (the run time of each point goes to the terminal, not to result.txt)
"""
import math
import sys
import time

import numpy as np

import bb_circuit
import bb_code
import check_code
import decode
import noise
import surface_code

P_LIST = (0.001, 0.002, 0.003)
CODE = "[[72,12,6]]"
SURFACE_D = 6
SEED = 2026

# README Answer: (logical errors, shots) of the solution run. Your run passes if its LER is within 4 standard
# errors of these (sampled numbers differ a little between machines and Stim versions).
ANSWER = {
    ("bb", 0.001): (100, 398_000), ("bb", 0.002): (101, 34_000), ("bb", 0.003): (100, 5_000),
    ("surface", 0.001): (107, 1_100_000), ("surface", 0.002): (141, 200_000), ("surface", 0.003): (329, 100_000),
}


def verdict(errors, shots, reference):
    if reference is None:
        return "(no Answer to compare)"
    ref_errors, ref_shots = reference
    if errors < 100 or ref_errors < 100:
        return "INCONCLUSIVE (fewer than 100 logical errors)"
    ler, ref_ler = errors / shots, ref_errors / ref_shots
    se = math.sqrt(ler * (1 - ler) / shots + ref_ler * (1 - ref_ler) / ref_shots)
    return "PASS" if abs(ler - ref_ler) <= 4 * se else "FAIL (more than 4 standard errors from the Answer)"


def report(results):
    all_pass = True
    for name, ok, hint in results:
        all_pass = all_pass and ok
        print(f"  {name}: {'PASS' if ok else 'FAIL (' + hint + ')'}")
    return all_pass


def part1():
    print("--- Part 1: BB codes by hand ---")
    ok = report(check_code.part1())
    if not ok:
        return False
    print(f"{'code':>14} {'l,m':>6} {'k':>3} {'d [1]':>6} {'H_X x H_Z^T':>12} {'row weight':>11} "
          f"{'qubits':>7} {'k surface patches of distance d':>32}")
    for name, code in bb_code.CODES.items():
        h_x, h_z = bb_code.check_matrices(code)
        n = h_x.shape[1]
        commute = "0" if not ((h_x.astype(int) @ h_z.T.astype(int)) % 2).any() else "NOT 0"
        weight = f"{int(h_x.sum(axis=1).max())}, {int(h_z.sum(axis=1).max())}"
        k, d = bb_code.logical_qubits(h_x, h_z), code["d"]
        print(f"{name:>14} {code['l']:>3},{code['m']:<2} {k:>3} {d:>6} {commute:>12} {weight:>11} {2 * n:>7} "
              f"{k * (2 * d * d - 1):>32}")
    print("qubits: n data + n/2 X-check + n/2 Z-check ancillae = 2n. A surface code patch of distance d: 2d^2 - 1 "
          "qubits for 1 logical qubit.")
    return True


def part2():
    print("\n--- Part 2: syndrome extraction circuit and noise ---")
    ok = report(check_code.part2())
    if not ok:
        return False
    code = bb_code.CODES[CODE]
    n = 2 * code["l"] * code["m"]
    rounds = code["d"]
    one = noise.count_locations(noise.add_uniform_noise(bb_circuit.memory_z_circuit(code, 1), 0.001), range(n))
    two = noise.count_locations(noise.add_uniform_noise(bb_circuit.memory_z_circuit(code, 2), 0.001), range(n))
    per_round = {key: two[key] - one[key] for key in one}
    print(f"{CODE}, noise locations per QEC round: CNOT {per_round['CX']} (6n = {6 * n}), idle data "
          f"{per_round['idle_data']} (2n = {2 * n}), idle ancilla {per_round['idle_ancilla']}, reset "
          f"{per_round['reset']} and measurement {per_round['measure']} (n = {n})")
    noisy = noise.add_uniform_noise(bb_circuit.memory_z_circuit(code, rounds), 0.001)
    h, l_matrix, _ = decode.dem_matrices(noisy)
    print(f"{CODE}, memory Z, {rounds} QEC rounds: {noisy.num_qubits} qubits, {h.shape[0]} detectors, "
          f"{l_matrix.shape[0]} logical observables, {h.shape[1]} error mechanisms in the DEM")
    sc = noise.add_uniform_noise(surface_code.memory_z_circuit(SURFACE_D, rounds), 0.001)
    h, l_matrix, _ = decode.dem_matrices(sc)
    print(f"surface code d={SURFACE_D}, memory Z, {rounds} QEC rounds (one patch): "
          f"{len(surface_code.data_qubits(sc)) * 2 - 1} qubits, {h.shape[0]} detectors, "
          f"{l_matrix.shape[0]} logical observable, {h.shape[1]} error mechanisms in the DEM")
    return True


def per_round(probability, rounds):
    return 1 - (1 - probability) ** (1 / rounds)


def part3():
    code = bb_code.CODES[CODE]
    rounds = code["d"]
    k = code["k"]
    print(f"\n--- Part 3: LER, memory Z, {rounds} QEC rounds, {k} logical qubits ---")
    print(f"Sampling stops at {decode.MAX_ERRORS} logical errors or {decode.MAX_SHOTS:,} shots (BB code).")
    for p in P_LIST:
        start = time.time()
        bb = noise.add_uniform_noise(bb_circuit.memory_z_circuit(code, rounds), p)
        errors, shots = decode.logical_errors_bb(bb, SEED)
        print(f"  [{time.time() - start:.0f} s] {CODE}, p={p}", file=sys.stderr)
        ler = errors / shots
        se = math.sqrt(ler * (1 - ler) / shots)
        print(f"p={p}: BB {CODE} ({4 * code['l'] * code['m']} qubits): LER {ler:.2e} +- {se:.1e} ({errors} / {shots}), "
              f"per QEC round {per_round(ler, rounds):.2e} {verdict(errors, shots, ANSWER.get(('bb', p)))}")
        start = time.time()
        sc = noise.add_uniform_noise(surface_code.memory_z_circuit(SURFACE_D, rounds), p)
        errors, shots = decode.logical_errors_surface(sc, SEED, 50_000_000)
        print(f"  [{time.time() - start:.0f} s] surface code d={SURFACE_D}, p={p}", file=sys.stderr)
        one = errors / shots
        twelve = 1 - (1 - one) ** k
        print(f"       {k} surface code patches d={SURFACE_D} ({k * (2 * SURFACE_D ** 2 - 1)} qubits): LER "
              f"{twelve:.2e} (one patch {one:.2e}, {errors} / {shots}), per QEC round "
              f"{per_round(twelve, rounds):.2e} {verdict(errors, shots, ANSWER.get(('surface', p)))}")


def main():
    np.set_printoptions(linewidth=150)
    ok1 = part1()
    if not ok1:
        sys.exit("\nPart 1 failed: fix the Fill the code blocks (see the lines above and the Hint in README.md). "
                 "Parts 2 and 3 are skipped.")
    ok2 = part2()
    if not ok2:
        sys.exit("\nPart 2 failed: fix the Fill the code blocks (see the lines above and the Hint in README.md). "
                 "Part 3 is skipped.")
    part3()


if __name__ == "__main__":
    main()
