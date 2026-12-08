"""
Stage 2. Idle time -> dephasing errors.

A trapped-ion qubit keeps its state for a very long time (T1 is so long that it is left out), but its phase
drifts: while it waits or is moved, it gets a Z error with probability ([1], [3])
  p_Z(t) = (1 - exp(-t/T2)) / 2
This is the Pauli twirling equation of 002 with T1 -> infinity (p_X = p_Y = 0).

Where the waiting happens (used by device_noise.py):
  - A data qubit's idle time is one Z error per QEC round.
  - An ancilla moves to the trap of each of its data qubits for the CNOTs ([1], Sec. 4.3), so its idle time
    is spread over N_GAPS = 5 gaps around the four CNOT layers (before the first, after each of the four),
    t_anc / 5 in each gap. Five Z errors of p_Z(t/5) add up exactly to p_Z(t).
"""
import math
import sys

import device_params

N_GAPS = 5  # before CNOT layer 1, and after CNOT layers 1, 2, 3 and 4


def _stop_unfilled(block, todo):
    sys.exit(f"\n[Fill the code] dephasing.py, block {block} is not complete yet: {todo}.\n"
             "Complete the 'Fill the code' blocks (see Steps in README.md), then run main.py again.")


def p_z(t, T2):
    """Z error probability of a qubit that waits for t (same unit as T2). No error when t = 0."""
    if t <= 0:
        return 0.0
    # ======== Fill the code (4) ========
    # Use the equation above (math.exp).
    return (1 - math.exp(-t / T2)) / 2
    # ======== End of Fill the code (4) ========
    _stop_unfilled("(4) p_z", "return the Z error probability")


def device_rates(dev):
    """Dephasing of one device: data qubits once per QEC round, ancillas once per gap."""
    t_data, t_anc = device_params.idle_times_us(dev)
    return {"p_z_data": p_z(t_data, dev["T2"]), "p_z_gap": p_z(t_anc / N_GAPS, dev["T2"])}
