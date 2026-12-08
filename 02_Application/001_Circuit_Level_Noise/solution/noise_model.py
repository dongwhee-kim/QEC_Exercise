"""
Stage 2. Circuit-level noise, added by hand one operation at a time.

add_noise() walks the noise-free circuit instruction by instruction, copies each instruction, and adds the
noise of that operation right before or right after it. Every operation gets its own error rate:

  p_reset       flip error right AFTER each reset (R, RX, and the reset part of MR)
  p_meas        flip error right BEFORE each measurement (M, MX, and the measurement part of MR)
  p_1q          DEPOLARIZE1 right AFTER each single-qubit gate (H)
  p_2q          DEPOLARIZE2 right AFTER each two-qubit gate (CX)
  p_idle        DEPOLARIZE1 on every used qubit that is NOT in the CX of that layer (it waits, or idles)
  p_data_round  DEPOLARIZE1 on every data qubit at the start of each QEC round

flip_channel chooses the flip error of resets and measurements:
  "X_ERROR"      X_ERROR in the Z basis (R, M, MR), Z_ERROR in the X basis (RX, MX): always flips (rate p)
  "DEPOLARIZE1"  a random X, Y or Z: only two of the three flip the outcome (rate 2p/3)

Two noise models use this one function:
  Model A = Stim's built-in noise arguments (check_noise.py proves that the two are identical).
  Model B = the per-operation model that 002 builds on (2Q p, 1Q 0.1p, measurement and reset p, idle 0.1p).
"""
import sys

import stim

RESETS = {"R": "Z", "RX": "X"}                  # reset -> basis
MEASUREMENTS = {"M": "Z", "MX": "X"}            # measurement -> basis
MEASURE_RESETS = {"MR": "Z", "MRX": "X"}        # measure, then reset -> basis
ONE_QUBIT_GATES = {"H"}
TWO_QUBIT_GATES = {"CX"}
ANNOTATIONS = {"DETECTOR", "OBSERVABLE_INCLUDE", "QUBIT_COORDS", "SHIFT_COORDS"}


def model_a(p):
    """Stim's built-in arguments, all at p: after_reset_flip_probability, before_measure_flip_probability,
    after_clifford_depolarization (1Q and 2Q gates), before_round_data_depolarization. No idle errors."""
    return {"p_reset": p, "p_meas": p, "p_1q": p, "p_2q": p, "p_idle": 0.0, "p_data_round": p,
            "flip_channel": "X_ERROR"}


def model_b(p):
    """Per-operation weights of a common circuit-level model (DynaMite [1], without decoherence):
    2Q gate p, 1Q gate 0.1p, measurement p, reset p, idle 0.1p per CX layer, no round-start data error."""
    return {"p_reset": p, "p_meas": p, "p_1q": 0.1 * p, "p_2q": p, "p_idle": 0.1 * p, "p_data_round": 0.0,
            "flip_channel": "DEPOLARIZE1"}


def _stop_unfilled(block, todo):
    sys.exit(f"\n[Fill the code] noise_model.py, block {block} is not complete yet: {todo}.\n"
             "Complete the 'Fill the code' blocks (see Steps in README.md), then run main.py again.")


def append_noise(noisy, gate, qubits, p):
    """Append one noise instruction; nothing when p == 0 or there is no qubit."""
    if p > 0 and len(qubits) > 0:
        noisy.append(gate, qubits, p)


def flip_error(basis, flip_channel):
    """Name of the error that flips a reset or measurement in `basis` ("Z" or "X")."""
    if flip_channel == "DEPOLARIZE1":
        return "DEPOLARIZE1"
    # ======== Fill the code (1) ========
    # A Z-basis reset or measurement is flipped by an X error, an X-basis one by a Z error.
    # Return "X_ERROR" or "Z_ERROR".
    return "X_ERROR" if basis == "Z" else "Z_ERROR"
    # ======== End of Fill the code (1) ========
    _stop_unfilled("(1) flip_error", "return 'X_ERROR' or 'Z_ERROR'")


def add_noise(circuit, noise, roles):
    """Copy of the noise-free flattened `circuit` with the noise of every operation added."""
    noisy = stim.Circuit()
    channel = noise["flip_channel"]
    reset_layer = False  # True while the current layer (since the last TICK) holds a reset (R, RX or MR)

    for inst in circuit:
        name = inst.name
        qubits = [t.value for t in inst.targets_copy() if t.is_qubit_target]

        if name in RESETS:
            noisy.append(inst)
            # ======== Fill the code (2) ========
            # Reset error: after the reset, a flip error (use flip_error) with rate p_reset on its qubits.
            append_noise(noisy, flip_error(RESETS[name], channel), qubits, noise["p_reset"])
            # ======== End of Fill the code (2) ========
            reset_layer = True

        elif name in MEASUREMENTS or name in MEASURE_RESETS:
            basis = MEASUREMENTS.get(name) or MEASURE_RESETS[name]
            # ======== Fill the code (3) ========
            # Measurement error: BEFORE the measurement, a flip error with rate p_meas on its qubits.
            append_noise(noisy, flip_error(basis, channel), qubits, noise["p_meas"])
            # ======== End of Fill the code (3) ========
            noisy.append(inst)
            if name in MEASURE_RESETS:
                # ======== Fill the code (4) ========
                # MR also resets the ancillas: after it, a reset error as in (2).
                append_noise(noisy, flip_error(basis, channel), qubits, noise["p_reset"])
                # ======== End of Fill the code (4) ========
                reset_layer = True

        elif name in ONE_QUBIT_GATES:
            noisy.append(inst)
            # ======== Fill the code (5) ========
            # Single-qubit gate error: after the gate, DEPOLARIZE1 with rate p_1q on its qubits.
            append_noise(noisy, "DEPOLARIZE1", qubits, noise["p_1q"])
            # ======== End of Fill the code (5) ========

        elif name in TWO_QUBIT_GATES:
            noisy.append(inst)
            # ======== Fill the code (6) ========
            # Two-qubit gate error: after the gate, DEPOLARIZE2 with rate p_2q on its qubit pairs.
            append_noise(noisy, "DEPOLARIZE2", qubits, noise["p_2q"])
            # ======== End of Fill the code (6) ========
            # ======== Fill the code (7) ========
            # Idle error: every USED qubit (roles["used"]) that is not in this CX waits during the layer.
            # Add DEPOLARIZE1 with rate p_idle on those qubits.
            busy = set(qubits)
            idle = [q for q in roles["used"] if q not in busy]
            append_noise(noisy, "DEPOLARIZE1", idle, noise["p_idle"])
            # ======== End of Fill the code (7) ========

        elif name == "TICK":
            noisy.append(inst)
            # ======== Fill the code (8) ========
            # A QEC round starts at the TICK that closes a reset layer (R or RX at the start, MR at the end of
            # each round). There, add DEPOLARIZE1 with rate p_data_round on the data qubits (roles["data"]).
            if reset_layer:
                append_noise(noisy, "DEPOLARIZE1", roles["data"], noise["p_data_round"])
            # ======== End of Fill the code (8) ========
            reset_layer = False

        elif name in ANNOTATIONS:
            noisy.append(inst)  # detectors, observables and coordinates: no noise

        else:
            raise ValueError(f"add_noise() does not know the operation {name}")

    return noisy
