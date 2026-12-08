"""
Stage 2. Idle time -> decoherence errors, and the DD pulses of the IBM devices.

Decoherence (Pauli twirling approximation [2]): a qubit that waits for time t gets a Pauli error with
  p_X = p_Y = (1 - exp(-t/T1)) / 4
  p_Z       = (1 - exp(-t/T2)) / 2 - (1 - exp(-t/T1)) / 4
T1 (relaxation) sets the X and Y errors; T2 (dephasing) sets the Z error. p_Z > p_X exactly when T2 < T1:
the IBM devices (T2 < T1) get more Z errors than X errors, the Google devices (T2 > T1) the reverse.

Dynamical decoupling (DD): while the ancillas are measured, the data qubits wait. A DD sequence (X, Y, X, Y)
keeps them busy to suppress their idle errors, but each pulse is a single-qubit gate with error rate 0.1p.
  Google devices: no DD pulses are added. Their T2 was measured with repeated pulses (T2,CPMG), so the
                  protection is already in T2.
  IBM devices:    T2 is a Hahn-echo value (one refocusing pulse). One XYXY sequence (4 pulses) is added per
                  500 ns of measurement: 4 x ceil(t_meas / 500) pulses per QEC round. This model counts the
                  cost of these pulses but keeps the Hahn-echo T2, so their protection is not credited.
"""
import math
import sys

import device_params

DD_SEQUENCE_NS = 500.0  # one XYXY sequence per 500 ns of measurement
PULSES_PER_SEQUENCE = 4


def _stop_unfilled(block, todo):
    sys.exit(f"\n[Fill the code] decoherence.py, block {block} is not complete yet: {todo}.\n"
             "Complete the 'Fill the code' blocks (see Steps in README.md), then run main.py again.")


def pauli_twirl(t, T1, T2):
    """(p_X, p_Z) of a qubit that waits for t (p_Y = p_X). No error when t = 0."""
    if t <= 0:
        return 0.0, 0.0
    # ======== Fill the code (3) ========
    # Use the two equations above (math.exp). Clamp p_Z at 0.
    p_x = (1 - math.exp(-t / T1)) / 4
    p_z = max(0.0, (1 - math.exp(-t / T2)) / 2 - (1 - math.exp(-t / T1)) / 4)
    # ======== End of Fill the code (3) ========
    if "p_x" not in locals() or "p_z" not in locals():
        _stop_unfilled("(3) pauli_twirl", "set p_x and p_z")
    return p_x, p_z


def dd_pulses(dev):
    """Number of DD pulses on each data qubit per QEC round."""
    if not dev["dd"]:
        return 0
    # ======== Fill the code (4) ========
    # One XYXY sequence (PULSES_PER_SEQUENCE pulses) per DD_SEQUENCE_NS of measurement, rounded up.
    return PULSES_PER_SEQUENCE * math.ceil(dev["t_meas"] / DD_SEQUENCE_NS)
    # ======== End of Fill the code (4) ========
    _stop_unfilled("(4) dd_pulses", "return the number of DD pulses")


def device_rates(dev, p):
    """Decoherence and DD rates of one device at physical error rate p."""
    t_data, t_anc = device_params.idle_times_ns(dev)
    p_x_data, p_z_data = pauli_twirl(t_data, dev["T1"], dev["T2"])
    p_x_anc, p_z_anc = pauli_twirl(t_anc, dev["T1"], dev["T2"])
    return {"p_x_data": p_x_data, "p_z_data": p_z_data, "p_x_anc": p_x_anc, "p_z_anc": p_z_anc,
            "n_dd": dd_pulses(dev), "p_dd": 0.1 * p}
