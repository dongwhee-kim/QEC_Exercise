"""
Stage 3. Circuit-level noise of [1] (Supplementary Section 6): every operation fails independently with
probability p.
- CNOT: followed by one of the 15 non-identity two-qubit Paulis, each with probability p/15 (Stim DEPOLARIZE2(p)).
- Reset (initialization): prepares the orthogonal state with probability p (R: X flip after; RX: Z flip after).
- Measurement: the outcome is flipped with probability p (M: X flip before; MX: Z flip before; MR and MRX: both).
- Idle: a qubit that no operation touches in a layer gets X, Y or Z, each with probability p/3 (DEPOLARIZE1(p)).
[1] calls this the standard circuit-based noise model (one p for every operation) and proposes BB codes for
superconducting qubits: each qubit needs CNOTs with only six others, laid out on two planar layers of couplers.
The same function adds noise to the BB circuit and to the surface code circuit, so the two codes are compared under
one rule.
"""
import sys

import stim

ANNOTATIONS = {"DETECTOR", "OBSERVABLE_INCLUDE", "QUBIT_COORDS", "SHIFT_COORDS"}


def _require_filled(block, scope, *names):
    missing = [name for name in names if name not in scope]
    if missing:
        sys.exit(f"\n[Fill the code] noise.py, block {block} is not complete yet: set {', '.join(missing)}.\n"
                 "Complete the 'Fill the code' blocks (see Steps in README.md), then run main.py again.")


def gate_noise_rules():
    """({operation: noise channel added BEFORE it}, {operation: noise channel added AFTER it}), for the
    operations R, RX, M, MX, MR, MRX, CX. Each channel gets probability p on the operation's own targets."""
    # ======== Fill the code (6) ========
    # Set `before` and `after` (dicts from an operation name to a Stim noise channel name).
    # Channels: "X_ERROR" (X flip), "Z_ERROR" (Z flip), "DEPOLARIZE2" (one of 15 two-qubit Paulis).
    # Think: which flip changes a Z-basis outcome or |0>? Which changes an X-basis outcome or |+>?
    # A measurement error must come BEFORE the measurement, a reset error AFTER the reset, a CNOT error AFTER
    # the CNOT. MR (measure, then reset) and MRX get both.
    before = {"M": "X_ERROR", "MX": "Z_ERROR", "MR": "X_ERROR", "MRX": "Z_ERROR"}
    after = {"R": "X_ERROR", "RX": "Z_ERROR", "MR": "X_ERROR", "MRX": "Z_ERROR", "CX": "DEPOLARIZE2"}
    # ======== End of Fill the code (6) ========
    _require_filled("(6)", locals(), "before", "after")
    return before, after


def idle_qubits(all_qubits, layer):
    """Sorted list of the qubits of all_qubits that no operation of this layer touches.
    layer: list of stim.CircuitInstruction (the operations between two TICKs; no annotations)."""
    # ======== Fill the code (7) ========
    # Set `idle`. inst.targets_copy() gives the targets of an operation; target.value is the qubit index.
    touched = {target.value for inst in layer for target in inst.targets_copy()}
    idle = sorted(set(all_qubits) - touched)
    # ======== End of Fill the code (7) ========
    _require_filled("(7)", locals(), "idle")
    return idle


def _layers(circuit):
    """Split a flattened circuit at its TICKs: list of layers, each a list of instructions."""
    layers, current = [], []
    for inst in circuit.flattened():
        if inst.name == "TICK":
            layers.append(current)
            current = []
        else:
            current.append(inst)
    layers.append(current)
    return layers


def add_uniform_noise(circuit, p):
    """(Given) Noisy copy of a noise-free circuit: gate_noise_rules() on every operation, then DEPOLARIZE1(p) on the
    idle qubits at the end of every layer."""
    before, after = gate_noise_rules()
    all_qubits = sorted({t.value for inst in circuit.flattened() if inst.name not in ANNOTATIONS | {"TICK"}
                         for t in inst.targets_copy()})
    noisy = stim.Circuit()
    layers = _layers(circuit)
    for index, layer in enumerate(layers):
        operations = [inst for inst in layer if inst.name not in ANNOTATIONS]
        for inst in layer:
            if inst.name in ANNOTATIONS:
                noisy.append(inst)
                continue
            if inst.name not in set(before) | set(after):
                raise ValueError(f"no noise rule for {inst.name}")
            targets = [t.value for t in inst.targets_copy()]
            if inst.name in before:
                noisy.append(before[inst.name], targets, p)
            noisy.append(inst)
            if inst.name in after:
                noisy.append(after[inst.name], targets, p)
        idle = idle_qubits(all_qubits, operations)
        if idle and operations:
            noisy.append("DEPOLARIZE1", idle, p)
        if index < len(layers) - 1:
            noisy.append("TICK")
    return noisy


def count_locations(noisy, data_qubits):
    """{"CX": two-qubit noise locations, "idle_data": idle locations on data qubits, "idle_ancilla": idle locations
    on other qubits, "reset": reset error locations, "measure": measurement error locations} of a noisy circuit."""
    data = set(data_qubits)
    counts = {"CX": 0, "idle_data": 0, "idle_ancilla": 0, "reset": 0, "measure": 0}
    for inst in noisy.flattened():
        targets = [t.value for t in inst.targets_copy() if t.is_qubit_target]
        if inst.name == "CX":
            counts["CX"] += len(targets) // 2
        elif inst.name == "DEPOLARIZE1":
            counts["idle_data"] += sum(q in data for q in targets)
            counts["idle_ancilla"] += sum(q not in data for q in targets)
        elif inst.name in ("R", "RX"):
            counts["reset"] += len(targets)
        elif inst.name in ("M", "MX"):
            counts["measure"] += len(targets)
        elif inst.name in ("MR", "MRX"):
            counts["reset"] += len(targets)
            counts["measure"] += len(targets)
    return counts
