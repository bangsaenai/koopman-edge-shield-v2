"""
Cross-Architecture & Behavioral Parity Test Suite (ARM64 Jetson Nano <-> x86_64)
Run: pytest tests/test_parity.py -v
"""

import os
import sys
import time
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from engine.koopman_core import KoopmanEdgeEvaluator

MODEL_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'matrices', 'K_ref.json'))


def test_human_trajectory_passes():
    """Verify legitimate human browsing (including marketing query params) passes with zero friction."""
    evaluator = KoopmanEdgeEvaluator(MODEL_PATH, deterministic_seed=42)
    base_ts = 1733550000.0

    # Step 1: Human clicks a link from social media with fbclid
    res1 = evaluator.evaluate_event(
        ip='192.0.2.10',
        ts=base_ts,
        uri='/?fbclid=IwAR0xyz123_legit_user',
        status=200,
        n_bytes=4520,
        ua='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36'
    )
    assert res1['status'] == 'CLEAN'
    assert res1['regime'] in ('PASS_THROUGH', 'SOFT_DRIFT')

    # Step 2: Human reads page for 4.5 seconds and navigates to /about
    res2 = evaluator.evaluate_event(
        ip='192.0.2.10',
        ts=base_ts + 4.5,
        uri='/about',
        status=200,
        n_bytes=3100,
        ua='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36'
    )
    assert res2['status'] == 'CLEAN'
    assert res2['regime'] == 'PASS_THROUGH'
    assert res2['delay_ms'] == 0

def test_low_and_slow_crawler_caught():
    """Verify slow, periodic automated crawler (Meta/scraper pattern) is trapped in Tarpit."""
    evaluator = KoopmanEdgeEvaluator(MODEL_PATH, deterministic_seed=42)
    base_ts = 1733551000.0

    # Simulate periodic low-and-slow probing (32-second intervals targeting metadata/root)
    uris = ['/', '/meta.json', '/meta.json', '/']
    results = []
    for i, uri in enumerate(uris):
        res = evaluator.evaluate_event(
            ip='2001:db8:85a3::8a2e:370:7334',
            ts=base_ts + (i * 32.0),
            uri=uri,
            status=200,
            n_bytes=212,
            ua='facebookexternalhit/1.1'
        )
        results.append(res)

    # Confirm the crawler transitions into CAUGHT (ACTIVE_DECEPTION / TARPIT_ENGAGED)
    assert any(r['status'] == 'CAUGHT' for r in results)
    caught_res = [r for r in results if r['status'] == 'CAUGHT'][-1]
    assert caught_res['regime'] in ('ACTIVE_DECEPTION', 'TARPIT_ENGAGED')
    assert caught_res['delay_ms'] >= 150


def test_vulnerability_scanner_and_api_flood_caught():
    """Verify immediate containment of /wp-login.php probes and rapid API floods."""
    evaluator = KoopmanEdgeEvaluator(MODEL_PATH, deterministic_seed=42)
    base_ts = 1733552000.0

    # 1. Classic WordPress scanner probe
    scan_res = evaluator.evaluate_event(
        ip='198.51.100.50',
        ts=base_ts,
        uri='/wp-login.php',
        status=404,
        n_bytes=162,
        ua='python-requests/2.31.0'
    )
    assert scan_res['status'] == 'CAUGHT'
    assert scan_res['regime'] == 'TARPIT_ENGAGED'
    assert scan_res['residual'] > 2.5

    # 2. Rapid burst API flood (4 requests in 0.2 seconds)
    burst_res = None
    for step in range(4):
        burst_res = evaluator.evaluate_event(
            ip='203.0.113.99',
            ts=base_ts + (step * 0.05),
            uri='/api/vote',
            status=429,
            n_bytes=29,
            ua='Python/3.13 aiohttp/3.11.16'
        )
    assert burst_res['status'] == 'CAUGHT'
    assert burst_res['regime'] == 'TARPIT_ENGAGED'
    assert burst_res['delay_ms'] >= 400


def test_sub_millisecond_latency():
    """Verify core evaluation speed meets < 1.0 ms deterministic edge budget."""
    evaluator = KoopmanEdgeEvaluator(MODEL_PATH, deterministic_seed=42)
    base_ts = 1733553000.0

    # Warm-up
    evaluator.evaluate_event('192.0.2.55', base_ts, '/', 200, 1024, 'Mozilla/5.0 (X11; Linux x86_64)')

    start = time.perf_counter()
    iterations = 1000
    for i in range(iterations):
        evaluator.evaluate_event(
            ip='192.0.2.55',
            ts=base_ts + (i * 3.0),
            uri='/',
            status=200,
            n_bytes=1024,
            ua='Mozilla/5.0 (X11; Linux x86_64)'
        )
    avg_ms = ((time.perf_counter() - start) * 1000.0) / iterations
    print(f"\n[*] Average Core Evaluation Latency: {avg_ms:.4f} ms/req ({1000.0/avg_ms:,.0f} req/sec)")
    assert avg_ms < 1.0