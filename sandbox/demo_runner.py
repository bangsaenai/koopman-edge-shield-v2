"""
Koopman Edge Shield V2 - Interactive Sandbox Simulation
Demonstrates real-time phase-space separation between Human, Crawler, and Scanner trajectories.
"""

import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from engine.koopman_core import KoopmanEdgeEvaluator

MODEL_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'matrices', 'K_ref.json'))


def run_simulation():
    evaluator = KoopmanEdgeEvaluator(MODEL_PATH, deterministic_seed=2026)
    base_ts = time.time()

    events = [
        ("HUMAN_USER_1", "192.0.2.10", base_ts, "/?fbclid=IwAR0_organic", 200, 4520, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0"),
        ("HUMAN_USER_1", "192.0.2.10", base_ts + 4.2, "/research", 200, 3810, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0"),
        ("SLOW_CRAWLER", "2001:db8::meta", base_ts + 10.0, "/meta.json", 200, 212, "facebookexternalhit/1.1"),
        ("SLOW_CRAWLER", "2001:db8::meta", base_ts + 42.0, "/meta.json", 200, 212, "facebookexternalhit/1.1"),
        ("WP_SCANNER",   "198.51.100.50", base_ts + 45.0, "/wp-login.php", 404, 162, "python-requests/2.31.0"),
        ("API_FLOOD_1",  "203.0.113.99", base_ts + 50.00, "/api/vote", 429, 29, "Python/3.13 aiohttp/3.11.16"),
        ("API_FLOOD_2",  "203.0.113.99", base_ts + 50.05, "/api/vote", 429, 29, "Python/3.13 aiohttp/3.11.16"),
        ("API_FLOOD_3",  "203.0.113.99", base_ts + 50.10, "/api/vote", 429, 29, "Python/3.13 aiohttp/3.11.16"),
    ]

    print("=" * 88)
    print(" KOOPMAN EDGE SHIELD V2 - DETERMINISTIC L7 SANDBOX SIMULATION")
    print("=" * 88)

    for label, ip, ts, uri, status, n_bytes, ua in events:
        t0 = time.perf_counter()
        res = evaluator.evaluate_event(ip, ts, uri, status, n_bytes, ua)
        calc_ms = (time.perf_counter() - t0) * 1000.0
        print(
            f"[{label:<12}] Status={res['status']:<6} | "
            f"Residual={res['residual']:>7.3f} | Regime={res['regime']:<16} | "
            f"Delay={res['delay_ms']:>4}ms | Calc={calc_ms:>5.3f}ms | URI={uri}"
        )

    print("=" * 88)
    print("[+] Sandbox verification complete. Zero black-box heuristics used.")


if __name__ == '__main__':
    run_simulation()