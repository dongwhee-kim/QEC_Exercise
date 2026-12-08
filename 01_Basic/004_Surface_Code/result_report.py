from qiskit import QuantumCircuit
import sys

def result_report_func(qc, basis='Z'):
    d = next(reg for reg in qc.qregs if reg.name == 'd')
    cz = next(reg for reg in qc.qregs if reg.name == 'cz')
    cx = next(reg for reg in qc.qregs if reg.name == 'cx')
    sz = next(reg for reg in qc.cregs if reg.name == 'sz')
    sx = next(reg for reg in qc.cregs if reg.name == 'sx')
    res = next(reg for reg in qc.cregs if reg.name == 'res')

    # Measure every data qubit into `res`, in the memory basis (`basis` is 'Z' or 'X').
    # The simulator measures in the Z basis only: how do you read out in the X basis?
    ######################################
    ######################################


    ############# Fill the code ##########


    ######################################
    ######################################

    return
