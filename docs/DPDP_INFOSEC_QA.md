# Vision 2030 — DPDP Act 2023 & InfoSec Security Questionnaire (15-Q CFO/IT Standard Answers)

**Scope:** 30-Day Zero-ERP-Change AP Reconciliation & GST Validation Pilot (India Mid-Market / NSE & BSE Listed Enterprises)  
**Owner:** Pod D (Corp Ops & Compliance) & Pod B (Engineering & Security)

---

### 1. Data Access & ERP Isolation
1. **Does the pilot require ERP credentials, API keys, or write access to TallyPrime / Zoho Books / SAP / NetSuite?**  
   **No.** The 30-day pilot operates strictly on read-only historical CSV/Excel exports provided by your AP team. Zero ERP write access, database connectors, or IT firewall changes are required.

2. **Can we test the engine without sharing real vendor names, PANs, or bank account details?**  
   **Yes.** We provide a 1-page Anonymization Guide plus a zero-dependency offline Python script (`anonymize_cfo_invoices.py`) that strips banking, IFSC, UPI, contact, and contract columns locally, maps vendor names to deterministic tokens (`VENDOR_001`), and masks the 10-character PAN inside 15-digit GSTINs (`27XXXXXXXXXX1Z5`) before any file leaves your network.

3. **Where does the reverse-lookup map (`VENDOR_001` -> real vendor name) reside?**  
   Strictly on your internal workstation (`vendor_map_KEEP_PRIVATE.json`). Vision 2030 never receives or stores your real vendor master during an anonymized pilot.

### 2. DPDP Act 2023 & Data Governance
4. **What is Vision 2030's role under India's Digital Personal Data Protection (DPDP) Act, 2023?**  
   Your organization remains the **Data Fiduciary**. Vision 2030 acts strictly as a **Data Processor** executing deterministic reconciliation solely for your pilot scope, with no secondary processing or repurposing.

5. **Is client invoice or financial data ever used to train third-party or foundation AI models?**  
   **Never.** Pilot datasets are processed deterministically in isolated environments and are never used to train, fine-tune, or evaluate external or shared AI models.

6. **What is the data retention and deletion policy for pilot files?**  
   Pilot files are retained only for the active 30-day pilot window and are permanently purged within **72 hours** of pilot completion or immediately upon written request from your CFO/InfoSec lead, with written deletion confirmation.

7. **Is personal data (PII) required for AP 3-way matching?**  
   **No.** AP reconciliation requires only corporate document IDs (Invoice #, PO #, GRN #), dates, quantities, unit rates, HSN/SAC codes, tax slabs, and invoice totals. Any incidental PII columns are dropped prior to ingestion.

### 3. Security Controls & Auditability
8. **How are files transferred during the pilot?**  
   Via password-protected ZIP archives over TLS-encrypted channels (or your preferred enterprise file-transfer portal), with the archive password shared over a separate channel.

9. **Are reconciliation decisions deterministic and audit-traceable?**  
   **Yes.** Every flagged exception (PO rate variance, GRN quantity shortfall, GSTIN/state-code tax mismatch, duplicate invoice) is produced by deterministic rules and linked to exact Invoice #, PO #, GRN #, and line-level INR variance—ready for statutory and internal audit review.

10. **Does the system maintain an immutable audit trail of pilot runs?**  
    **Yes.** Each batch generates a structured `benchmark_summary.json` and `exceptions_queue.csv` with SHA-256 file integrity hashes so auditors can verify exact inputs and outputs.

11. **How is tenant isolation enforced between pilot clients?**  
    Each pilot runs in an isolated, per-client directory/workspace with zero cross-tenant storage, shared caches, or cross-client data blending.

12. **What is the incident notification SLA if a security issue is detected?**  
    Any suspected unauthorized access or data-handling anomaly affecting pilot files is escalated to your designated InfoSec/CFO contact within **24 hours**, accompanied by root-cause findings and immediate containment.

### 4. Commercial & Post-Pilot Transition
13. **Is there any commercial lock-in or fee during the 30-day pilot?**  
    **No.** The 30-day pilot carries **₹0** fee and zero automatic renewal. Commercial conversion occurs only if accuracy (`>=95%` precision) and exception ROI meet your CFO's criteria.

14. **Can we deploy on-premise or inside our own VPC/cloud after the pilot?**  
    **Yes.** Because the core reconciliation and anonymization engine is lightweight Python with zero proprietary vendor lock-in, post-pilot production deployment supports Indian-region cloud VPCs or on-premise execution.

15. **Who is the primary security & compliance escalation point during the pilot?**  
    Direct founder escalation via Raj (Founder, Vision 2030 AI Finance Ops) on your active pilot thread, with sub-1-hour response targets during business hours.
