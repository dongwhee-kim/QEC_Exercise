"""
Stage 1. Device numbers -> QEC round time and idle times.

Every number is from the device table of DynaMite [1] (README References), which takes them from the Google
papers and the IBM calibration data. Times are in ns.
  T1, T2       relaxation time and dephasing time of a qubit
  t_1q, t_2q   single-qubit gate, two-qubit gate
  t_meas       measurement (L_base: the vendor's calibrated measurement latency)
  t_reset      reset
  qec_round    published QEC round time, or None when the device has no published value
  dd           True when the device's T2 was measured without repeated dynamical decoupling (DD) pulses,
               so the DD pulses that protect idle data qubits are added as gate errors (IBM devices)
"""
import sys

DEVICES = {
    "google_sycamore": {"name": "Google Sycamore (72-qubit)", "T1": 20_000.0, "T2": 30_000.0,
                        "t_1q": 25.0, "t_2q": 34.0, "t_meas": 500.0, "t_reset": 160.0,
                        "qec_round": 921.0, "dd": False},
    "google_willow": {"name": "Google Willow (105-qubit)", "T1": 68_000.0, "T2": 89_000.0,
                      "t_1q": 25.0, "t_2q": 42.0, "t_meas": 480.0, "t_reset": 160.0,
                      "qec_round": 1108.0, "dd": False},
    "ibm_miami": {"name": "IBM Miami", "T1": 301_000.0, "T2": 232_000.0,
                  "t_1q": 32.0, "t_2q": 161.0, "t_meas": 2400.0, "t_reset": 32.0,
                  "qec_round": None, "dd": True},
    "ibm_berlin": {"name": "IBM Berlin", "T1": 331_000.0, "T2": 270_000.0,
                   "t_1q": 32.0, "t_2q": 76.0, "t_meas": 2400.0, "t_reset": 32.0,
                   "qec_round": None, "dd": True},
}


def _stop_unfilled(block, todo):
    sys.exit(f"\n[Fill the code] device_params.py, block {block} is not complete yet: {todo}.\n"
             "Complete the 'Fill the code' blocks (see Steps in README.md), then run main.py again.")


def busy_time_ns(dev):
    """Time of the operations of one QEC round, one after another: reset, H, four two-qubit gates, H, measurement."""
    # ======== Fill the code (1) ========
    # One QEC round runs: reset, H, four two-qubit gate layers, H, measurement. Return their total time.
    return dev["t_reset"] + 2 * dev["t_1q"] + 4 * dev["t_2q"] + dev["t_meas"]
    # ======== End of Fill the code (1) ========
    _stop_unfilled("(1) busy_time_ns", "return the total time of the operations of one QEC round")


def qec_round_ns(dev):
    """Published QEC round time, or the busy time when there is none (no waiting between operations)."""
    return dev["qec_round"] if dev["qec_round"] is not None else busy_time_ns(dev)


def idle_times_ns(dev):
    """(data idle time, ancilla idle time) per QEC round: the time a qubit is not in a gate."""
    round_ns = qec_round_ns(dev)
    # ======== Fill the code (2) ========
    # A data qubit is busy only in the four two-qubit gate layers; it waits the rest of the round.
    # An ancilla is busy in every operation of busy_time_ns(); it waits only for the rest of the round (never below 0).
    t_data = round_ns - 4 * dev["t_2q"]
    t_anc = max(0.0, round_ns - busy_time_ns(dev))
    # ======== End of Fill the code (2) ========
    if "t_data" not in locals() or "t_anc" not in locals():
        _stop_unfilled("(2) idle_times_ns", "set t_data and t_anc")
    return t_data, t_anc


def lct_ns(dev, distance):
    """Logical cycle time: d QEC rounds."""
    return distance * qec_round_ns(dev)
