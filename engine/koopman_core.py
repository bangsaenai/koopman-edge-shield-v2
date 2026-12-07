"""
Koopman Edge Shield V2 - Core Dynamical Evaluation Engine (Open-Core Reference)
Licensed under GNU AGPLv3. See LICENSE and LICENSING.md for details.
"""

import re
import json
import random
import numpy as np
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

MAX_LOG_URI_LEN = 128

TRACKING_PARAMS = {
    'fbclid', 'gclid', 'ttclid', 'igshid', 'mc_cid', 'mc_eid',
    'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'
}

GENERIC_SENSITIVE_KW = [
    'wp-', 'xmlrpc', '.env', 'admin', 'config',
    'phpmyadmin', 'etc/passwd', 'rest_route', '../', '%2e%2e', '%c0%ae'
]

GENERIC_BOT_AGENTS = [
    'undici', 'python', 'curl', 'go-http', 'masscan', 'nuclei',
    'aiohttp', 'httpx', 'externalhit', 'crawler', 'spider', 'bot/'
]

LOG_PATTERN = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<uri>\S+) \S+" '
    r'(?P<status>\d{3}) (?P<bytes>\d+) '
    r'"(?P<referer>[^"]*)" "(?P<ua>[^"]*)"'
)


def normalize_uri_for_koopman(raw_uri: str) -> str:
    """Strip benign marketing/tracking parameters prior to Koopman state lifting."""
    try:
        _, _, path, query, _ = urlsplit(raw_uri)
        if not query:
            return path
        clean_params = [
            (k, v) for k, v in parse_qsl(query, keep_blank_values=True)
            if k.lower() not in TRACKING_PARAMS
        ]
        clean_query = urlencode(clean_params)
        return urlunsplit(('', '', path, clean_query, ''))
    except Exception:
        return raw_uri[:MAX_LOG_URI_LEN]


def edmd_lift(raw_psi: np.ndarray) -> np.ndarray:
    """13-Dimensional Polynomial Observable Lifting Function psi(x)."""
    norm_psi = np.array([
        np.log1p(raw_psi[0]) / 3.0,
        raw_psi[1] * 2.5,
        raw_psi[2] * 3.0,
        raw_psi[3] * 1.5,
        raw_psi[4] * 2.5,
        np.log1p(raw_psi[5]) * 2.0
    ], dtype=np.float64)
    s, p, q, a, t, c = norm_psi
    return np.array([
        1.0, s, p, q, a, t, c,
        s * p, s * q, p * a, q * a, c * s, c ** 2
    ], dtype=np.float64)


BASELINE_Z = edmd_lift(np.array([1.0 / 10.05, 0.0, 0.0, 0.0, 0.0, 0.0], dtype=np.float64))


class KoopmanEdgeEvaluator:
    """Domain-agnostic Koopman Operator L7 trajectory evaluator."""

    def __init__(self, model_path: str, whitelist_ips=None, deterministic_seed=None):
        with open(model_path, 'r', encoding='utf-8') as f:
            model = json.load(f)

        self.K = np.array(model['matrix_K'], dtype=np.float64)
        self.p95_thresh = float(model['threshold_warning_p95'])
        self.p99_thresh = float(model['threshold_deception_p99'])
        self.whitelist_ips = set(whitelist_ips or ['127.0.0.1'])
        self.ip_memory = {}
        self.rng = random.Random(deterministic_seed)

    def extract_psi(self, ip: str, ts: float, raw_uri: str, status: int,
                    n_bytes: int, ua: str, source: str = 'access') -> np.ndarray:
        clean_uri = normalize_uri_for_koopman(raw_uri)
        parsed = urlsplit(clean_uri)
        path = parsed.path.lower()
        query = parsed.query.lower()
        uri_low = clean_uri.lower()
        ua_low = ua.lower()

        prev = self.ip_memory.get(ip)
        dt = (ts - prev['ts']) if prev else 10.0
        dt = max(dt, 0.001)

        # 1. Request Velocity (f1_speed)
        f1_speed = 1.0 / (dt + 0.05)
        if path == '/' and dt > 2.0 and not any(k in query for k in ['rest_route', 'author=', 'wp-', '../']):
            f1_speed = min(f1_speed, 0.25)

        # 2. Path & Payload Risk (f2_path_risk)
        f2_path_risk = 1.0 if (
            any(k in path for k in GENERIC_SENSITIVE_KW) or
            any(k in query for k in GENERIC_SENSITIVE_KW)
        ) else 0.0

        # 3. Query Anomaly (f3_query_anom)
        f3_query_anom = 0.0
        if (
            any(k in query for k in ['rest_route', 'author=', 'union', 'select', 'eval(', '../'])
            or '"' in clean_uri or '%0d' in uri_low or '%09' in uri_low or len(clean_uri) > 120
        ):
            f3_query_anom = 1.0
        elif query:
            f3_query_anom = 0.4

        # 4. Automation / Non-Browser Signature (f4_auto)
        f4_auto = 1.0 if (any(b in ua_low for b in GENERIC_BOT_AGENTS) or ua_low == 'mozilla/5.0') else 0.0

        # 5. Edge / Honeypot Trap Trigger (f5_trap)
        f5_trap = 1.0 if (source == 'honeypot' or status in (413, 429, 444, 503)) else 0.0

        # 6. Cumulative Intent Memory (f6_intent)
        prev_intent = prev['intent'] if prev else 0.0
        instant_threat = (
            (0.3 * min(f1_speed / 20.0, 1.0)) +
            (0.3 * f2_path_risk) +
            (0.2 * f3_query_anom) +
            (0.35 * f5_trap)
        )
        decay = 0.96 ** min(dt, 120.0)
        curr_intent = round((prev_intent * decay) + instant_threat, 4)

        return np.array([f1_speed, f2_path_risk, f3_query_anom, f4_auto, f5_trap, curr_intent], dtype=np.float64)

    def decide_action(self, residual: float, raw_psi: np.ndarray, is_sticky: bool):
        speed, path_risk, query_anom, auto, trap_hit, cum_intent = raw_psi

        if is_sticky and cum_intent > 0.6:
            tarpit_ms = min(int(500 + (cum_intent * 180) + self.rng.randint(100, 350)), 3000)
            return 'TARPIT_ENGAGED', tarpit_ms, 'CAUGHT'

        if residual <= self.p95_thresh:
            return 'PASS_THROUGH', 0, 'CLEAN'
        if residual <= self.p99_thresh:
            return 'SOFT_DRIFT', self.rng.randint(45, 180), 'CLEAN'

        if speed > 5.0 or path_risk > 0 or query_anom > 0 or trap_hit > 0 or cum_intent > 1.2:
            tarpit_ms = min(int(400 + (cum_intent * 150) + self.rng.randint(50, 300)), 2500)
            return 'TARPIT_ENGAGED', tarpit_ms, 'CAUGHT'

        return 'ACTIVE_DECEPTION', self.rng.randint(150, 450), 'CAUGHT'

    def evaluate_event(self, ip: str, ts: float, uri: str, status: int,
                       n_bytes: int, ua: str, source: str = 'access') -> dict:
        if ip in self.whitelist_ips:
            return {'status': 'WHITELISTED', 'residual': 0.0, 'regime': 'PASS_THROUGH', 'delay_ms': 0}

        raw_psi = self.extract_psi(ip, ts, uri, status, n_bytes, ua, source)
        z_curr = edmd_lift(raw_psi)

        if ip in self.ip_memory:
            z_pred = self.K @ self.ip_memory[ip]['z']
            prev_caught_ts = self.ip_memory[ip].get('last_caught', 0.0)
        else:
            z_pred = self.K @ BASELINE_Z
            prev_caught_ts = 0.0

        residual = float(np.linalg.norm(z_curr - z_pred))
        is_sticky = (ts - prev_caught_ts) < 600.0 and prev_caught_ts > 0
        regime, delay_ms, binary_status = self.decide_action(residual, raw_psi, is_sticky)
        caught = (binary_status == 'CAUGHT')

        self.ip_memory[ip] = {
            'ts': ts,
            'intent': raw_psi[5],
            'z': z_curr,
            'last_caught': ts if caught else prev_caught_ts,
            'regime': regime,
            'delay_ms': delay_ms
        }

        return {
            'status': binary_status,
            'residual': round(residual, 6),
            'regime': regime,
            'delay_ms': delay_ms
        }