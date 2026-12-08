"""
Stage 4. Sample the noisy circuit, decode, and count logical errors.

- Stim samples detection events and the actual flips of the k logical observables for many shots at once.
- BB code: BP-OSD [3] (belief propagation, then ordered statistics decoding when BP does not converge), with the
  settings of [1]: min-sum BP, at most 10,000 iterations, OSD combination sweep of order 7, adaptive min-sum scaling
  (ms_scaling_factor = 0). The decoder works on the detector error model (DEM) of the same noisy circuit:
  H (detectors x error mechanisms), L (observables x error mechanisms) and the probability of each mechanism.
- Surface code: PyMatching [5] (minimum-weight perfect matching), the decoder of 004 and 005.
- A shot is a logical error when ANY of the k predicted observable flips differs from the actual flip.
Sampling stops at MAX_ERRORS logical errors (as in [1]: statistical uncertainty about 1/sqrt(100), 10%) or MAX_SHOTS.
"""
import sys

import numpy as np
import pymatching
import scipy.sparse as sp
from ldpc import BpOsdDecoder

MAX_ERRORS = 100
MAX_SHOTS = 2_000_000
BATCH = 1_000


def _require_filled(block, scope, *names):
    missing = [name for name in names if name not in scope]
    if missing:
        sys.exit(f"\n[Fill the code] decode.py, block {block} is not complete yet: set {', '.join(missing)}.\n"
                 "Complete the 'Fill the code' blocks (see Steps in README.md), then run main.py again.")


def count_logical_errors(predicted, actual):
    """Number of shots (rows) where the predicted flips differ from the actual flips in at least one observable.
    predicted, actual: 0/1 or bool arrays of shape (shots, k)."""
    # ======== Fill the code (8) ========
    # Set `errors` (a Python int). One shot with 3 wrong observables is still ONE logical error.
    errors = int(np.sum(np.any(np.asarray(predicted, dtype=bool) != np.asarray(actual, dtype=bool), axis=1)))
    # ======== End of Fill the code (8) ========
    _require_filled("(8)", locals(), "errors")
    return errors


def dem_matrices(noisy_circuit):
    """(Given) (H, L, priors) of the DEM, without decomposition. Mechanisms with the same detectors and the same
    observables are merged into one column: p = p1 + p2 - 2 p1 p2 (exactly one of the two happens)."""
    dem = noisy_circuit.detector_error_model(decompose_errors=False).flattened()
    columns = {}
    for inst in dem:
        if inst.type != "error":
            continue
        p = inst.args_copy()[0]
        targets = inst.targets_copy()
        key = (frozenset(t.val for t in targets if t.is_relative_detector_id()),
               frozenset(t.val for t in targets if t.is_logical_observable_id()))
        old = columns.get(key, 0.0)
        columns[key] = old + p - 2 * old * p
    keys = list(columns)
    h = sp.lil_matrix((dem.num_detectors, len(keys)), dtype=np.uint8)
    l_matrix = sp.lil_matrix((dem.num_observables, len(keys)), dtype=np.uint8)
    for j, (detectors, observables) in enumerate(keys):
        for d in detectors:
            h[d, j] = 1
        for o in observables:
            l_matrix[o, j] = 1
    return h.tocsr(), l_matrix.tocsr(), np.array([columns[k] for k in keys])


def bp_osd(h, priors):
    return BpOsdDecoder(h, error_channel=list(priors), bp_method="minimum_sum", max_iter=10_000,
                        osd_method="osd_cs", osd_order=7, ms_scaling_factor=0.0)


def logical_errors_bb(noisy_circuit, seed):
    """(Given) Returns (logical errors, shots) with BP-OSD."""
    h, l_matrix, priors = dem_matrices(noisy_circuit)
    decoder = bp_osd(h, priors)
    sampler = noisy_circuit.compile_detector_sampler(seed=seed)
    errors, shots = 0, 0
    while errors < MAX_ERRORS and shots < MAX_SHOTS:
        detection_events, actual = sampler.sample(BATCH, separate_observables=True)
        predicted = np.zeros(actual.shape, dtype=np.uint8)
        for s in range(BATCH):
            if detection_events[s].any():  # no detection event: the decoder would return no correction
                predicted[s] = (l_matrix @ decoder.decode(detection_events[s].astype(np.uint8))) % 2
        errors += count_logical_errors(predicted, actual)
        shots += BATCH
    return errors, shots


def logical_errors_surface(noisy_circuit, seed, max_shots):
    """(Given) Returns (logical errors, shots) with PyMatching, for one surface code patch."""
    matcher = pymatching.Matching.from_detector_error_model(noisy_circuit.detector_error_model(decompose_errors=True))
    sampler = noisy_circuit.compile_detector_sampler(seed=seed)
    errors, shots = 0, 0
    while errors < MAX_ERRORS and shots < max_shots:
        detection_events, actual = sampler.sample(100_000, separate_observables=True)
        errors += count_logical_errors(matcher.decode_batch(detection_events), actual)
        shots += 100_000
    return errors, shots
