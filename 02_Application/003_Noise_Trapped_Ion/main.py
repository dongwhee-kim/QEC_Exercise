"""
02_Application 003: Noise Model of Trapped Ions (QCCD).

Part 1. QCCD numbers: one move between traps, QEC round, idle times, dephasing per QEC round (exact check).
Part 2. Check C: your dephasing placement vs solution/ (detector error models, exact), and why memory Z is
        not affected by dephasing.
Part 3. LER per logical cycle at p = 0.001, memory X and memory Z, d = 3, 5, 7, with the logical cycle time (LCT).
Run: python main.py > result.txt   (the run time of each point goes to the terminal, not to result.txt)
"""
import math
import sys
import time

import check_noise
import device_noise
import device_params
import sample_decode

P = 0.001
DISTANCES = (3, 5, 7)
BASES = ("X", "Z")
SEED = 2026
DEVICE = "qccd_grid_c2"
# The LERs here go down to about 5e-6 (memory Z, d = 7): allow more shots than 001 and 002 (a few minutes in all).
sample_decode.MAX_SHOTS = 50_000_000

# README Answer: (logical errors, shots) of the solution run. Your run passes if its LER is within 4 standard
# errors of these (sampled numbers differ a little between machines and Stim versions).
ANSWER = {
    ("X", 3): (1089, 1_100_000), ("X", 5): (1021, 5_200_000), ("X", 7): (1000, 35_500_000),
    ("Z", 3): (1033, 2_400_000), ("Z", 5): (1001, 18_500_000), ("Z", 7): (283, 50_000_000),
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


def part1():
    print("--- Part 1: QCCD numbers (times in us, error probabilities) ---")
    all_pass = True
    for key, (n, wrong) in check_noise.check_numbers().items():
        all_pass = all_pass and not wrong
        dev = device_params.DEVICES[key]
        print(f"{dev['name']}: {'PASS' if not wrong else 'FAIL (' + ', '.join(wrong) + ')'}")
        print(f"  one move to a neighbouring trap: {n['hop']:.0f}")
        print(f"  QEC round {dev['qec_round']:.0f}; its operations without moving ions: {n['busy']:.0f}")
        print(f"  idle time per QEC round: data {n['t_data']:.0f}, ancilla {n['t_anc']:.0f}")
        print(f"  dephasing per QEC round: data p_Z = {n['p_z_data']:.3e}; ancilla p_Z = {n['p_z_anc']:.3e} "
              f"({check_noise.dephasing.N_GAPS} gaps of p_Z = {n['p_z_gap']:.3e})")
        print("  LCT: " + ", ".join(f"d={d} {device_params.lct_us(dev, d) / 1000:.1f} ms" for d in DISTANCES))
    return all_pass


def part2():
    print("\n--- Part 2: check C, your dephasing placement vs solution/ ---")
    all_pass = True
    for d in DISTANCES:
        for basis in BASES:
            ok, report = check_noise.check_c(d, basis)
            all_pass = all_pass and ok
            print(f"d={d}, memory-{basis}: check C {'PASS' if ok else 'FAIL'}")
            for line in report:
                print(line)
    if all_pass:
        for d in DISTANCES:
            n_changed, n_reaching = check_noise.memory_z_check(d)
            print(f"d={d}, memory-Z: dephasing changes {n_changed} error mechanisms, {n_reaching} of them in a part "
                  "of the decoding graph that holds the logical observable")
    return all_pass


def part3():
    print(f"\n--- Part 3: LER per logical cycle at p = {P} ---")
    print(f"Sampling stops at {sample_decode.MAX_ERRORS} logical errors or {sample_decode.MAX_SHOTS:,} shots.")
    dev = device_params.DEVICES[DEVICE]
    for basis in BASES:
        for d in DISTANCES:
            noisy = device_noise.device_circuit(d, basis, DEVICE, P)
            start = time.time()
            errors, shots = sample_decode.logical_error_rate(noisy, SEED)
            print(f"  [{time.time() - start:.0f} s] memory-{basis}, d={d}", file=sys.stderr)
            ler = errors / shots
            se = math.sqrt(ler * (1 - ler) / shots)
            print(f"{dev['name']}, memory-{basis}, d={d}: LER {ler:.3e} +- {se:.1e} ({errors} / {shots}), "
                  f"LCT {device_params.lct_us(dev, d) / 1000:.1f} ms {verdict(errors, shots, ANSWER.get((basis, d)))}")


def main():
    ok1 = part1()
    ok2 = part2()
    if not (ok1 and ok2):
        sys.exit("\nPart 1 or Part 2 failed: fix the Fill the code blocks (see the lines above and the Hint in "
                 "README.md). Part 3 is skipped.")
    part3()


if __name__ == "__main__":
    main()
