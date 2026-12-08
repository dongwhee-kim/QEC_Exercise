"""
Stage 3. Check your noise against a reference, exactly.

Stim turns a noisy circuit into a detector error model (DEM): a list of independent error mechanisms, each
with its probability and the detectors (D) and logical observables (L) it flips. Two circuits whose DEMs are
equal produce the same detection events with the same probabilities, so a decoder cannot tell them apart.

Check A: your add_noise() with model-A settings vs Stim's own built-in noise arguments.
  Every error type gets its own rate (1, 2, 3, 4, 5 x 1e-3), so a swapped rate fails too. Stim's built-in
  arguments use ONE rate for 1Q and 2Q gates, so the reference is built with marker values and each noise
  instruction's rate is then replaced according to its kind.
Check B: your add_noise() with model-B settings (DEPOLARIZE1 flips, idle errors) vs solution/noise_model.py.
"""
import importlib.util
import math
import pathlib

import stim

import generate_circuit
import noise_model

RATES_A = {"p_reset": 1e-3, "p_meas": 2e-3, "p_1q": 3e-3, "p_2q": 4e-3, "p_idle": 0.0, "p_data_round": 5e-3,
           "flip_channel": "X_ERROR"}
RATES_B = {"p_reset": 1e-3, "p_meas": 2e-3, "p_1q": 3e-4, "p_2q": 4e-3, "p_idle": 5e-4, "p_data_round": 0.0,
           "flip_channel": "DEPOLARIZE1"}
MARKERS = {"clifford": 0.0101, "reset": 0.0202, "measure": 0.0303, "data": 0.0404}
TOLERANCE = 1e-12


def stim_reference(distance, basis, rates):
    """Stim's built-in noisy circuit, with each noise instruction's rate set from `rates` by its kind."""
    builtin = stim.Circuit.generated(
        f"surface_code:rotated_memory_{basis.lower()}", distance=distance, rounds=distance,
        after_clifford_depolarization=MARKERS["clifford"], after_reset_flip_probability=MARKERS["reset"],
        before_measure_flip_probability=MARKERS["measure"], before_round_data_depolarization=MARKERS["data"],
    ).flattened()
    reference = stim.Circuit()
    for inst in builtin:
        args = inst.gate_args_copy()
        if inst.name in ("DEPOLARIZE1", "DEPOLARIZE2", "X_ERROR", "Z_ERROR"):
            marker = args[0]
            if math.isclose(marker, MARKERS["clifford"]):
                p = rates["p_2q"] if inst.name == "DEPOLARIZE2" else rates["p_1q"]
            elif math.isclose(marker, MARKERS["reset"]):
                p = rates["p_reset"]
            elif math.isclose(marker, MARKERS["measure"]):
                p = rates["p_meas"]
            elif math.isclose(marker, MARKERS["data"]):
                p = rates["p_data_round"]
            else:
                raise ValueError(f"unexpected noise rate {marker} in Stim's circuit")
            reference.append(inst.name, inst.targets_copy(), p)
        else:
            reference.append(inst)
    return reference


def solution_noise_model():
    """solution/noise_model.py (or this folder's noise_model.py when run inside solution/)."""
    here = pathlib.Path(__file__).resolve().parent
    path = here / "noise_model.py" if here.name == "solution" else here / "solution" / "noise_model.py"
    spec = importlib.util.spec_from_file_location("solution_noise_model", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def mechanisms(circuit):
    """DEM as {frozenset of flipped detectors/observables: probability}. Mechanisms with the same symptoms
    are merged as independent errors: p = p1 + p2 - 2 p1 p2 (the symptom appears if exactly one fires)."""
    dem = circuit.detector_error_model(decompose_errors=False).flattened()
    merged = {}
    for inst in dem:
        if inst.type != "error":
            continue
        p = inst.args_copy()[0]
        key = frozenset(("L" if t.is_logical_observable_id() else "D", t.val)
                        for t in inst.targets_copy() if not t.is_separator())
        old = merged.get(key, 0.0)
        merged[key] = old + p - 2 * old * p
    return merged


def compare(yours, reference):
    """(number of missing, extra, different mechanisms, a few example lines)."""
    missing = [k for k in reference if k not in yours]
    extra = [k for k in yours if k not in reference]
    different = [k for k in reference if k in yours and abs(yours[k] - reference[k]) > TOLERANCE]
    name = lambda k: " ".join(f"{kind}{v}" for kind, v in sorted(k, key=lambda x: (x[0] == "L", x[1])))
    examples = ([f"missing  {name(k)} (reference p = {reference[k]:.6g})" for k in missing[:3]] +
                [f"extra    {name(k)} (your p = {yours[k]:.6g})" for k in extra[:3]] +
                [f"differs  {name(k)} (your p = {yours[k]:.6g}, reference p = {reference[k]:.6g})"
                 for k in different[:3]])
    return len(missing), len(extra), len(different), examples


def missing_rates(noisy, rates, blocks):
    """Hint lines for rates that appear in no noise instruction of `noisy` (an empty Fill block, usually)."""
    used = [inst.gate_args_copy()[0] for inst in noisy if inst.name in ("DEPOLARIZE1", "DEPOLARIZE2", "X_ERROR", "Z_ERROR")]
    return [f"    no noise with {name} = {rates[name]:g} in your circuit: is Fill the code {block} done?"
            for name, block in blocks.items() if not any(math.isclose(p, rates[name]) for p in used)]


def check(distance, basis):
    """Run checks A and B for one circuit. Returns (pass_a, pass_b, idle locations per QEC round, report)."""
    circuit = generate_circuit.generate_circuit_func(distance, basis)
    roles = generate_circuit.qubit_roles(circuit)
    generate_circuit.check_one_cx_per_layer(circuit)
    report = []

    yours_a = noise_model.add_noise(circuit, RATES_A, roles)
    result_a = compare(mechanisms(yours_a), mechanisms(stim_reference(distance, basis, RATES_A)))
    yours_b = noise_model.add_noise(circuit, RATES_B, roles)
    reference_b = solution_noise_model().add_noise(circuit, RATES_B, roles)
    result_b = compare(mechanisms(yours_b), mechanisms(reference_b))

    for label, (n_missing, n_extra, n_diff, examples) in (("A", result_a), ("B", result_b)):
        if n_missing or n_extra or n_diff:
            report.append(f"  check {label}: {n_missing} missing, {n_extra} extra, {n_diff} different mechanisms")
            report += [f"    {line}" for line in examples]
    if any(result_a[:3]) or any(result_b[:3]):
        report += missing_rates(yours_a, RATES_A, {"p_reset": "(2) or (4)", "p_meas": "(3)", "p_1q": "(5)",
                                                   "p_2q": "(6)", "p_data_round": "(8)"})
        report += missing_rates(yours_b, RATES_B, {"p_idle": "(7)"})
    idle_per_round = sum(len(inst.targets_copy()) for inst in yours_b
                         if inst.name == "DEPOLARIZE1" and math.isclose(inst.gate_args_copy()[0], RATES_B["p_idle"])
                         ) / distance
    return not any(result_a[:3]), not any(result_b[:3]), idle_per_round, report
