# Vision 2030 — AI Finance Ops (Zero-ERP-Change AP Pilot Trust Center)

**Deterministic 3-Way AP Matching, GSTIN/HSN Validation & Duplicate-Invoice Guard for India Mid-Market and NSE/BSE Enterprises.**

- **0 ERP Credentials / 0 Write Access:** Operates strictly on read-only CSV/Excel exports (TallyPrime, Zoho Books, SAP ECC/S4HANA, Oracle NetSuite).
- **DPDP Act 2023 Compliant:** Run the offline zero-dependency Python anonymizer locally before sharing any data—real vendor names, PANs, and bank accounts never leave your network.
- **48-Hour Baseline Benchmark:** Deliver 100–500 anonymized historical invoices, POs, and GRNs and receive a line-level INR variance report and prioritized exception queue within 48 hours at **₹0 pilot cost**.

---

## Trust Center & Pilot Repository Index

| File | Purpose |
| :--- | :--- |
| [index.html](index.html) | Interactive CFO Product Landing Page, Live ROI/Leakage Calculator & 4-ERP Export Preview |
| [scripts/anonymize_cfo_invoices.py](scripts/anonymize_cfo_invoices.py) | Zero-dependency offline Python script that strips banking/PII columns and pseudonymizes vendor names (`VENDOR_001`) + GSTIN PAN segments locally |
| [docs/DPDP_INFOSEC_QA.md](docs/DPDP_INFOSEC_QA.md) | 15-Question DPDP Act 2023 & InfoSec Security Questionnaire (CFO & IT Standard Answers) |
| [docs/ERP_5MIN_EXPORT_GUIDE.md](docs/ERP_5MIN_EXPORT_GUIDE.md) | AP Controller 5-Minute Read-Only CSV/Excel Export Cheat Sheet (TallyPrime, Zoho Books, SAP, NetSuite) |
| [docs/30DAY_PILOT_RUNBOOK.md](docs/30DAY_PILOT_RUNBOOK.md) | Day 0 to Day 30 Shadow Pilot Execution, Calibration (`>=95%` precision bar) & Conversion Runbook |

---

## Quick Start (Offline Local Anonymization)

```bash
python3 scripts/anonymize_cfo_invoices.py invoices.csv po_register.csv grn_register.csv
```

1. Strips banking, IFSC, UPI, email, phone, and contract columns locally.
2. Maps vendor names deterministically to `VENDOR_001`, `VENDOR_002`, etc., and stores the reverse-lookup map strictly on your workstation (`vendor_map_KEEP_PRIVATE.json`).
3. Masks the 10-character PAN inside 15-digit GSTINs while preserving the 2-digit state code for CGST/SGST vs. IGST validation.

---

**Maintainer:** Raj — Founder, Vision 2030 AI Finance Ops  
**License / Usage:** Public Trust Center & Pilot Verification Kit (₹0 Shadow Pilot)
