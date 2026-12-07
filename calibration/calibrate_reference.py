"""
Local EDMD Reference Matrix Calibrator (Generates K_ref from sanitized access logs)
Usage: python calibration/calibrate_reference.py --log D:\nano-staging\sample_access.log --output matrices\K_ref.json
"""

import sys
import os
import json
import argparse
import numpy as np
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from engine.koopman_core import LOG_PATTERN, BASELINE_Z, edmd_lift, KoopmanEdgeEvaluator


def calibrate_from_log(log_path: str, output_path: str, ridge_alpha: float = 1e-2):
    dummy_model = {
        'matrix_K': np.eye(13).tolist(),
        'threshold_warning_p95': 0.25,
        'threshold_deception_p99': 1.25
    }
    tmp_model_path = output_path + '.init.tmp'
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(tmp_model_path, 'w', encoding='utf-8') as f:
        json.dump(dummy_model, f)

    extractor = KoopmanEdgeEvaluator(tmp_model_path)
    os.remove(tmp_model_path)

    X_list = []
    Y_list = []

    with open(log_path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            m = LOG_PATTERN.match(line.strip())
            if not m:
                continue
            d = m.groupdict()
            ip = d['ip']
            status = int(d['status'])
            n_bytes = int(d['bytes'])
            uri = d['uri']
            ua = d['ua']

            try:
                ts = datetime.strptime(d['time'], '%d/%b/%Y:%H:%M:%S %z').timestamp()
            except ValueError:
                continue

            prev_z = extractor.ip_memory[ip]['z'].copy() if ip in extractor.ip_memory else BASELINE_Z.copy()
            raw_psi = extractor.extract_psi(ip, ts, uri, status, n_bytes, ua, 'access')
            z_curr = edmd_lift(raw_psi)

            # Filter strictly benign human-paced transitions (speed <= 2.5 req/s, zero risk flags, HTTP 200/304)
            if (
                raw_psi[0] <= 2.5 and
                raw_psi[1] == 0.0 and raw_psi[2] == 0.0 and
                raw_psi[3] == 0.0 and raw_psi[4] == 0.0 and
                status in (200, 304)
            ):
                X_list.append(prev_z)
                Y_list.append(z_curr)

            extractor.ip_memory[ip] = {
                'ts': ts,
                'intent': raw_psi[5],
                'z': z_curr,
                'last_caught': 0.0,
                'regime': 'PASS_THROUGH',
                'delay_ms': 0
            }

    if len(X_list) < 20:
        raise RuntimeError(f"Insufficient benign human transitions found ({len(X_list)}). Need at least 20.")

    X = np.array(X_list, dtype=np.float64).T
    Y = np.array(Y_list, dtype=np.float64).T

    # Ridge-regularized EDMD: K = Y X^T (X X^T + alpha I)^{-1}
    G = X @ X.T + ridge_alpha * np.eye(13)
    A = Y @ X.T
    K_ref = A @ np.linalg.inv(G)

    residuals = [float(np.linalg.norm(Y[:, i] - (K_ref @ X[:, i]))) for i in range(X.shape[1])]
    p95 = min(float(np.percentile(residuals, 95)), 0.35)
    p99 = min(max(float(np.percentile(residuals, 99)) * 1.5, 1.25), 1.45)

    payload = {
        'model_type': 'Koopman-EDMD-13D-Reference',
        'calibration_samples': int(X.shape[1]),
        'threshold_warning_p95': round(p95, 6),
        'threshold_deception_p99': round(p99, 6),
        'matrix_K': np.round(K_ref, 8).tolist()
    }

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(payload, f, indent=2)

    print(f"[+] Calibrated K_ref from {X.shape[1]} human-paced transitions -> {output_path}")
    print(f"[+] Thresholds: P95={payload['threshold_warning_p95']} | P99 (Deception)={payload['threshold_deception_p99']}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Calibrate Reference Koopman Matrix K_ref')
    parser.add_argument('--log', required=True, help='Path to sanitized access.log')
    parser.add_argument('--output', default='matrices/K_ref.json', help='Output JSON path for K_ref')
    args = parser.parse_args()
    calibrate_from_log(args.log, args.output)