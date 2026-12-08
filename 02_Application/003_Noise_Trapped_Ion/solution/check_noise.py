"""
Stage 4. Check your QCCD numbers and your dephasing placement against solution/, exactly.

Numbers: move time, busy time, idle times and dephasing rates vs solution/ (relative 1e-12).
Check C: detector error model (DEM) of your add_dephasing() vs solution/'s, on the model-B circuit of 001,
  C1 with test rates that differ for data qubits and ancillas (so a swap fails too), and
  C2 with the device's own rates.
  It also counts the Z errors: each data qubit must get d of them (one per QEC round), each ancilla 5d (five
  gaps per QEC round).
Memory Z: Z errors never flip the logical observable of memory Z. The check lists the error mechanisms that
  dephasing changes and confirms that none of them is in a part of the decoding graph that holds the logical
  observable, so memory Z has exactly the LER of model B alone.
"""
import importlib.util
import math
import pathlib

import dephasing
import device_noise
import device_params
import generate_circuit
import noise_model

P = 0.001
TEST_RATES = {"p_z_data": 2e-3, "p_z_gap": 4e-3}
TOLERANCE = 1e-12


def solution_module(name):
    """solution/<name>.py (or this folder's file when run inside solution/), loaded under its own name."""
    here = pathlib.Path(__file__).resolve().parent
    path = here / f"{name}.py" if here.name == "solution" else here / "solution" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"solution_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def device_numbers(dev, params_module, dephasing_module):
    hop, busy = params_module.hop_time_us(dev), params_module.busy_time_us(dev)  # in the order of the Fill blocks
    t_data, t_anc = params_module.idle_times_us(dev)
    return {"hop": hop, "busy": busy, "t_data": t_data, "t_anc": t_anc,
            "p_z_data": dephasing_module.p_z(t_data, dev["T2"]),
            "p_z_gap": dephasing_module.p_z(t_anc / dephasing_module.N_GAPS, dev["T2"]),
            "p_z_anc": dephasing_module.p_z(t_anc, dev["T2"])}


def check_numbers():
    """{device key: (your numbers, list of names that differ from solution/)}."""
    sol_params, sol_dephasing = solution_module("device_params"), solution_module("dephasing")
    result = {}
    for key, dev in device_params.DEVICES.items():
        yours = device_numbers(dev, device_params, dephasing)
        reference = device_numbers(sol_params.DEVICES[key], sol_params, sol_dephasing)
        wrong = [k for k in reference if not math.isclose(yours[k], reference[k], rel_tol=TOLERANCE, abs_tol=1e-15)]
        result[key] = (yours, wrong)
    return result


def mechanisms(circuit, decompose=False):
    """DEM as {key: probability}, same-symptom mechanisms merged (p = p1 + p2 - 2 p1 p2).
    key = frozenset of flipped detectors/observables, or with decompose=True a frozenset of the graph pieces
    (each a frozenset) that PyMatching turns into edges."""
    # approximate_disjoint_errors: a channel Stim cannot analyse exactly (e.g. PAULI_CHANNEL_1 with X and Z parts)
    # gives a DEM that differs from the solution's instead of stopping with an error.
    dem = circuit.detector_error_model(decompose_errors=decompose, approximate_disjoint_errors=True).flattened()
    merged = {}
    for inst in dem:
        if inst.type != "error":
            continue
        p = inst.args_copy()[0]
        pieces, piece = [], []
        for t in inst.targets_copy():
            if t.is_separator():
                pieces.append(frozenset(piece))
                piece = []
            else:
                piece.append(("L" if t.is_logical_observable_id() else "D", t.val))
        pieces.append(frozenset(piece))
        key = frozenset(pieces) if decompose else frozenset().union(*pieces)
        old = merged.get(key, 0.0)
        merged[key] = old + p - 2 * old * p
    return merged


def compare(yours, reference):
    """(number of missing, extra, different mechanisms)."""
    missing = sum(1 for k in reference if k not in yours)
    extra = sum(1 for k in yours if k not in reference)
    different = sum(1 for k in reference if k in yours and abs(yours[k] - reference[k]) > TOLERANCE)
    return missing, extra, different


def z_errors_per_qubit(circuit, qubits, p):
    """How many Z_ERROR channels with rate exactly p each of `qubits` gets."""
    targets = set(qubits)
    count = sum(sum(1 for t in inst.targets_copy() if t.value in targets) for inst in circuit
                if inst.name == "Z_ERROR" and math.isclose(inst.gate_args_copy()[0], p, rel_tol=1e-12))
    return count / len(qubits)


def check_c(distance, basis):
    """Check C for one circuit. Returns (pass, report lines)."""
    sol_noise, sol_dephasing = solution_module("device_noise"), solution_module("dephasing")
    sol_params = solution_module("device_params")
    circuit = generate_circuit.generate_circuit_func(distance, basis)
    roles = generate_circuit.qubit_roles(circuit)
    noisy_b = noise_model.add_noise(circuit, noise_model.model_b(P), roles)
    report = []

    cases = [("C1 test rates", TEST_RATES)]
    cases += [(f"C2 {dev['name']}", sol_dephasing.device_rates(dev)) for dev in sol_params.DEVICES.values()]
    for label, rates in cases:
        yours = device_noise.add_dephasing(noisy_b, roles, rates)
        reference = sol_noise.add_dephasing(noisy_b, roles, rates)
        n_missing, n_extra, n_diff = compare(mechanisms(yours), mechanisms(reference))
        if n_missing or n_extra or n_diff:
            report.append(f"  {label}: {n_missing} missing, {n_extra} extra, {n_diff} different mechanisms")

    yours = device_noise.add_dephasing(noisy_b, roles, TEST_RATES)
    per_data = z_errors_per_qubit(yours, roles["data"], TEST_RATES["p_z_data"])
    per_anc = z_errors_per_qubit(yours, roles["ancilla"], TEST_RATES["p_z_gap"])
    if per_data != distance:
        report.append(f"  Z errors per data qubit: {per_data:g} (expected {distance}, one per QEC round): "
                      "see Fill the code (5)")
    if per_anc != dephasing.N_GAPS * distance:
        report.append(f"  Z errors per ancilla: {per_anc:g} (expected {dephasing.N_GAPS * distance}, five gaps per "
                      "QEC round): see Fill the code (6)")
    return not report, report


def memory_z_check(distance):
    """(mechanisms that dephasing changes in memory Z, how many of them can reach the logical observable).
    Uses solution/ only. PyMatching decodes each connected part of its graph on its own, so a change in a part
    that holds no edge flipping the observable cannot change any logical prediction."""
    sol_noise, sol_dephasing = solution_module("device_noise"), solution_module("dephasing")
    sol_params = solution_module("device_params")
    circuit = generate_circuit.generate_circuit_func(distance, "Z")
    roles = generate_circuit.qubit_roles(circuit)
    noisy_b = noise_model.add_noise(circuit, noise_model.model_b(P), roles)
    dephased = sol_noise.add_dephasing(noisy_b, roles, sol_dephasing.device_rates(sol_params.DEVICES["qccd_grid_c2"]))
    before, after = mechanisms(noisy_b, decompose=True), mechanisms(dephased, decompose=True)

    parent = {}  # union-find over detectors: two detectors of one graph piece are in the same part

    def root(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for key in after:
        for piece in key:
            dets = [t for t in piece if t[0] == "D"]
            for a, b in zip(dets, dets[1:]):
                parent[root(a)] = root(b)
    observable_parts = {root(t) for key in after for piece in key if any(x[0] == "L" for x in piece)
                        for t in piece if t[0] == "D"}
    changed = [k for k in set(before) | set(after) if abs(before.get(k, 0.0) - after.get(k, 0.0)) > TOLERANCE]
    reaching = [k for k in changed if any(t[0] == "L" or root(t) in observable_parts for piece in k for t in piece)]
    return len(changed), len(reaching)
