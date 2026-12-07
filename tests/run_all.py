"""
One-Command Verification Suite for Koopman Edge Shield V2
Usage: python tests/run_all.py
"""

import subprocess
import sys
import os

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def main():
    print("=" * 72)
    print(" KOOPMAN EDGE SHIELD V2 - AUTOMATED VERIFICATION SUITE")
    print("=" * 72)

    # 1. Run Cross-Architecture & Behavioral Parity Tests
    res_test = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "tests/test_parity.py", "-v"],
        cwd=ROOT_DIR
    )
    if res_test.returncode != 0:
        sys.exit(res_test.returncode)

    print("\n" + "-" * 72)
    # 2. Run Live L7 Phase-Space Simulation
    res_sim = subprocess.run(
        [sys.executable, "sandbox/demo_runner.py"],
        cwd=ROOT_DIR
    )
    sys.exit(res_sim.returncode)


if __name__ == "__main__":
    main()