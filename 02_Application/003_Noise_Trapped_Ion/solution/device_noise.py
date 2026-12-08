"""
Stage 3. Trapped-ion noise = circuit-level noise of 001 (model B) + dephasing.

add_dephasing() walks the model-B noisy circuit once more and adds Z errors:
  - Data qubits: Z_ERROR(p_z_data) at the start of each QEC round (the TICK that ends a reset layer, the same
    place as in 002). The idle time of a whole round is added at one place.
  - Ancillas: Z_ERROR(p_z_gap) in each of the 5 gaps of a QEC round where an ancilla moves between traps:
    right before the first CNOT layer, and right after each of the four CNOT layers (after the TICK that ends
    the layer). Not at the round start: there the ancilla has just been reset to |0>, and a Z error on |0>
    changes nothing.
"""
import stim

import dephasing
import device_params
import generate_circuit
import noise_model

RESET_LAYER_OPS = {"R", "RX", "MR"}  # a layer holding one of these ends with the start of a new QEC round


def add_data_dephasing(out, roles, rates):
    """Dephasing of the data qubits for one QEC round (called at the start of each QEC round)."""
    # ======== Fill the code (5) ========
    # Z_ERROR with rate p_z_data on the data qubits (noise_model.append_noise).
    noise_model.append_noise(out, "Z_ERROR", roles["data"], rates["p_z_data"])
    # ======== End of Fill the code (5) ========


def add_ancilla_dephasing(out, roles, rates):
    """Dephasing of the ancillas for one gap (called 5 times per QEC round)."""
    # ======== Fill the code (6) ========
    # Z_ERROR with rate p_z_gap on the ancillas (noise_model.append_noise).
    noise_model.append_noise(out, "Z_ERROR", roles["ancilla"], rates["p_z_gap"])
    # ======== End of Fill the code (6) ========


def add_dephasing(noisy, roles, rates):
    """Copy of the model-B `noisy` circuit with dephasing added (rates: dephasing.device_rates)."""
    out = stim.Circuit()
    reset_layer = False  # the current layer (since the last TICK) holds a reset (R, RX or MR)
    cx_layer = False  # the current layer holds a CX
    previous_cx_layer = False  # the layer before the current one held a CX
    for inst in noisy:
        if inst.name == "CX" and not previous_cx_layer:
            add_ancilla_dephasing(out, roles, rates)  # gap 1: right before the first CNOT layer of a round
        out.append(inst)
        if inst.name in RESET_LAYER_OPS:
            reset_layer = True
        elif inst.name == "CX":
            cx_layer = True
        elif inst.name == "TICK":
            if reset_layer:  # the TICK that ends a reset layer starts a QEC round
                add_data_dephasing(out, roles, rates)
            if cx_layer:  # gaps 2 to 5: right after each CNOT layer
                add_ancilla_dephasing(out, roles, rates)
            previous_cx_layer, reset_layer, cx_layer = cx_layer, False, False
    return out


def device_circuit(distance, basis, device_key, p):
    """Noisy memory circuit: noise-free circuit -> model B at p -> dephasing of the device."""
    circuit = generate_circuit.generate_circuit_func(distance, basis)
    generate_circuit.check_one_cx_per_layer(circuit)  # the gap rule assumes one CX instruction per layer
    roles = generate_circuit.qubit_roles(circuit)
    noisy = noise_model.add_noise(circuit, noise_model.model_b(p), roles)
    rates = dephasing.device_rates(device_params.DEVICES[device_key])
    return add_dephasing(noisy, roles, rates)
