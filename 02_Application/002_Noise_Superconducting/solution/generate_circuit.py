"""
(Given in 002: the solution of 001_Circuit_Level_Noise, copied without its Fill the code markers.)

Stage 1. The noise-free circuit.

Stim generates a rotated surface code memory experiment: the qubits are reset, d QEC rounds of syndrome
extraction run, and the data qubits are read out. One memory experiment of d QEC rounds is one logical cycle.
- Memory Z: data qubits start in |0> (R) and are read out in the Z basis (M).
- Memory X: data qubits start in |+> (RX) and are read out in the X basis (MX).
Ancillas are reset with R and measured with MR (measure, then reset) in both experiments.
"""
import stim


def generate_circuit_func(distance, basis):
    """Noise-free memory circuit with `distance` QEC rounds, flattened (no REPEAT blocks)."""
    task = f"surface_code:rotated_memory_{basis.lower()}"
    return stim.Circuit.generated(task, distance=distance, rounds=distance).flattened()


def qubit_roles(circuit):
    """
    Data qubits, ancillas, and used qubits of a flattened memory circuit.
    - ancillas: the targets of the first MR.
    - data qubits: reset before the first MR and not ancillas.
    - used qubits: data + ancillas. circuit.num_qubits is (largest index + 1) and also counts indices
      that no operation uses (d = 5: 64 indices, 49 used), so idle errors are added only to used qubits.
    """
    reset_before_first_mr, ancillas = set(), []
    for inst in circuit:
        qubits = [t.value for t in inst.targets_copy() if t.is_qubit_target]
        if inst.name in ("R", "RX") and not ancillas:
            reset_before_first_mr.update(qubits)
        elif inst.name == "MR":
            ancillas = qubits
            break
    data = sorted(reset_before_first_mr - set(ancillas))
    ancillas = sorted(ancillas)
    return {"data": data, "ancilla": ancillas, "used": sorted(data + ancillas)}


def check_one_cx_per_layer(circuit):
    """add_noise() adds idle errors per CX instruction, so each layer (between two TICKs) must hold at
    most one CX instruction. Stim's generated surface code circuits do; stop if a circuit does not."""
    cx_in_layer = 0
    for inst in circuit:
        if inst.name == "TICK":
            cx_in_layer = 0
        elif inst.name == "CX":
            cx_in_layer += 1
            if cx_in_layer > 1:
                raise ValueError("A layer holds two CX instructions; per-instruction idle errors would double.")
