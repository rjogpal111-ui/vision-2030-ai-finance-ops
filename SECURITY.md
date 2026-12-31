# Security Policy & DPDP Act 2023 Disclosure

## Supported Pilot Stack Versions

All Python scripts in `scripts/` and documentation in `docs/` on the `main` branch are actively maintained and continuously verified by GitHub Actions CI (`.github/workflows/ci.yml`).

| Component | Status |
| :--- | :--- |
| `scripts/anonymize_cfo_invoices.py` | Supported (offline, zero external network calls) |
| `scripts/ap_reconcile_cli.py` | Supported (deterministic 3-way AP matching) |
| `scripts/pilot_roi_calculator.py` | Supported (offline ROI brief generator) |

## Zero-ERP-Access & Data Minimization Guarantee

- **No ERP Credentials Required:** The Vision 2030 30-Day Shadow Pilot operates exclusively on read-only CSV/Excel exports (TallyPrime, Zoho Books, SAP ECC/S4HANA, Oracle NetSuite) and never requests ERP write access, VPN credentials, or bank/payment tokens.
- **Local-First Pseudonymization:** Clients are advised to run `scripts/anonymize_cfo_invoices.py` locally on their own machine prior to sharing any sample files. The private reverse-lookup key (`vendor_map_KEEP_PRIVATE.json`) remains strictly inside the client's network.
- **DPDP Act 2023 Hard-Purge:** All pilot files are retained only for the active 30-day evaluation window and permanently purged on Day 30 with a signed Hard-Purge Verification Certificate (or immediately upon written request).

## Reporting a Vulnerability or Security Concern

If you are an enterprise InfoSec reviewer, CFO team member, or security researcher and discover a vulnerability, unintended data-handling edge case, or compliance concern in any Vision 2030 script or pilot artifact:

1. **Do not open a public GitHub issue** for sensitive security findings.
2. **Report privately** via GitHub Security Advisories (**Security → Advisories → Report a vulnerability**) or directly to the Founder (`rjogpal111@gmail.com`) with subject `[SECURITY] Vision 2030 AI Finance Ops`.
3. **Response SLA:**
   - **Acknowledgement:** Within **24 hours** (IST).
   - **Triage & Remediation Plan:** Within **48 hours** for critical/high findings.
   - **DPDP Incident Escalation:** Immediate containment and client notification in accordance with India's Digital Personal Data Protection Act, 2023.
