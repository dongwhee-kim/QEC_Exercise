"""
Stage 1 (Part 1, by hand). Build a bivariate bicycle (BB) code from its two polynomials A and B [1].

- l x l and m x m cyclic shift matrices S_l and S_m; x = S_l (x) I_m and y = I_l (x) S_m (Kronecker product).
  x and y commute (xy = yx), so any two polynomials in x and y commute as well.
- A = A1 + A2 + A3 and B = B1 + B2 + B3, each term a power of x or y (sums are mod 2).
- Parity check matrices: H_X = [A | B] and H_Z = [B^T | A^T]. Every X check commutes with every Z check because
  H_X H_Z^T = AB + BA = 0 (mod 2).
- Number of logical qubits: k = n - rank(H_X) - rank(H_Z), with ranks over GF(2) (arithmetic mod 2).
Each row of H_X or H_Z has 6 ones (3 from A, 3 from B): every check touches only 6 data qubits, whatever the code
size. That is what "low-density parity check" (LDPC) means.
"""
import sys

import numpy as np

# The codes of [1] (Supplementary Table 3; Nature Table 1). A = A1 + A2 + A3, B = B1 + B2 + B3; each term is
# (variable, power). The ORDER of the terms matters for the syndrome circuit (bb_circuit.py): it follows [1]'s code
# (github.com/sbravyi/BivariateBicycleCodes, decoder_setup.py), where A1 = x^a1, A2 = y^a2, A3 = y^a3,
# B1 = y^b1, B2 = x^b2, B3 = x^b3.
# k: logical qubits in [1]. d: code distance in [1] (found by integer programming, not computed here).
# d_circ: [1]'s upper bound on the distance of the full noisy circuit (Table 1 lists "<= d_circ").
CODES = {
    "[[72,12,6]]": {"l": 6, "m": 6, "A": (("x", 3), ("y", 1), ("y", 2)), "B": (("y", 3), ("x", 1), ("x", 2)),
                    "k": 12, "d": 6, "d_circ": 6},
    "[[90,8,10]]": {"l": 15, "m": 3, "A": (("x", 9), ("y", 1), ("y", 2)), "B": (("y", 0), ("x", 2), ("x", 7)),
                    "k": 8, "d": 10, "d_circ": 8},
    "[[108,8,10]]": {"l": 9, "m": 6, "A": (("x", 3), ("y", 1), ("y", 2)), "B": (("y", 3), ("x", 1), ("x", 2)),
                     "k": 8, "d": 10, "d_circ": 8},
    "[[144,12,12]]": {"l": 12, "m": 6, "A": (("x", 3), ("y", 1), ("y", 2)), "B": (("y", 3), ("x", 1), ("x", 2)),
                      "k": 12, "d": 12, "d_circ": 10},
    "[[288,12,18]]": {"l": 12, "m": 12, "A": (("x", 3), ("y", 2), ("y", 7)), "B": (("y", 3), ("x", 1), ("x", 2)),
                      "k": 12, "d": 18, "d_circ": 18},
}
TERMS = ("A1", "A2", "A3", "B1", "B2", "B3")


def _require_filled(block, scope, *names):
    missing = [name for name in names if name not in scope]
    if missing:
        sys.exit(f"\n[Fill the code] bb_code.py, block {block} is not complete yet: set {', '.join(missing)}.\n"
                 "Complete the 'Fill the code' blocks (see Steps in README.md), then run main.py again.")


def shift_matrix(size, power):
    """S^power for the size x size cyclic shift S: row i has its single 1 in column (i + power) mod size."""
    # ======== Fill the code (1) ========
    # Build the matrix as a numpy array of dtype np.uint8 (one 0/1 entry per element).
    # Hint: start from the identity np.identity(size, dtype=np.uint8) and move every 1 to the right by `power`
    #       columns, wrapping around (np.roll with axis=1).
    matrix = np.roll(np.identity(size, dtype=np.uint8), power, axis=1)
    # ======== End of Fill the code (1) ========
    _require_filled("(1)", locals(), "matrix")
    return matrix


def term_matrix(term, l, m):
    """The lm x lm matrix of one term: ("x", a) -> x^a = S_l^a (x) I_m, ("y", b) -> y^b = I_l (x) S_m^b."""
    variable, power = term
    # ======== Fill the code (2) ========
    # Set `matrix` with np.kron (Kronecker product) of shift_matrix(...) and an identity of dtype np.uint8.
    # x acts on the first factor (size l), y on the second factor (size m).
    if variable == "x":
        matrix = np.kron(shift_matrix(l, power), np.identity(m, dtype=np.uint8))
    else:
        matrix = np.kron(np.identity(l, dtype=np.uint8), shift_matrix(m, power))
    # ======== End of Fill the code (2) ========
    _require_filled("(2)", locals(), "matrix")
    return matrix


def terms(code):
    """{"A1": matrix, ..., "B3": matrix} of a code in CODES."""
    l, m = code["l"], code["m"]
    return dict(zip(TERMS, [term_matrix(t, l, m) for t in code["A"] + code["B"]]))


def check_matrices(code):
    """(H_X, H_Z), each lm x 2lm, entries 0/1 (dtype np.uint8)."""
    t = terms(code)
    # ======== Fill the code (3) ========
    # A = A1 + A2 + A3 and B = B1 + B2 + B3 (mod 2), then H_X = [A | B] and H_Z = [B^T | A^T].
    # Use t["A1"], ..., t["B3"], np.hstack and .T (transpose). Keep the entries 0/1: take every sum mod 2.
    a = (t["A1"] + t["A2"] + t["A3"]) % 2
    b = (t["B1"] + t["B2"] + t["B3"]) % 2
    h_x = np.hstack([a, b])
    h_z = np.hstack([b.T, a.T])
    # ======== End of Fill the code (3) ========
    _require_filled("(3)", locals(), "h_x", "h_z")
    return h_x.astype(np.uint8), h_z.astype(np.uint8)


def gf2_rank(matrix):
    """Rank of a 0/1 matrix over GF(2): Gaussian elimination where adding two rows is XOR."""
    rows = np.array(matrix, dtype=np.uint8) % 2
    # ======== Fill the code (4) ========
    # Set `rank`. For each column, look for a row at or below position `rank` with a 1 in this column (a pivot).
    # If there is one: swap it up to position `rank`, XOR it into every other row with a 1 in this column, and
    # add 1 to `rank`. If there is none, go to the next column.
    rank = 0
    for col in range(rows.shape[1]):
        below = np.nonzero(rows[rank:, col])[0]
        if len(below) == 0:
            continue
        pivot = rank + below[0]
        rows[[rank, pivot]] = rows[[pivot, rank]]
        others = np.nonzero(rows[:, col])[0]
        rows[others[others != rank]] ^= rows[rank]
        rank += 1
        if rank == rows.shape[0]:
            break
    # ======== End of Fill the code (4) ========
    _require_filled("(4)", locals(), "rank")
    return rank


def logical_qubits(h_x, h_z):
    """k = n - rank(H_X) - rank(H_Z)."""
    return h_x.shape[1] - gf2_rank(h_x) - gf2_rank(h_z)


def _nullspace(matrix):
    """A basis of {v : matrix v = 0 (mod 2)}, one vector per row (reduced row echelon form, free columns)."""
    rows = np.array(matrix, dtype=np.uint8) % 2
    pivots, r = [], 0
    for col in range(rows.shape[1]):
        below = np.nonzero(rows[r:, col])[0]
        if len(below) == 0:
            continue
        pivot = r + below[0]
        rows[[r, pivot]] = rows[[pivot, r]]
        others = np.nonzero(rows[:, col])[0]
        rows[others[others != r]] ^= rows[r]
        pivots.append(col)
        r += 1
        if r == rows.shape[0]:
            break
    basis = []
    for free in (c for c in range(rows.shape[1]) if c not in set(pivots)):
        v = np.zeros(rows.shape[1], dtype=np.uint8)
        v[free] = 1
        for i, col in enumerate(pivots):
            v[col] = rows[i, free]
        basis.append(v)
    return np.array(basis, dtype=np.uint8)


def logical_z(h_x, h_z):
    """(Given) k independent logical Z operators, one per row: Z strings that commute with every X check
    (vectors v with H_X v = 0) and are not products of Z checks (not in the row space of H_Z)."""
    found, span = [], h_z.copy()
    span_rank = gf2_rank(span)
    for v in _nullspace(h_x):
        trial = np.vstack([span, v])
        trial_rank = gf2_rank(trial)
        if trial_rank > span_rank:
            found.append(v)
            span, span_rank = trial, trial_rank
    return np.array(found, dtype=np.uint8)
