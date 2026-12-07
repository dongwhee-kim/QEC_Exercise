from qiskit import QuantumCircuit
import sys

# def result_report_func(qc):
# [CHANGED 2026-12-07] New argument `basis`: read the data qubits out in the memory basis.
def result_report_func(qc, basis='Z'):
    d = next(reg for reg in qc.qregs if reg.name == 'd')
    cz = next(reg for reg in qc.qregs if reg.name == 'cz')
    cx = next(reg for reg in qc.qregs if reg.name == 'cx')
    sz = next(reg for reg in qc.cregs if reg.name == 'sz')
    sx = next(reg for reg in qc.cregs if reg.name == 'sx')
    res = next(reg for reg in qc.cregs if reg.name == 'res')

    # 'X' memory: H turns an X-basis readout into a Z-basis measurement
    if basis == 'X':
        qc.h(d)
    qc.measure(d, res)

    return
