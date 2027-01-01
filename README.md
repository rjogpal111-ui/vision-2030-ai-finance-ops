# Vision 2030 — AI Finance Ops (Zero-ERP-Change AP Pilot Trust Center)
> **Live CFO Trust Center:** [https://rjogpal111-ui.github.io/vision-2030-ai-finance-ops/](https://rjogpal111-ui.github.io/vision-2030-ai-finance-ops/)
> 
**Deterministic 3-Way AP Matching, GSTIN/HSN Validation & Duplicate-Invoice Guard for India Mid-Market and NSE/BSE Enterprises.**

- **0 ERP Credentials / 0 Write Access:** Operates strictly on read-only CSV/Excel exports (TallyPrime, Zoho Books, SAP ECC/S4HANA, Oracle NetSuite).
- **DPDP Act 2023 Compliant:** Run the offline zero-dependency Python anonymizer locally before sharing any data—real vendor names, PANs, and bank accounts never leave your network.
- **48-Hour Baseline Benchmark:** Deliver 100–500 anonymized historical invoices, POs, and GRNs and receive a line-level INR variance report and prioritized exception queue within 48 hours at **₹0 pilot cost**.
- **Automated CI Verification:** Every commit to `main` is verified by [.github/workflows/ci.yml](.github/workflows/ci.yml) against [samples/sample_invoices.csv](samples/sample_invoices.csv) (5 clean 3-way matches, 5 caught exceptions, ₹3,87,000 exposure).

---

## Trust Center & Pilot Repository Index

| File | Purpose |
| :--- | :--- |
| [index.html](index.html) | Interactive CFO Product Landing Page, Live ROI/Leakage Calculator & 4-ERP Export Preview |
| [scripts/anonymize_cfo_invoices.py](scripts/anonymize_cfo_invoices.py) | Zero-dependency offline Python script that strips banking/PII columns and pseudonymizes vendor names (`VENDOR_001`) + GSTIN PAN segments locally |
| [scripts/ap_reconcile_cli.py](scripts/ap_reconcile_cli.py) | Deterministic 3-way AP reconciliation CLI (CSV & PDF modes) outputting `erp_ready_batch.csv`, `ap_exceptions_queue.csv`, and append-only `audit_ledger.jsonl` |
| [scripts/pilot_roi_calculator.py](scripts/pilot_roi_calculator.py) | Zero-dependency 30-day Pilot ROI & Commercial Conversion Brief generator (`pilot_roi_brief.md` + `pilot_roi_summary.json`) |
| [samples/sample_invoices.csv](samples/sample_invoices.csv) | Anonymized 10-invoice multi-ERP test fixture (TallyPrime, Zoho Books, SAP, NetSuite) covering all 6 reconciliation outcomes |
| [.github/workflows/ci.yml](.github/workflows/ci.yml) | Automated GitHub Actions CI workflow verifying syntax, deterministic 3-way matching, and ROI brief generation on every commit |
| [docs/DPDP_INFOSEC_QA.md](docs/DPDP_INFOSEC_QA.md) | 15-Question DPDP Act 2023 & InfoSec Security Questionnaire (CFO & IT Standard Answers) |
| [docs/ERP_5MIN_EXPORT_GUIDE.md](docs/ERP_5MIN_EXPORT_GUIDE.md) | AP Controller 5-Minute Read-Only CSV/Excel Export Cheat Sheet (TallyPrime, Zoho Books, SAP, NetSuite) |
| [docs/30DAY_PILOT_RUNBOOK.md](docs/30DAY_PILOT_RUNBOOK.md) | Day 0 to Day 30 Shadow Pilot Execution, Calibration (`>=95%` precision bar) & Conversion Runbook |

---

## Quick Start (1-Command Verification & 3-Step Offline Pipeline)

```bash
# Instant verification against the included 10-invoice anonymized ERP fixture
python3 scripts/ap_reconcile_cli.py --input samples/sample_invoices.csv --tenant TENANT_SAMPLE_IN --outdir ./reconciled

# Or run the full 3-step pipeline on your own read-only ERP exports:
# 1. Strip banking/PII & pseudonymize vendor names locally (keeps vendor_map_KEEP_PRIVATE.json on your machine)
python3 scripts/anonymize_cfo_invoices.py invoices.csv po_register.csv grn_register.csv

# 2. Run deterministic 3-way match (PO vs. GRN vs. Invoice + GST + duplicate check)
python3 scripts/ap_reconcile_cli.py --input anon_invoices.csv --tenant TENANT_IN_01 --outdir ./reconciled

# 3. Generate a conservative CFO ROI & payback brief for Day 25–30 conversion review
python3 scripts/pilot_roi_calculator.py --client "Pilot Enterprise" --monthly-invoices 1500 --out-dir ./roi_out
```

---

**Maintainer:** Raj — Founder, Vision 2030 AI Finance Ops  
**License / Usage:** Public Trust Center & Pilot Verification Kit (₹0 Shadow Pilot)
