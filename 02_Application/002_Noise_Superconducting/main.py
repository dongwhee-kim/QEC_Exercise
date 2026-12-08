"""
02_Application 002: Noise Model of Superconducting Devices.

Part 1. Device numbers: QEC round time, idle times, decoherence per QEC round, DD pulses (exact check).
Part 2. Check C: your decoherence and DD placement vs solution/ (detector error models, exact).
Part 3. LER per logical cycle at p = 0.001 for Google Sycamore, Google Willow, IBM Miami and IBM Berlin,
        memory X and memory Z, d = 3, 5, 7, with the logical cycle time (LCT).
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

# README Answer: (logical errors, shots) of the solution run. Your run passes if its LER is within 4 standard
# errors of these (sampled numbers differ a little between machines and Stim versions).
ANSWER = {
    ("google_sycamore", "X", 3): (1650, 100_000), ("google_sycamore", "X", 5): (1037, 100_000),
    ("google_sycamore", "X", 7): (1126, 200_000), ("google_sycamore", "Z", 3): (2897, 100_000),
    ("google_sycamore", "Z", 5): (2451, 100_000), ("google_sycamore", "Z", 7): (1679, 100_000),
    ("google_willow", "X", 3): (1412, 300_000), ("google_willow", "X", 5): (1111, 600_000),
    ("google_willow", "X", 7): (1048, 1_900_000), ("google_willow", "Z", 3): (1315, 200_000),
    ("google_willow", "Z", 5): (1230, 400_000), ("google_willow", "Z", 7): (1059, 1_000_000),
    ("ibm_miami", "X", 3): (1120, 200_000), ("ibm_miami", "X", 5): (1202, 500_000),
    ("ibm_miami", "X", 7): (1045, 1_300_000), ("ibm_miami", "Z", 3): (1296, 300_000),
    ("ibm_miami", "Z", 5): (1092, 700_000), ("ibm_miami", "Z", 7): (1009, 2_000_000),
    ("ibm_berlin", "X", 3): (1446, 300_000), ("ibm_berlin", "X", 5): (1189, 600_000),
    ("ibm_berlin", "X", 7): (1019, 1_700_000), ("ibm_berlin", "Z", 3): (1173, 300_000),
    ("ibm_berlin", "Z", 5): (1133, 800_000), ("ibm_berlin", "Z", 7): (1009, 2_500_000),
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
    print("--- Part 1: device numbers (times in ns, error probabilities per QEC round) ---")
    all_pass = True
    for key, (n, wrong) in check_noise.check_numbers().items():
        all_pass = all_pass and not wrong
        name = device_params.DEVICES[key]["name"]
        print(f"{name}: {'PASS' if not wrong else 'FAIL (' + ', '.join(wrong) + ')'}")
        print(f"  QEC round {n['qec_round']:.0f}, idle time: data {n['t_data']:.0f}, ancilla {n['t_anc']:.0f}")
        print(f"  decoherence: data p_X = p_Y = {n['p_x_data']:.3e}, p_Z = {n['p_z_data']:.3e}; "
              f"ancilla p_X = p_Y = {n['p_x_anc']:.3e}, p_Z = {n['p_z_anc']:.3e}")
        print(f"  DD pulses per QEC round: {n['n_dd']} (error {n['n_dd']} x {0.1 * P:g} on each data qubit)")
    return all_pass


def part2():
    print("\n--- Part 2: check C, your decoherence and DD placement vs solution/ ---")
    all_pass = True
    for d in DISTANCES:
        for basis in BASES:
            ok, report = check_noise.check_c(d, basis)
            all_pass = all_pass and ok
            print(f"d={d}, memory-{basis}: check C {'PASS' if ok else 'FAIL'}")
            for line in report:
                print(line)
    return all_pass


def part3():
    print(f"\n--- Part 3: LER per logical cycle at p = {P} ---")
    print(f"Sampling stops at {sample_decode.MAX_ERRORS} logical errors or {sample_decode.MAX_SHOTS:,} shots.")
    for key, dev in device_params.DEVICES.items():
        for basis in BASES:
            for d in DISTANCES:
                noisy = device_noise.device_circuit(d, basis, key, P)
                start = time.time()
                errors, shots = sample_decode.logical_error_rate(noisy, SEED)
                print(f"  [{time.time() - start:.0f} s] {dev['name']}, memory-{basis}, d={d}", file=sys.stderr)
                ler = errors / shots
                se = math.sqrt(ler * (1 - ler) / shots)
                print(f"{dev['name']}, memory-{basis}, d={d}: LER {ler:.3e} +- {se:.1e} ({errors} / {shots}), "
                      f"LCT {device_params.lct_ns(dev, d) / 1000:.2f} us {verdict(errors, shots, ANSWER.get((key, basis, d)))}")


def main():
    ok1 = part1()
    ok2 = part2()
    if not (ok1 and ok2):
        sys.exit("\nPart 1 or Part 2 failed: fix the Fill the code blocks (see the lines above and the Hint in "
                 "README.md). Part 3 is skipped.")
    part3()


if __name__ == "__main__":
    main()
