"""
Stage 3. Device noise = circuit-level noise of 001 (model B) + decoherence + DD pulses.

add_decoherence() walks the model-B noisy circuit once more and adds two things:
  - Decoherence at the start of each QEC round (the TICK that ends a reset layer, the same place as Fill (8)
    of 001): PAULI_CHANNEL_1(p_X, p_Y, p_Z) with p_Y = p_X, on the data qubits with the rates of their idle
    time and on the ancillas with the rates of theirs. The idle time of a whole round is added at one place.
  - DD pulses (IBM devices) right before each MR: the data qubits wait while the ancillas are measured, and
    each of the n_dd pulses is its own DEPOLARIZE1(p_dd) on the data qubits.
"""
import stim

import decoherence
import device_params
import generate_circuit
import noise_model

RESET_LAYER_OPS = {"R", "RX", "MR"}  # a layer holding one of these ends with the start of a new QEC round


def append_twirl(out, qubits, p_x, p_z):
    """Decoherence of idle qubits: PAULI_CHANNEL_1 takes (p_X, p_Y, p_Z); nothing when there is no error."""
    if (p_x <= 0 and p_z <= 0) or not qubits:
        return
    # ======== Fill the code (5) ========
    # Append PAULI_CHANNEL_1 on `qubits` with the three probabilities [p_X, p_Y, p_Z], where p_Y = p_X.
    out.append("PAULI_CHANNEL_1", qubits, [p_x, p_x, p_z])
    # ======== End of Fill the code (5) ========


def add_dd_pulses(out, roles, rates):
    """DD pulses on the data qubits while the ancillas are measured (called right before each MR)."""
    # ======== Fill the code (6) ========
    # Add rates["n_dd"] separate DEPOLARIZE1 with rate rates["p_dd"] on the data qubits (noise_model.append_noise).
    for _ in range(rates["n_dd"]):
        noise_model.append_noise(out, "DEPOLARIZE1", roles["data"], rates["p_dd"])
    # ======== End of Fill the code (6) ========


def add_round_start_decoherence(out, roles, rates):
    """Decoherence of one QEC round (called at the start of each QEC round)."""
    # ======== Fill the code (7) ========
    # Data qubits with (p_x_data, p_z_data) and, separately, ancillas with (p_x_anc, p_z_anc). Use append_twirl.
    append_twirl(out, roles["data"], rates["p_x_data"], rates["p_z_data"])
    append_twirl(out, roles["ancilla"], rates["p_x_anc"], rates["p_z_anc"])
    # ======== End of Fill the code (7) ========


def add_decoherence(noisy, roles, rates):
    """Copy of the model-B `noisy` circuit with decoherence and DD pulses added (rates: decoherence.device_rates)."""
    out = stim.Circuit()
    reset_layer = False  # True while the current layer (since the last TICK) holds a reset (R, RX or MR)
    for inst in noisy:
        if inst.name == "MR":
            add_dd_pulses(out, roles, rates)  # every MR, the last one too: the data qubits wait in every round
        out.append(inst)
        if inst.name in RESET_LAYER_OPS:
            reset_layer = True
        elif inst.name == "TICK":
            if reset_layer:  # the TICK that ends a reset layer starts a QEC round
                add_round_start_decoherence(out, roles, rates)
            reset_layer = False
    return out


def device_circuit(distance, basis, device_key, p):
    """Noisy memory circuit of one device: noise-free circuit -> model B at p -> decoherence and DD pulses."""
    circuit = generate_circuit.generate_circuit_func(distance, basis)
    roles = generate_circuit.qubit_roles(circuit)
    noisy = noise_model.add_noise(circuit, noise_model.model_b(p), roles)
    rates = decoherence.device_rates(device_params.DEVICES[device_key], p)
    return add_decoherence(noisy, roles, rates)
