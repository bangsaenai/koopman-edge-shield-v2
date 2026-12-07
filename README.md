# Koopman Edge Shield V2

**Deterministic, White-Box Dynamical Layer 7 Defense on 15W Edge Hardware**

[![License: AGPL v3](https://img.shields.io/badge/License-AGPLv3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![Architecture: ARM64 | x86_64](https://img.shields.io/badge/Architecture-ARM64%20%7C%20x86__64-green.svg)](#reproducibility--cross-architecture-parity)
[![Prior Art: USPTO #63/959,937](https://img.shields.io/badge/Prior%20Art-USPTO%20%2363%2F959%2C937-orange.svg)](LICENSING.md)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24925644.svg)](https://doi.org/10.5281/zenodo.24925644)

**Koopman Edge Shield V2** is a physics-informed, white-box Layer 7 security engine designed to run locally on constrained edge hardware (such as a 15W NVIDIA Jetson Nano). Instead of relying on stateless regex rules, expensive Cloud WAFs, or privacy-invasive CAPTCHAs, it lifts sequential HTTP session behaviors into a linear **Koopman Operator** phase space ($\mathbf{z}_{t+1} = \mathbf{K}\mathbf{z}_t$) to detect and contain automated bots, scrapers, and multi-step adversarial probes in real time.

---

## Core Capabilities & Proven Metrics

* **White-Box Mathematical Explainability:** Every decision is governed by an instantaneous prediction residual $r_{i,t} = \Vert{}\mathbf{z}_{t+1} - \mathbf{K}\mathbf{z}_t\Vert{}_2$â€”zero black-box neural networks, zero opaque heuristics.
* **Sub-Millisecond Core Evaluation:** `0.50 ms` core matrix evaluation latency (`1â€“8 ms` end-to-end under concurrent socket tarpit contention on 15W Jetson Nano), sustaining **4,635 req/sec** with **0.00% false positives** on legitimate human traffic.
* **Progressive Multi-Regime Containment:**
  * **Human Manifold ($r_{i,t} < 0.20$):** Zero-friction pass-through. No CAPTCHAs, no tracking cookies.
  * **Active Deception ($1.50 \le r_{i,t} < 2.50$):** Low-latency behavioral probing and synthetic payload deception (`175â€“425 ms`).
  * **Asymmetric Socket Tarpit ($r_{i,t} \ge 2.50$):** Traps confirmed bots, vulnerability scanners, and unauthorized crawlers at the OS socket layer (`500â€“2500 ms` per step, 10-minute progressive lockdown).
* **Open Web Sovereignty Mission:** Built to empower independent publishers, researchers, and public-interest infrastructure to defend against automated data harvesting without surrendering privacy or autonomy to centralized cloud monopolies.

---

## Research Lineage & Open Prior Art

This reference implementation represents the culmination of a year-long open research progression:
1. **January 2026 (Theoretical Foundation):** *Koopman-Kalman Safeguard* published on Authorea, establishing operator-theoretic control over non-linear dynamical systems.
2. **January 14, 2026 (IP Shield):** Filed under **U.S. Provisional Patent Application No. 63/959,937**, dedicated as **Irrevocable Open Prior Art** upon this release to protect the open-source ecosystem.
3. **October 2026 (Multi-Turn Containment):** *Multi-Turn Intent Containment* published on Zenodo.
4. **December 10, 2026 (Edge Hardware Validation):** *Koopman Edge Shield V2* reference architecture, benchmark dataset, and live adversarial telemetry released on Zenodo and GitHub.

---

## Repository Structure

```text
koopman-edge-shield-v2/
â”œâ”€â”€ LICENSE                  # GNU Affero General Public License v3.0
â”œâ”€â”€ LICENSING.md             # Dual-Licensing (AGPLv3 vs. Commercial) & Prior Art Notice
â”œâ”€â”€ CONTRIBUTING.md          # Reference Release Policy (Issues Only / No External PRs)
â”œâ”€â”€ README.md                # Architecture overview and reproducibility guide
â”œâ”€â”€ engine/                  # Domain-agnostic Koopman residual evaluator & socket tarpit
â”œâ”€â”€ calibration/             # Local DMD calibration script (generates K_local from access logs)
â”œâ”€â”€ sandbox/                 # Multi-arch Docker Compose testbed (Human vs. Multi-Step Bot)
â””â”€â”€ tests/                   # Cross-architecture parity tests (ARM64 / x86_64 golden dataset)
â””â”€â”€ matrices/                # Koopman K-ref 


## Quick Verification (One-Command Test)

Verify deterministic cross-architecture parity (`ARM64` Jetson Nano $\leftrightarrow$ `x86_64`), sub-millisecond evaluation latency, and live L7 phase-space containment in a single command:

### Option A: Isolated Read-Only Docker Sandbox (Recommended)
```bash
docker compose -f sandbox/docker-compose.yml up --build 

```

### Option B: Local Python Environment 

```bash
pip install -r requirements.txt
python tests/run_all.py

```
