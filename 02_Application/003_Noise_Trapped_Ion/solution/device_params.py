"""
Stage 1. QCCD numbers -> QEC round time and idle times.

The machine is a QCCD grid with trap capacity 2 (one qubit per trap, one free place for an incoming ion), the
design that Jones and Murali [1] find best for the surface code (README References). Times are in us.
  t_ms              two-qubit Molmer-Sorensen (MS) gate; a CNOT is one MS gate (plus single-qubit rotations)
  t_rot             single-qubit rotation
  t_meas, t_reset   measurement, reset
  t_split           moving an ion out of its trap into a transport segment
  t_shuttle         moving an ion through one transport segment
  t_junction_entry  moving an ion into a junction (where segments meet)
  t_junction_exit   moving an ion out of a junction
  t_merge           moving an ion from a segment into a trap
  qec_round         QEC round time of the surface code on this machine
  T2                dephasing time of the trapped-ion qubit
Operation times: Table 1 of [1] (taken there from Gutierrez et al. [3]). Table 1 gives one row of 100 us for
junction entry and exit; it is read here as 100 us each, the same way as its row "split and merge 80 us".
QEC round: Table 2 of [1], 4085 us for d = 3, 6 and 12, from its compiler's schedule; this module assumes the same
value for d = 5 and 7. T2 = 2.2 s, the value used by [1] and [3].
"""
import sys

DEVICES = {
    "qccd_grid_c2": {"name": "QCCD grid, trap capacity 2", "T2": 2.2e6,
                     "t_ms": 40.0, "t_rot": 5.0, "t_meas": 400.0, "t_reset": 50.0,
                     "t_split": 80.0, "t_shuttle": 5.0, "t_junction_entry": 100.0, "t_junction_exit": 100.0,
                     "t_merge": 80.0, "qec_round": 4085.0},
}


def _stop_unfilled(block, todo):
    sys.exit(f"\n[Fill the code] device_params.py, block {block} is not complete yet: {todo}.\n"
             "Complete the 'Fill the code' blocks (see Steps in README.md), then run main.py again.")


def hop_time_us(dev):
    """Time to move one ion to a neighbouring trap through one junction."""
    # ======== Fill the code (1) ========
    # Split from the trap, shuttle through a segment, enter and leave the junction, shuttle through the next
    # segment, merge into the new trap. Return the total time.
    return (dev["t_split"] + dev["t_shuttle"] + dev["t_junction_entry"] + dev["t_junction_exit"]
            + dev["t_shuttle"] + dev["t_merge"])
    # ======== End of Fill the code (1) ========
    _stop_unfilled("(1) hop_time_us", "return the time of one move to a neighbouring trap")


def busy_time_us(dev):
    """Time of the operations of one QEC round without any ion movement: reset, H, four CNOTs, H, measurement."""
    # ======== Fill the code (2) ========
    # Same sum as busy_time_ns() of 002: an H gate is one rotation (t_rot), a CNOT is one MS gate (t_ms).
    return dev["t_reset"] + 2 * dev["t_rot"] + 4 * dev["t_ms"] + dev["t_meas"]
    # ======== End of Fill the code (2) ========
    _stop_unfilled("(2) busy_time_us", "return the total time of the operations of one QEC round")


def idle_times_us(dev):
    """(data idle time, ancilla idle time) per QEC round: the time a qubit is in no operation."""
    round_us = dev["qec_round"]
    # ======== Fill the code (3) ========
    # A data qubit is busy only in the four MS gates; it waits (or is moved) for the rest of the round.
    # An ancilla is busy in every operation of busy_time_us(); it waits or moves for the rest (never below 0).
    t_data = round_us - 4 * dev["t_ms"]
    t_anc = max(0.0, round_us - busy_time_us(dev))
    # ======== End of Fill the code (3) ========
    if "t_data" not in locals() or "t_anc" not in locals():
        _stop_unfilled("(3) idle_times_us", "set t_data and t_anc")
    return t_data, t_anc


def lct_us(dev, distance):
    """Logical cycle time: d QEC rounds."""
    return distance * dev["qec_round"]
