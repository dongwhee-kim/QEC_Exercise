# [CHANGED 2026-12-07] Unused imports commented out (qiskit_ibm_runtime is not needed to run this module).
# from qiskit_aer.noise import NoiseModel
# from qiskit_ibm_runtime.fake_provider import FakeManilaV2
from qiskit_aer import AerSimulator
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister, transpile

from tqdm import tqdm
import random
import numpy as np
import generate_circuit
import error_injection
import syndrome_extraction
import result_report
import error_correction

# [ADDED 2026-12-07] Two memory experiments.
# One experiment can only check ONE logical operator:
#   basis 'Z': start in |0_L>, read out in the Z basis -> catches logical X errors
#   basis 'X': start in |+_L>, read out in the X basis -> catches logical Z errors
# Every trial runs both, and a trial fails (UE) if either experiment ends in a logical error.
BASES = ['Z', 'X']

def combine_status(statuses):
    if 'UE' in statuses:
        return 'UE'
    return statuses[0] # same injected error in both experiments -> both 'NE' or both 'CE'

# [ADDED 2026-12-07] Syndrome check (see the docstring).
def syndrome_check(simulator, num_rounds):
    """
    Step check before the Monte-Carlo tests: inject ONE known error and print the syndrome history.
    The single error test cannot catch a wrong stabilizer circuit on its own (e.g., a reversed CNOT in
    the X-stabilizer circuit makes every X syndrome 0, and the final readout still corrects one error),
    so compare these rows with the expected ones:
      memory Z, X error on d[4] before round 1 -> sz rows: 000000, 010100, 010100 (c_z[1], c_z[3])
      memory X, Z error on d[4] before round 1 -> sx rows: 000000, 011000, 011000 (c_x[1], c_x[2])
    Each row lists ancillas 0..5 from left to right.
    """
    for basis, error_type, reg_name in [('Z', 'X', 'sz'), ('X', 'Z', 'sx')]:
        qc = generate_circuit.generate_circuit_func(basis)
        qc.barrier()
        for round_idx in range(num_rounds):
            if round_idx == 1:
                error_injection.error_injection_single_qubit_error_func(qc, 4, error_type)
            syndrome_extraction.syndrome_extraction_func(qc, round_idx)
        result_report.result_report_func(qc, basis)
        measured_string = list(simulator.run(qc, shots=1).result().get_counts().keys())[0]
        sx_string, sz_string, res_string = measured_string.split(" ")  # Qiskit order: 'sx sz res'
        bits = (sx_string if reg_name == 'sx' else sz_string)[::-1]  # index 0 first
        rows = [bits[6 * r: 6 * r + 6] for r in range(num_rounds)]
        print(f"Memory-{basis}, {error_type} error on d[4] before round 1 -> {reg_name} per round: {', '.join(rows)}")

def main():
    # [ADDED 2026-12-07] Fixed seed so that the Answer in README.md can be reproduced exactly.
    # All injected errors come from Python's `random`; AerSimulator's own randomness only affects the
    # round-0 outcomes of the stabilizer type that the decoder does not use in that experiment.
    random.seed(2026)

    # 0. Setup (weight = -ln(p))
    d=3 # code distance
    error_report = {'NE':0, 'CE':0, 'UE':0} # No Error (NE) / Correctable Error (CE) / Uncorrectable Error (UE)
    # simulator = AerSimulator()
    # [CHANGED 2026-12-07] Every gate here (H, CNOT, X, Z, measure, reset) is a Clifford gate, so the
    # stabilizer method simulates all 25 qubits in about 10 ms per run. With the default setting,
    # transpile() merged an injected Y error (X then Z) into one 'u3' gate and Aer fell back to the
    # 25-qubit statevector method (about 20 s per run).
    simulator = AerSimulator(method='stabilizer')
    num_data_qubits = 13
    num_x_ancillas = 6
    num_z_ancillas = 6
    # num_trials = 100 # Monte-Carlo Simulation
    # [CHANGED 2026-12-07] With seed 2026, 100 random trials injected only 66 of the 171 distinct single
    # errors (13 data qubits x X/Z/Y x 3 rounds, 6 ancilla indices x X/Z/Y x 3 rounds); 1,000 missed 4;
    # 10,000 inject all 171 at least once (counted by replaying the seed-2026 draws).
    num_trials = 10000
    num_rounds = 3  # syndrome extraction round
    # Error Model
    prob_data_x = 0.001  # For Z-Decoding Graph (Space)
    prob_data_z = 0.001  # For X-Decoding Graph (Space)
    prob_meas_z = 0.01  # For Z-Decoding Graph (Time)
    prob_meas_x = 0.01  # For X-Decoding Graph (Time)

    Error_Data_Cases = [None, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
    Error_Ancilla_Cases = [None, 0, 1, 2, 3, 4, 5]
    Error_Group = ['Data', 'Measurement']
    Error_Types = ['X','Z','Y']

    print("--- Surface Code Monte Carlo Test (d=3) ---")
    # print(f"Using {num_rounds} syndrome rounds.")
    # [CHANGED 2026-12-07] Accurate term: QEC round (= one syndrome extraction round).
    print(f"Using {num_rounds} QEC rounds.")

    print("--- Error Model (Probabilities) ---")
    print(f"Data X-Error (p_data_x):   {prob_data_x} (Weight: {-np.log(prob_data_x):.3f})")
    print(f"Data Z-Error (p_data_z):   {prob_data_z} (Weight: {-np.log(prob_data_z):.3f})")
    print(f"Z-Meas Error (p_meas_z):  {prob_meas_z} (Weight: {-np.log(prob_meas_z):.3f})")
    print(f"X-Meas Error (p_meas_x):  {prob_meas_x} (Weight: {-np.log(prob_meas_x):.3f})")
    
    # 1-1. Generate Z_Decoding Graph (ZZ) with weight (Constant setup)
    start_index_z_graph = [0, 0, 1, 2, 2, 3, 4]
    end_index_z_graph = [1, 2, 3, 3, 4, 5, 5]
    spatial_edges_z = list(zip(start_index_z_graph, end_index_z_graph))

    # 1-2. Generate X_Decoding Graph (XX) with weight (Constant setup)
    start_index_x_graph = [0, 0, 1, 1, 2, 3, 4]
    end_index_x_graph = [1, 3, 2, 4, 5, 4, 5]
    spatial_edges_x = list(zip(start_index_x_graph, end_index_x_graph))
    
    # [ADDED 2026-12-07] Syndrome check before the Monte-Carlo tests
    print("\n--- Syndrome Check (one known error) ---")
    syndrome_check(simulator, num_rounds)

    print(f"\n--- Test Correction Capabiliy (Single Error Injection) ---")
    print(f"Running {num_trials} trials for single error correction capability.")

    # Monte-Carlo Start (Single Error Test)
    for trial_num in tqdm(range(num_trials), desc="Running Single Error Test"):

        # 2. Error Injection (Single specific error)
        # [CHANGED 2026-12-07] The error is chosen once per trial and injected in BOTH memory experiments.
        data_flip_index = random.choice(Error_Data_Cases)
        ancilla_flip_index = random.choice(Error_Ancilla_Cases)
        error_group = random.choice(Error_Group)
        error_type = random.choice(Error_Types)
        # [ADDED 2026-12-07] The round the error happens in. The previous version tested round 0 only,
        # so errors in the last round (which the decoder handled wrongly) were never tested.
        error_round = random.randrange(num_rounds)

        statuses = []
        for basis in BASES:
            # 1. Generate Surface Code Layout (Fresh circuit for each trial)
            # qc_main = generate_circuit.generate_circuit_func()
            qc_main = generate_circuit.generate_circuit_func(basis)
            # qc_main.initialize(0, qc_main.qregs[0])
            # [CHANGED 2026-12-07] initialize() removed: qubits already start in |0>, and initialize()
            # makes AerSimulator use the statevector method on 25 qubits (about 175x slower than the
            # stabilizer method it picks for this all-Clifford circuit).
            qc_main.barrier()

            # if error_group == 'Data':
            #     error_injection.error_injection_single_qubit_error_func(qc_main, data_flip_index, error_type)
            # [CHANGED 2026-12-07] Data error is injected inside the round loop, right before round `error_round`.

            # 3. Error Detection
            for round_idx in range(num_rounds):
                if error_group == 'Data' and round_idx == error_round:
                    error_injection.error_injection_single_qubit_error_func(qc_main, data_flip_index, error_type)
                syndrome_extraction.syndrome_extraction_func(qc_main, round_idx)

            # 4. Result report
            # result_report.result_report_func(qc_main)
            result_report.result_report_func(qc_main, basis)

            # 5. Run Simulator
            # trans_qc_main = transpile(qc_main, simulator)
            # result = simulator.run(trans_qc_main, shots=1).result()
            # [CHANGED 2026-12-07] No transpile(): Aer runs these gates directly, and transpile() took
            # about 1 s per circuit (100x the simulation itself).
            result = simulator.run(qc_main, shots=1).result()
            counts = result.get_counts()
            measured_string = list(counts.keys())[0]

            # 6. Post-Process -> Measurement Error Injection (Single specific error)
            if error_group == 'Measurement':
                measured_string = error_injection.post_process_measurement_error_func(
                    measured_string, ancilla_flip_index, error_type,
                    # round_idx=0, # Single error test only injects at R0
                    round_idx=error_round, # [CHANGED 2026-12-07] any round
                    num_z_ancillas=num_z_ancillas,
                    num_x_ancillas=num_x_ancillas
                )

            # 7. Error Correction (MWPM, using Decoding Graph) and Reporting
            status = error_correction.run_error_correction_and_reporting(
                measured_string=measured_string,
                num_rounds=num_rounds,
                num_data_qubits=num_data_qubits,
                num_x_ancillas=num_x_ancillas,
                num_z_ancillas=num_z_ancillas,
                spatial_edges_z=spatial_edges_z,
                spatial_edges_x=spatial_edges_x,
                prob_data_x=prob_data_x,
                prob_data_z=prob_data_z,
                prob_meas_z=prob_meas_z,
                prob_meas_x=prob_meas_x,
                injected_error_group=error_group,
                injected_data_flip_index=data_flip_index,
                injected_ancilla_flip_index=ancilla_flip_index,
                basis=basis
            )
            statuses.append(status)

        # error_report[status] += 1
        error_report[combine_status(statuses)] += 1
    # Monte-Carlo End (Single Error Test)

    print("\n--- Final Correction Report (Single Error Test) ---")
    print(f"Total Trials: {num_trials}")
    print(f"Results: {error_report}")
    success_rate = (error_report['NE'] + error_report['CE']) / num_trials * 100
    failure_rate = error_report['UE'] / num_trials * 100
    print(f"Success Rate (NE + CE): {success_rate:.2f}%")
    print(f"Failure Rate (UE): {failure_rate:.2f}%")


    # --- [LER Test Start] ---
    # [ADDED 2026-12-07] The LER test uses its own error model. At the rates above (0.001 / 0.01) a
    # logical error happens about once per 8,000 trials per experiment (Stim + PyMatching: 1.4e-4 / 1.1e-4),
    # far too rare to count in a short run. Every error rate is raised to 0.01, so 3,000 trials per
    # experiment give about 30 logical errors. The decoder weights (-ln p) follow the same rates.
    # num_trials = 3000
    # [CHANGED 2026-12-07] 10,000 trials per experiment give about 100 logical errors, a statistical
    # uncertainty of about 10% on the LER (3,000 gave about 30, about 18%).
    num_trials = 10000
    prob_data_x = 0.01
    prob_data_z = 0.01
    prob_meas_z = 0.01
    prob_meas_x = 0.01

    print("\n--- Test Logical Error Rate (LER) (d=3) ---")
    print(f"Running {num_trials} trials with probabilistic errors.")
    # print(f"Using {num_rounds} syndrome rounds.")
    # [CHANGED 2026-12-07] Accurate term: QEC round (= one syndrome extraction round).
    print(f"Using {num_rounds} QEC rounds.")
    print(f"Error model for the LER test: p_data_x = p_data_z = {prob_data_x}, p_meas_z = p_meas_x = {prob_meas_z}")

    # error_report_ler = {'NE':0, 'CE':0, 'UE':0} # Reset report for LER test
    # [CHANGED 2026-12-07] One report per memory experiment (basis). Each basis is its own experiment
    # with its own random errors, like two separate runs on hardware.
    error_report_ler = {basis: {'NE':0, 'CE':0, 'UE':0} for basis in BASES}

    for trial_num, basis in tqdm([(t, b) for t in range(num_trials) for b in BASES], desc="Running LER Test"):

        # 1. Generate Surface Code Layout (Fresh circuit)
        # qc_ler = generate_circuit.generate_circuit_func()
        # Initialize in |0_L> state
        # qc_ler.initialize(0, qc_ler.qregs[0])
        # [CHANGED 2026-12-07] |0_L> (basis 'Z') or |+_L> (basis 'X'); initialize() removed (see above)
        qc_ler = generate_circuit.generate_circuit_func(basis)
        qc_ler.barrier()

        # 2. Error Injection & Detection (Per Round)
        for round_idx in range(num_rounds):
            # Inject probabilistic data qubit errors (X, Z) BEFORE syndrome measurement
            error_injection.error_injection_logical_error_rate_func(
                qc_ler, 
                num_data_qubits, 
                prob_data_x, 
                prob_data_z
            )
            
            # Run syndrome extraction circuit for this round
            syndrome_extraction.syndrome_extraction_func(qc_ler, round_idx)
            
            # Note: Measurement errors are injected *after* simulation

        # 3. Final data qubit measurement
        # result_report.result_report_func(qc_ler)
        result_report.result_report_func(qc_ler, basis)

        # 4. Run Simulator
        # trans_qc_ler = transpile(qc_ler, simulator)
        # result_ler = simulator.run(trans_qc_ler, shots=1).result()
        # [CHANGED 2026-12-07] No transpile() (see the single error test above)
        result_ler = simulator.run(qc_ler, shots=1).result() 
        counts_ler = result_ler.get_counts()
        measured_string_ler = list(counts_ler.keys())[0]

        # 5. Post-Process -> Inject Probabilistic Measurement Errors (All rounds)
        measured_string_with_meas_errors = error_injection.post_process_ler_measurement_errors(
            measured_string_ler,
            num_rounds,
            num_x_ancillas,
            num_z_ancillas,
            prob_meas_x,
            prob_meas_z
        )

        # 6. Error Correction (MWPM) and Reporting
        # For LER test, we don't have a *single* known injected error,
        # so we pass 'None' for the injection details.
        status_ler = error_correction.run_error_correction_and_reporting(
            measured_string=measured_string_with_meas_errors,
            num_rounds=num_rounds,
            num_data_qubits=num_data_qubits,
            num_x_ancillas=num_x_ancillas,
            num_z_ancillas=num_z_ancillas,
            spatial_edges_z=spatial_edges_z,
            spatial_edges_x=spatial_edges_x,
            prob_data_x=prob_data_x,
            prob_data_z=prob_data_z,
            prob_meas_z=prob_meas_z,
            prob_meas_x=prob_meas_x,
            injected_error_group=None, # Not tracking a single injected error
            injected_data_flip_index=None,
            injected_ancilla_flip_index=None,
            basis=basis
        )

        # error_report_ler[status_ler] += 1
        error_report_ler[basis][status_ler] += 1
    # LER Monte-Carlo End

    print("\n--- LER Test Final Report ---")
    print(f"Total Trials: {num_trials}")
    # print(f"Results: {error_report_ler}")

    # Calculate LER
    # LER is the probability that an uncorrectable error (UE) occurred.
    # ler = error_report_ler['UE'] / num_trials
    # print(f"Logical Error Rate (LER) (UE / Trials): {ler:.6f}")

    # success_rate_ler = (error_report_ler['NE'] + error_report_ler['CE']) / num_trials * 100
    # print(f"Success Rate (NE + CE): {success_rate_ler:.2f}%")
    # print(f"Failure Rate (UE): {100.0 - success_rate_ler:.2f}%")
    # [CHANGED 2026-12-07] LER per memory experiment, and their average
    for basis in BASES:
        ler = error_report_ler[basis]['UE'] / num_trials
        print(f"Memory-{basis} results: {error_report_ler[basis]} -> LER_{basis} (UE / Trials): {ler:.4f}")
    ler_avg = sum(error_report_ler[b]['UE'] for b in BASES) / (len(BASES) * num_trials)
    print(f"Average LER over both experiments: {ler_avg:.4f}")
    # --- [⭐️ LER Test End ⭐️] ---


if __name__ == '__main__': 
    main()