"""
Stage 4. Check your device numbers and your decoherence placement against solution/, exactly.

Numbers: QEC round, idle times, decoherence rates and DD pulses of every device vs solution/ (relative 1e-12).
Check C: detector error model (DEM) of your add_decoherence() vs solution/'s, on the model-B circuit of 001,
  C1 with test rates that differ for every kind (data p_X, data p_Z, ancilla p_X, ancilla p_Z, DD), so a swap
     fails too, and
  C2 with each device's own rates, including its zeros (no DD pulses on the Google devices, no ancilla idle time
     on the IBM devices).
  It also counts the decoherence channels: each qubit must get exactly d of them (one per QEC round).
The DEM check cannot see the ancilla p_Z: the ancilla decoherence comes right after the ancilla reset, and a
Z error on a freshly reset |0> changes nothing.
"""
import importlib.util
import math
import pathlib

import decoherence
import device_noise
import device_params
import generate_circuit
import noise_model

P = 0.001
TEST_RATES = {"p_x_data": 1e-3, "p_z_data": 2e-3, "p_x_anc": 3e-3, "p_z_anc": 4e-3, "n_dd": 3, "p_dd": 5e-4}
TOLERANCE = 1e-12


def solution_module(name):
    """solution/<name>.py (or this folder's file when run inside solution/), loaded under its own name."""
    here = pathlib.Path(__file__).resolve().parent
    path = here / f"{name}.py" if here.name == "solution" else here / "solution" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"solution_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reference_rates(dev, sol_params, sol_decoherence, p):
    """device_rates() computed only with solution/ functions."""
    t_data, t_anc = sol_params.idle_times_ns(dev)
    p_x_data, p_z_data = sol_decoherence.pauli_twirl(t_data, dev["T1"], dev["T2"])
    p_x_anc, p_z_anc = sol_decoherence.pauli_twirl(t_anc, dev["T1"], dev["T2"])
    return {"p_x_data": p_x_data, "p_z_data": p_z_data, "p_x_anc": p_x_anc, "p_z_anc": p_z_anc,
            "n_dd": sol_decoherence.dd_pulses(dev), "p_dd": 0.1 * p}


def device_numbers(dev, params_module, decoherence_module):
    t_data, t_anc = params_module.idle_times_ns(dev)
    p_x_data, p_z_data = decoherence_module.pauli_twirl(t_data, dev["T1"], dev["T2"])
    p_x_anc, p_z_anc = decoherence_module.pauli_twirl(t_anc, dev["T1"], dev["T2"])
    return {"qec_round": params_module.qec_round_ns(dev), "t_data": t_data, "t_anc": t_anc,
            "p_x_data": p_x_data, "p_z_data": p_z_data, "p_x_anc": p_x_anc, "p_z_anc": p_z_anc,
            "n_dd": decoherence_module.dd_pulses(dev)}


def check_numbers():
    """{device key: (your numbers, list of names that differ from solution/)}."""
    sol_params, sol_decoherence = solution_module("device_params"), solution_module("decoherence")
    result = {}
    for key, dev in device_params.DEVICES.items():
        yours = device_numbers(dev, device_params, decoherence)
        reference = device_numbers(sol_params.DEVICES[key], sol_params, sol_decoherence)
        wrong = [k for k in reference if not math.isclose(yours[k], reference[k], rel_tol=TOLERANCE, abs_tol=1e-15)]
        result[key] = (yours, wrong)
    return result


def mechanisms(circuit):
    """DEM as {frozenset of flipped detectors/observables: probability}, same-symptom mechanisms merged."""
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
    """(number of missing, extra, different mechanisms)."""
    missing = sum(1 for k in reference if k not in yours)
    extra = sum(1 for k in yours if k not in reference)
    different = sum(1 for k in reference if k in yours and abs(yours[k] - reference[k]) > TOLERANCE)
    return missing, extra, different


def twirls_per_qubit(circuit, qubits, p_x, p_z):
    """How many decoherence channels with exactly (p_x, p_x, p_z) each of `qubits` gets."""
    count = 0
    for inst in circuit:
        if inst.name == "PAULI_CHANNEL_1" and all(math.isclose(a, b, rel_tol=1e-12)
                                                   for a, b in zip(inst.gate_args_copy(), (p_x, p_x, p_z))):
            count += sum(1 for t in inst.targets_copy() if t.value in set(qubits))
    return count / len(qubits)


def check_c(distance, basis):
    """Check C for one circuit. Returns (pass, report lines)."""
    sol_noise = solution_module("device_noise")
    sol_params, sol_decoherence = solution_module("device_params"), solution_module("decoherence")
    circuit = generate_circuit.generate_circuit_func(distance, basis)
    roles = generate_circuit.qubit_roles(circuit)
    noisy_b = noise_model.add_noise(circuit, noise_model.model_b(P), roles)
    report = []

    cases = [("C1 test rates", TEST_RATES)]
    cases += [(f"C2 {dev['name']}", reference_rates(dev, sol_params, sol_decoherence, P))
              for dev in sol_params.DEVICES.values()]
    for label, rates in cases:
        yours = device_noise.add_decoherence(noisy_b, roles, rates)
        reference = sol_noise.add_decoherence(noisy_b, roles, rates)
        n_missing, n_extra, n_diff = compare(mechanisms(yours), mechanisms(reference))
        if n_missing or n_extra or n_diff:
            report.append(f"  {label}: {n_missing} missing, {n_extra} extra, {n_diff} different mechanisms")

    yours = device_noise.add_decoherence(noisy_b, roles, TEST_RATES)
    per_data = twirls_per_qubit(yours, roles["data"], TEST_RATES["p_x_data"], TEST_RATES["p_z_data"])
    per_anc = twirls_per_qubit(yours, roles["ancilla"], TEST_RATES["p_x_anc"], TEST_RATES["p_z_anc"])
    dd_total = sum(len(inst.targets_copy()) for inst in yours if inst.name == "DEPOLARIZE1"
                   and math.isclose(inst.gate_args_copy()[0], TEST_RATES["p_dd"]))
    dd_per_round = dd_total / len(roles["data"]) / distance
    if per_data != distance or per_anc != distance:
        report.append(f"  decoherence channels per qubit: data {per_data:g}, ancilla {per_anc:g} (expected {distance}, "
                      "one per QEC round): see Fill the code (5) and (7)")
    if dd_per_round != TEST_RATES["n_dd"]:
        report.append(f"  DD pulses per data qubit per QEC round: {dd_per_round:g} (expected {TEST_RATES['n_dd']}): "
                      "see Fill the code (6)")
    return not report, report
