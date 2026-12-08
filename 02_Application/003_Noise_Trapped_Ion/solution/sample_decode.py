"""
(Given in 003: the solution of 001_Circuit_Level_Noise, copied without its Fill the code markers.)

Stage 4. Sample the noisy circuit, decode, and count logical errors.

- Stim samples detection events and the actual flip of the logical observable for many shots at once.
- PyMatching (minimum-weight perfect matching) is configured from the DEM of the SAME noisy circuit, so the
  decoder knows every error mechanism and its probability, and predicts the logical flip of each shot.
- A shot is a logical error when the prediction differs from the actual flip.
Sampling stops at MAX_ERRORS logical errors (statistical uncertainty about 1/sqrt(1000), 3%) or MAX_SHOTS shots.
One memory experiment of d QEC rounds is one logical cycle, so errors / shots is the LER per logical cycle.
"""
import sys

import numpy as np
import pymatching

MAX_ERRORS = 1_000
MAX_SHOTS = 10_000_000
BATCH = 100_000


def _require_filled(block, scope, *names):
    missing = [name for name in names if name not in scope]
    if missing:
        sys.exit(f"\n[Fill the code] sample_decode.py, block {block} is not complete yet: set {', '.join(missing)}.\n"
                 "Complete the 'Fill the code' blocks (see Steps in README.md), then run main.py again.")


def logical_error_rate(noisy_circuit, seed):
    """Returns (logical errors, shots)."""
    dem = noisy_circuit.detector_error_model(decompose_errors=True)
    matcher = pymatching.Matching.from_detector_error_model(dem)
    sampler = noisy_circuit.compile_detector_sampler(seed=seed)  # compiled once: each batch gives new shots

    errors, shots = 0, 0
    while errors < MAX_ERRORS and shots < MAX_SHOTS:
        detection_events, actual_flips = sampler.sample(BATCH, separate_observables=True)
        predicted_flips = matcher.decode_batch(detection_events)
        # Count the shots of this batch whose predicted logical flip differs from the actual one.
        # Both arrays have one row per shot and one column per logical observable.
        batch_errors = int(np.sum(np.any(predicted_flips != actual_flips, axis=1)))
        _require_filled("(9)", locals(), "batch_errors")
        errors += batch_errors
        shots += BATCH
    return errors, shots
