# Licensing & Intellectual Property Governance

**Koopman Edge Shield V2** is built on an **Open-Core, Sovereign Infrastructure** model. It is designed to guarantee free, unrestricted access for researchers and the open web while preventing uncompensated proprietary capture by commercial entities.

---

## 1. Dual-Licensing Structure

### A. Community & Open Web Edition (`GNU AGPLv3`)
The reference engine, domain-agnostic observable lifting architecture, local calibration scripts, and synthetic Docker sandbox contained in this repository are licensed under the **GNU Affero General Public License v3.0 (GNU AGPLv3)** (see `LICENSE`).

* **Permitted Uses:** Research, academic verification, personal projects, non-profit infrastructure, and open-source network deployments.
* **Network Copyleft Requirement:** Under GNU AGPLv3, if you modify this software or deploy it as part of a network-accessible service (e.g., a cloud proxy, WAF, or SaaS API), **you must make the complete source code of your entire modified system publicly available under GNU AGPLv3.**

### B. Commercial & Enterprise Edition (`Proprietary License`)
Organizations, cloud providers, or enterprises that wish to:
1. Deploy **Koopman Edge Shield V2** within proprietary, closed-source commercial infrastructures without triggering AGPLv3 source-disclosure obligations; OR
2. License high-throughput, pre-tuned **Production Koopman Matrices ($\mathbf{K}_{\text{prod}}$)** (engineered for `4,635+ req/sec` and `0.00%` false-positive rates on 15W edge hardware), custom API allowlist operators ($\mathbf{K}_{\text{API}}$), and dedicated engineering support;

must obtain a separate **Commercial License**.

* **Commercial & Whitelisting Inquiries:** Please contact `[drtanet@bangsaenai.com]` or open an inquiry issue with the tag `[Commercial Inquiry]`.

---

## 2. Defensive Patent & Open Prior Art Declaration

The underlying mathematical framework and dynamical safeguard architecture of this project were originally filed under **U.S. Provisional Patent Application No. 63/959,937** (filed January 14, 2026).

Upon the public release of this repository and its accompanying December 10, 2026 Zenodo publication, the foundational Koopman-operator behavioral containment architecture is irrevocably dedicated to the public domain as **Open Prior Art**. This ensures that no third party can monopolize or patent-troll the core mathematical method for edge-based Layer 7 dynamical defense, safeguarding the freedom of independent developers and open-source projects worldwide.

---

## 3. Automated Scraping & Bot Exception Policy

While this software is open-source, live public deployments (including `lab.bangsaenai.com`) enforce strict server sovereignty. Automated data scraping, unauthenticated bot probing, and commercial AI dataset harvesting are unauthorized by default and subject to asymmetric socket tarpitting. External service providers requiring automated API or crawler access must request explicit whitelisting from the system operator.