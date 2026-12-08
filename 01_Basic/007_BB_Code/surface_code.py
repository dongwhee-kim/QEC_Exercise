"""
(Given) The rotated surface code memory-Z circuit used for the comparison (the code of 004 and 005).

Stim generates it (no noise). Its X-check ancillae use H before and after their CNOTs; here they are reset to |+>
(RX) and measured in the X basis (MRX) instead, as the BB circuit does, so that both circuits use the same kinds of
operations and noise.add_uniform_noise() treats them alike. One QEC round: 4 CNOT layers, then measure and reset
every ancilla (MR, MRX). One patch: d^2 data qubits + d^2 - 1 ancillae = 2d^2 - 1 qubits, k = 1 logical qubit.
"""
import stim


def memory_z_circuit(distance, rounds):
    generated = stim.Circuit.generated("surface_code:rotated_memory_z", distance=distance, rounds=rounds).flattened()
    x_ancillae = {t.value for inst in generated if inst.name == "H" for t in inst.targets_copy()}
    out = stim.Circuit()
    pending, saw_h, saw_other = stim.Circuit(), False, False
    for inst in generated:
        if inst.name == "TICK":
            out += pending
            if not (saw_h and not saw_other):  # a layer made only of H is dropped together with its TICK
                out.append("TICK")
            pending, saw_h, saw_other = stim.Circuit(), False, False
        elif inst.name == "H":
            saw_h = True
        elif inst.name in ("R", "MR"):
            # same qubit order (MR fixes the measurement record order); X ancillae switch to the X basis
            for t in inst.targets_copy():
                pending.append(inst.name + "X" if t.value in x_ancillae else inst.name, [t.value])
            saw_other = True
        else:
            pending.append(inst)
            saw_other = saw_other or inst.name not in ("DETECTOR", "OBSERVABLE_INCLUDE", "QUBIT_COORDS",
                                                       "SHIFT_COORDS")
    out += pending
    return out


def data_qubits(circuit):
    """Qubits measured by the final M (the data qubits)."""
    final = [inst for inst in circuit.flattened() if inst.name == "M"][-1]
    return [t.value for t in final.targets_copy()]
