import networkx as nx
import numpy as np
import itertools
import sys

# --- Check that a "Fill the code" block is complete ---
# Each check below a block stops the program with a short message (instead of a NameError later)
# if the block has not created its outputs yet.
def _stop_unfilled(block, todo):
    sys.exit(f"\n[Fill the code] error_correction.py, block '{block}' is not complete yet: {todo}.\n"
             "Complete the 'Fill the code' blocks (see Steps in README.md), then run main.py again.")

def _require_filled(block, scope, *names):
    missing = [name for name in names if name not in scope]
    if missing:
        _stop_unfilled(block, "set " + ", ".join(missing))

def get_stabilizer_and_decoding_maps():
    """
    Defines the stabilizer connectivity and the mapping for the decoding graph.
    This corresponds to the d=3 regular (unrotated) surface code: 13 data qubits, 6 X- and 6 Z-ancillas.
    """
    z_stabilizers = {
        'c_z[0]': ('d[0]', 'd[1]', 'd[3]'),
        'c_z[1]': ('d[1]', 'd[2]', 'd[4]'),
        'c_z[2]': ('d[3]', 'd[5]', 'd[6]', 'd[8]'),
        'c_z[3]': ('d[4]', 'd[6]', 'd[7]', 'd[9]'),
        'c_z[4]': ('d[8]', 'd[10]', 'd[11]'),
        'c_z[5]': ('d[9]', 'd[11]', 'd[12]')
    }
    x_stabilizers = {
        'c_x[0]': ('d[0]', 'd[3]', 'd[5]'),
        'c_x[1]': ('d[1]', 'd[3]', 'd[4]', 'd[6]'),
        'c_x[2]': ('d[2]', 'd[4]', 'd[7]'),
        'c_x[3]': ('d[5]', 'd[8]', 'd[10]'),
        'c_x[4]': ('d[6]', 'd[8]', 'd[9]', 'd[11]'),
        'c_x[5]': ('d[7]', 'd[9]', 'd[12]')
    }
    
    # Maps spatial edges (ancilla pairs) to the corresponding data qubit index for Z-graph (X-errors)
    z_spatial_map = {
        (0, 1): 1, (0, 2): 3, (1, 3): 4, (2, 3): 6, 
        (2, 4): 8, (3, 5): 9, (4, 5): 11
    }
    # Maps boundary ancilla indices to their corresponding data qubit index for Z-graph
    z_boundary_map = {0: 0, 1: 2, 2: 5, 3: 7, 4: 10, 5: 12}
    
    # Maps spatial edges (ancilla pairs) to the corresponding data qubit index for X-graph (Z-errors)
    x_spatial_map = {
        (0, 1): 3, (0, 3): 5, (1, 2): 4, (1, 4): 6, 
        (2, 5): 7, (3, 4): 8, (4, 5): 9
    }
    # Maps boundary ancilla indices to their corresponding data qubit index for X-graph
    x_boundary_map = {0: 0, 1: 1, 2: 2, 3: 10, 4: 11, 5: 12}

    return (
        z_stabilizers, x_stabilizers, 
        z_spatial_map, z_boundary_map, 
        x_spatial_map, x_boundary_map
    )

# --- Create Decoding Graph (space-time graph with a single boundary node) ---
def create_decoding_graph(num_layers, num_ancillas, spatial_edges, boundary_map, p_data, p_meas):
    """
    Creates the space-time decoding graph for MWPM.

    Layers: one per QEC round (layers 0 .. num_layers-2), plus the final layer computed from the
    data readout (layer num_layers-1). num_layers = num_rounds + 1.
    Node index of (layer r, ancilla a) = r * num_ancillas + a.
    Boundary node index = num_layers * num_ancillas.

    Edge attributes (used later by the correction step):
        spatial : G.add_edge(u, v, weight=w_spatial,  type='spatial',  qubits=((a_i, a_j),))
        temporal: G.add_edge(u, v, weight=w_temporal, type='temporal', qubits=())
        boundary: G.add_edge(u, boundary_node, weight=w_boundary_edge, type='boundary', qubits=((a,),))

    Args:
        num_layers (int): Number of detector layers (num_rounds + 1).
        num_ancillas (int): Number of ancilla qubits (N_a).
        spatial_edges (list): List of tuples (a_i, a_j) representing spatial connections.
        boundary_map (dict): Map from boundary ancilla index to data qubit index.
        p_data (float): Data qubit error probability.
        p_meas (float): Measurement error probability.

    Returns:
        nx.Graph: The decoding graph.
    """
    G = nx.Graph()
    w_spatial = -np.log(p_data) if p_data > 0 else float('inf')
    w_temporal = -np.log(p_meas) if p_meas > 0 else float('inf')
    w_boundary_edge = -np.log(p_data) if p_data > 0 else float('inf') # Boundary edge weight

    num_nodes_per_layer = num_ancillas
    boundary_node = num_layers * num_nodes_per_layer # The single boundary node
    G.add_node(boundary_node)

    # 1. Spatial edges (a data qubit error between two ancillas)
    # Add edges within each ROUND layer. The final layer (data readout) gets none: in this error model
    # a data error happens right before a round, so it only flips detectors in that round's layer.
    ######################################
    ######################################


    ############# Fill the code ##########


    ######################################
    ######################################

    # 2. Temporal edges (a measurement error)
    # Connect the same ancilla in consecutive layers (including the last round and the final layer)
    ######################################
    ######################################


    ############# Fill the code ##########


    ######################################
    ######################################

    # 3. Boundary edges (a data qubit error on the lattice boundary)
    # Connect every boundary ancilla, in every ROUND layer, to the single boundary node
    ######################################
    ######################################


    ############# Fill the code ##########


    ######################################
    ######################################

    if G.number_of_edges() == 0:
        _stop_unfilled("create_decoding_graph: 1. Spatial, 2. Temporal, 3. Boundary edges", "add the edges to G")

    return G

# --- Calculate Syndrome from Final Result Bits ---
def calculate_syndrome_from_res(res_bits, stabilizers_map, num_ancillas):
    """
    Calculates the final syndrome by measuring stabilizers on the final data qubit state (res_bits).
    """
    final_syndrome = np.zeros(num_ancillas, dtype=int)

    ######################################
    ######################################


    ############# Fill the code ##########


    ######################################
    ######################################

    return final_syndrome

# --- Minimum Weight Perfect Matching on the Decoding Graph ---
def match_defects(graph, defect_nodes, boundary_node):
    """
    Pairs up the defects with minimum total weight and returns the set of decoding-graph edges
    (u, v) with u < v that the correction uses.

    Hints:
      * An odd number of defects cannot be paired: add the boundary node once.
      * Build a complete graph K on the defects; the weight of (u, v) is the shortest-path length in `graph`.
      * nx.min_weight_matching(K) gives the pairs. Walk each pair's shortest path in `graph`.
      * An edge used by two paths cancels (two corrections on the same qubit undo each other):
        toggle edges in the set (XOR) instead of only adding them.
    """
    ######################################
    ######################################


    ############# Fill the code ##########


    ######################################
    ######################################
    _require_filled("match_defects", locals(), "used_edges")

    return used_edges

# --- Main Reporting Function ---
# A memory experiment protects ONE basis:
#   * basis='Z': data start in |0...0> and are read out in the Z basis. Every Z stabilizer is known
#     at the start (+1) and can be recomputed from the readout at the end, so the Z-stabilizer
#     detectors are well defined in every layer. X errors flip the readout, and the logical result
#     is the parity of Z_L = Z(d2) Z(d7) Z(d12).
#   * basis='X': the mirror image (|+...+>, X-basis readout, X stabilizers, X_L = X(d0) X(d1) X(d2)).
# The other stabilizer type starts with random outcomes and is not read out at the end, so it is not
# used here; it is decoded in the experiment of the other basis.
def run_error_correction_and_reporting(
    measured_string, num_rounds, num_data_qubits, num_x_ancillas, num_z_ancillas,
    spatial_edges_z, spatial_edges_x, prob_data_x, prob_data_z, prob_meas_z, prob_meas_x,
    injected_error_group, injected_data_flip_index, injected_ancilla_flip_index,
    basis='Z',
    enable_debug_printing=False):

    (z_stabilizers, x_stabilizers,
     z_spatial_map, z_boundary_map,
     x_spatial_map, x_boundary_map) = get_stabilizer_and_decoding_maps()

    # --- 1. Parsing ---
    # Parse the long measurement string into separate arrays: sx_bits, sz_bits, res_bits
    # Qiskit order: 'sx[17]...sx[0] sz[17]...sz[0] res[12]...res[0]' (index 0 is the RIGHTMOST bit)
    # Output order: sx_bits[r * num_x_ancillas + a], sz_bits[r * num_z_ancillas + a], res_bits[q]
    ######################################
    ######################################


    ############# Fill the code ##########


    ######################################
    ######################################
    _require_filled("1. Parsing", locals(), "sx_bits", "sz_bits", "res_bits")

    # --- 2. 2D Transformation ---
    # Reshape the 1D syndrome arrays into 2D (round, ancilla_index): sz_syndromes, sx_syndromes
    ######################################
    ######################################


    ############# Fill the code ##########


    ######################################
    ######################################
    _require_filled("2. 2D Transformation", locals(), "sz_syndromes", "sx_syndromes")

    # --- 3. Select the stabilizer type that protects this memory basis ---
    if basis == 'Z':
        # Z stabilizers detect X errors; X errors flip Z-basis readouts
        syndromes, stabilizers, num_ancillas = sz_syndromes, z_stabilizers, num_z_ancillas
        spatial_edges, spatial_map, boundary_map = spatial_edges_z, z_spatial_map, z_boundary_map
        p_data, p_meas = prob_data_x, prob_meas_z
        logical_support = [2, 7, 12]  # Z_L = Z(d2) Z(d7) Z(d12)
    elif basis == 'X':
        # X stabilizers detect Z errors; Z errors flip X-basis readouts
        syndromes, stabilizers, num_ancillas = sx_syndromes, x_stabilizers, num_x_ancillas
        spatial_edges, spatial_map, boundary_map = spatial_edges_x, x_spatial_map, x_boundary_map
        p_data, p_meas = prob_data_z, prob_meas_x
        logical_support = [0, 1, 2]   # X_L = X(d0) X(d1) X(d2)
    else:
        raise ValueError(f"basis must be 'Z' or 'X', got {basis!r}")

    # --- 4. Defects (detection events): num_rounds + 1 layers ---
    # Layer 0: round 0 vs the known start value 0
    # Layer r (1 <= r < T): round r vs round r-1
    # Layer T: syndrome recomputed from the final data readout (final_syndrome) vs round T-1
    # Output: num_layers, final_syndrome, defects (array of shape (num_layers, num_ancillas))
    ######################################
    ######################################


    ############# Fill the code ##########


    ######################################
    ######################################
    _require_filled("4. Defects", locals(), "num_layers", "final_syndrome", "defects")

    # --- 5. MWPM on the decoding graph ---
    # Build the graph, list the defect nodes (node = layer * num_ancillas + ancilla), call match_defects
    # Output: graph, defect_nodes, matching (set of edges)
    ######################################
    ######################################


    ############# Fill the code ##########


    ######################################
    ######################################
    _require_filled("5. MWPM", locals(), "graph", "defect_nodes", "matching")

    # --- 6. Apply Correction (flip the readout bits of the corrected data qubits) ---
    # spatial edge -> spatial_map, boundary edge -> boundary_map, temporal edge -> nothing to flip
    # Output: corrected_res_bits
    ######################################
    ######################################


    ############# Fill the code ##########


    ######################################
    ######################################
    _require_filled("6. Apply Correction", locals(), "corrected_res_bits")

    # --- 7. Error Reporting ---

    no_error_injected = (injected_error_group == 'Data' and injected_data_flip_index is None) or \
                          (injected_error_group == 'Measurement' and injected_ancilla_flip_index is None)

    # Logical error if the corrected readout still violates a stabilizer, or if the logical
    # operator's parity (start value 0) is flipped.
    # Output: corrected_final_syndrome, logical_parity, logical_error_detected
    ######################################
    ######################################


    ############# Fill the code ##########


    ######################################
    ######################################
    _require_filled("7. Error Reporting", locals(), "corrected_final_syndrome", "logical_parity", "logical_error_detected")

    # --- Debug Printing ---
    if enable_debug_printing and logical_error_detected:
        print(f"--- DECODER INTERNAL DUMP (UE, basis {basis}) ---")
        print(f"Injected: group={injected_error_group}, data={injected_data_flip_index}, ancilla={injected_ancilla_flip_index}")
        print(f"Syndromes (rounds x ancillas):\n{syndromes}")
        print(f"Final syndrome from readout: {final_syndrome}")
        print(f"Defects (layers x ancillas):\n{defects}")
        print(f"Defect nodes: {defect_nodes}")
        print(f"Matching (edges): {sorted(matching)}")
        print(f"res_bits:           {np.array(res_bits)}")
        print(f"Corrected res_bits: {corrected_res_bits}")
        print(f"Logical parity: {logical_parity}")
        print("---------------------------------------")
    # --- [END DEBUG] ---


    if no_error_injected and not logical_error_detected:
        return 'NE' # No Error (No error injected, no logical error detected)
    elif not no_error_injected and not logical_error_detected:
        return 'CE' # Correctable Error (Error injected, no logical error detected)
    else:
        return 'UE' # Uncorrectable Error (Logical error detected, regardless of injection)
