import os
import sys
import subprocess

# [CHANGED 2026-12-07] Why this script changed
# The old version asked conda-forge for every package in ONE `conda install` command.
# `bposd` is not on conda-forge (PackagesNotFoundError), so conda cancelled the whole install and
# NOTHING was installed; the first error a learner then saw was "No module named 'qiskit_aer'".
# New flow:
#   Step 1 (conda-forge): Python 3.12, numpy, pip, and cairosvg (cairosvg needs the cairo C library,
#                         which conda-forge ships and pip does not).
#   Step 2 (pip, PyPI):   every other package, with pinned versions.
#   Step 3:               import check.
# The pinned versions were installed together and checked on 2026-12-07 (Linux aarch64, Python 3.12):
# the 01_Basic/004_Surface_Code Answer was reproduced with them.

# --- Script Configuration ---

# 1. Target Python version that is compatible with Qiskit
PYTHON_VERSION = "3.12"

# 2. Packages installed by conda (conda-forge)
CONDA_PACKAGES = [
    f"python={PYTHON_VERSION}",
    "numpy=1.26.4",
    "pip",
    "cairosvg",
]

# 3. Packages installed by pip (PyPI), pinned
PIP_PACKAGES = [
    "numpy==1.26.4",            # repeated here so that pip never upgrades numpy to 2.x
    "qiskit==2.3.0",
    "qiskit-aer==0.17.2",
    "qiskit-ibm-runtime==0.45.0",
    "matplotlib==3.10.8",
    "pylatexenc==2.10",
    "scipy==1.17.0",
    "tqdm==4.67.3",
    "networkx==3.6.1",
    "rustworkx==0.17.1",
    "stim==1.15.0",
    "sinter==1.15.0",
    "pymatching==2.3.1",
    "ldpc==2.4.1",
    "bposd==2.1",
]

# 4. Modules imported at the end to check the installation
CHECK_IMPORTS = "qiskit, qiskit_aer, matplotlib, scipy, tqdm, networkx, stim, sinter, pymatching, ldpc, bposd, cairosvg"

# [CHANGED 2026-12-07] Old configuration (one conda command for everything; fails on `bposd`):
# PACKAGES = [
#     "numpy<2.0",
#     "qiskit",
#     "matplotlib",
#     "pylatexenc",
#     "qiskit-aer",
#     "scipy",
#     "qiskit-ibm-runtime",
#     "tqdm",
#     "pymatching",
#     "rustworkx",
#     "networkx",
#     "stim",
#     "sinter",
#     "ldpc",
#     "cairosvg",
#     "bposd"
# ]

# --------------------------

def fail(message):
    print(f"\n\n--- 🚨 ERROR! ---")
    print(message)
    print("Aborting script.")
    sys.exit(1)

def run_command(command_list):
    """
    Executes a shell command and checks for errors.
    """
    # [CHANGED 2026-12-07] flush=True: when the output goes to a file, earlier messages appear before the
    # command's own output (otherwise Python buffers them and prints them at the end).
    # print(f"\n>>> Executing: {' '.join(command_list)}")
    print(f"\n>>> Executing: {' '.join(command_list)}", flush=True)
    try:
        # Run the command. check=True raises an error if the command fails.
        result = subprocess.run(command_list, check=True, text=True, encoding='utf-8')
        print(f"--- Success: {' '.join(command_list)} ---")
    except subprocess.CalledProcessError as e:
        fail(f"Command execution failed. (Exit Code: {e.returncode})\nCommand: {e.cmd}")
    except FileNotFoundError:
        fail(f"Command '{command_list[0]}' not found.\n"
             "Please ensure Conda is installed and you are in a Conda environment.")

def check_environment():
    """
    [ADDED 2026-12-07] Make sure the script changes the environment the user created, not the base
    environment, and that `python` belongs to that environment.
    """
    prefix = os.environ.get("CONDA_PREFIX")
    if not prefix:
        fail("No Conda environment is active. Run `conda activate [conda name]` first.")
    if os.environ.get("CONDA_DEFAULT_ENV") == "base" or os.path.isdir(os.path.join(prefix, "condabin")):
        fail("The base environment is active. Create your own environment first:\n"
             "  conda create --name [conda name]\n  conda activate [conda name]\n  conda install pip")
    if os.path.realpath(sys.prefix) != os.path.realpath(prefix):
        fail(f"`python` is not the Python of the active environment ({prefix}).\n"
             "Run `conda install pip` in the active environment first, then run this script again.")
    return prefix

def main():
    print("=========================================================")
    print("      Setting Up the Current Conda Environment      ")
    print("=========================================================")
    print("This script installs Python " + PYTHON_VERSION + " and all required packages")
    print("into the CURRENT (active) Conda environment. It takes a few minutes.")

    prefix = check_environment()
    conda_exe = os.environ.get("CONDA_EXE", "conda")
    if os.name == "nt":
        env_python = os.path.join(prefix, "python.exe")
    else:
        env_python = os.path.join(prefix, "bin", "python")

    # --- Step 1: Python and the packages that need non-Python libraries (conda-forge) ---
    run_command(
        [conda_exe, 'install', '-p', prefix, '-c', 'conda-forge', '--override-channels', '-y']
        + CONDA_PACKAGES
    )

    # --- Step 2: everything else (pip) ---
    # The environment's Python is now PYTHON_VERSION, so pip runs with that Python.
    run_command([env_python, '-m', 'pip', 'install'] + PIP_PACKAGES)

    # --- Step 3: import check ---
    run_command([env_python, '-c', f"import {CHECK_IMPORTS}; print('All packages import correctly.')"])

    # [CHANGED 2026-12-07] Old install step (one conda command for everything):
    # install_cmd = (
    #     ['conda', 'install', '-c', 'conda-forge', f'python={PYTHON_VERSION}']
    #     + PACKAGES
    #     + ['-y']
    # )
    # run_command(install_cmd)

    # --- Final success message ---
    print("\n\n================= ✅ Success! ===================")
    print(f"The current environment has been successfully updated.")
    print(f"Python is now {PYTHON_VERSION}.")
    print("All packages are installed.")
    print("\nYou can now proceed with your work in this environment.")
    print("=========================================================")

if __name__ == "__main__":
    main()
