# Vision 2030 — 30-Day Zero-ERP-Change AP Pilot Execution & Conversion Runbook

**Owner:** Pod A (AI Finance Ops) & Pod C (GTM / Founder)  
**Target Milestones:** Gate 2 (5–10 Pilot LOIs by Jan 19, 2027) -> Gate 3 (`>=95%` accuracy & live pilot ROI by Feb 18, 2027) -> Gate 4 (Commercial conversion by Mar 20, 2027)

---

## Day 0 — Kickoff & DPDP Intake (<2 Hours from LOI Sign-Off)
- Verify signed 1-page `Vision_2030_30Day_AP_Pilot_LOI.pdf` and log `LOI Status = Signed` in the CFO Pilot Tracker.
- Send the AP Controller `vision_2030_erp_export_cheatsheet.md`, `Vision_2030_CFO_Sample_Invoice_Anonymization_Guide.pdf`, and `anonymize_cfo_invoices.py`.
- Confirm zero ERP credentials and confirm `vendor_map_KEEP_PRIVATE.json` remains strictly on the client's local machine.

## Days 1–2 — 48-Hour Deterministic Baseline Benchmark
- Run `python3 verify_pilot_stack.py` to confirm engine integrity.
- Execute `run_cfo_pilot_benchmark.py` on the client's 100–500 anonymized historical Invoices, POs, and GRNs.
- Deliver the tailored 1-page Executive Benchmark Report (PDF) + full `exceptions_queue.csv` within **48 hours**, highlighting:
  - Straight-through 3-way match rate (`%`)
  - Flagged PO rate variances, GRN shortfalls, GSTIN/HSN tax mismatches, and duplicate invoice attempts
  - Total INR exposure prevented before payment runs

## Days 5–7 — AP Controller Calibration Call (20 Minutes)
- Review the top 10 flagged exceptions with the AP Controller to verify false positives vs. true catches.
- Lock client-specific tolerance rules (e.g., unit-rate tolerance `0.5%` vs `1.0%`, rounding threshold, exempt freight/packing lines) so precision reaches `>=95%`.

## Days 10–21 — Two Live Weekly Batch Runs (Zero ERP Write)
- Client exports weekly closed/pre-payment AP batches (`anon_*.csv`); Pod A returns prioritized `HOLD` / `REVIEW` exception queues within **4 hours** of upload.
- Track weekly metrics in a per-client scorecard: invoices processed, precision `%`, AP review hours saved, and INR leakage prevented.

## Days 25–30 — CFO Executive ROI Review & Commercial Conversion
- Present the 1-page **30-Day Pilot ROI & Accuracy Audit** to the CFO:
  - Verified precision vs. `>=95%` Gate-3 bar
  - Total INR overbilling/duplicate/GST exposure flagged
  - Estimated monthly AP hours reclaimed
- **Path A (Convert):** Transition to annual subscription (Indian-region cloud VPC or on-prem Python deployment) and unlock conditional MCA/DPDP incorporation if this is the first paid conversion.
- **Path B (Conclude):** Permanently purge all client pilot files within **72 hours** and issue written DPDP deletion confirmation.
