"""
02_Application 001: Circuit-Level Noise.

Part 1. Exact check of your noise (detector error models) for d = 3, 5, 7, memory Z and memory X.
Part 2. Logical error rate (LER) per logical cycle at p = 0.002 under two noise models:
        model A = Stim's built-in noise arguments, model B = per-operation model with idle errors.
Run: python main.py > result.txt   (the run time of each point goes to the terminal, not to result.txt)
"""
import math
import sys
import time

import check_noise
import generate_circuit
import noise_model
import sample_decode

P = 0.002
DISTANCES = (3, 5, 7)
BASES = ("Z", "X")
SEED = 2026

# README Answer: (logical errors, shots) of the solution run. Sampled numbers differ a little between
# machines and Stim versions, so your run passes if its LER is within 4 standard errors of these.
ANSWER = {
    ("A", "Z", 3): (1240, 400_000), ("A", "Z", 5): (1026, 1_000_000), ("A", "Z", 7): (1017, 3_600_000),
    ("A", "X", 3): (1020, 300_000), ("A", "X", 5): (1013, 900_000), ("A", "X", 7): (1025, 3_000_000),
    ("B", "Z", 3): (1126, 700_000), ("B", "Z", 5): (1038, 2_500_000), ("B", "Z", 7): (976, 10_000_000),
    ("B", "X", 3): (1042, 600_000), ("B", "X", 5): (1000, 2_200_000), ("B", "X", 7): (938, 10_000_000),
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
    print("--- Part 1: exact check of your noise (detector error models) ---")
    print("Check A: model-A settings vs Stim's built-in noise. Check B: model-B settings vs solution/.")
    all_pass = True
    for d in DISTANCES:
        for basis in BASES:
            pass_a, pass_b, idle_per_round, report = check_noise.check(d, basis)
            all_pass = all_pass and pass_a and pass_b
            print(f"d={d}, memory-{basis}: check A {'PASS' if pass_a else 'FAIL'}, check B {'PASS' if pass_b else 'FAIL'}, "
                  f"idle locations per QEC round: {idle_per_round:g}")
            for line in report:
                print(line)
    return all_pass


def part2():
    print(f"\n--- Part 2: LER per logical cycle at p = {P} ---")
    for label, rates in (("A", noise_model.model_a(P)), ("B", noise_model.model_b(P))):
        shown = ", ".join(f"{k} = {v:g}" if isinstance(v, float) else f"{k} = {v}" for k, v in rates.items())
        print(f"Model {label}: {shown}")
    print(f"Sampling stops at {sample_decode.MAX_ERRORS} logical errors or {sample_decode.MAX_SHOTS:,} shots.")
    for label, rates in (("A", noise_model.model_a(P)), ("B", noise_model.model_b(P))):
        for basis in BASES:
            for d in DISTANCES:
                circuit = generate_circuit.generate_circuit_func(d, basis)
                noisy = noise_model.add_noise(circuit, rates, generate_circuit.qubit_roles(circuit))
                start = time.time()
                errors, shots = sample_decode.logical_error_rate(noisy, SEED)
                print(f"  [{time.time() - start:.0f} s] model {label}, memory-{basis}, d={d}", file=sys.stderr)
                ler = errors / shots
                se = math.sqrt(ler * (1 - ler) / shots)
                print(f"Model {label}, memory-{basis}, d={d}: LER {ler:.3e} +- {se:.1e} ({errors} / {shots}) "
                      f"{verdict(errors, shots, ANSWER.get((label, basis, d)))}")


def main():
    if not part1():
        sys.exit("\nPart 1 failed: fix noise_model.py (see the mechanisms above and the Hint in README.md). "
                 "Part 2 is skipped.")
    part2()


if __name__ == "__main__":
    main()
