# RCAI 2027 Hackathon — Complete Knowledge Base, Website & Source Archive

> **Team Profile:** External Student Team (India) · **Themes Covered:** Both **Theme 1 (India's Energy Challenges)** & **Theme 2 (Enterprise & Digital Privacy-Aware AI)** + Cross-Theme  
> **Snapshot Date:** 2 December 2026 (IST) · **Next Hard Deadline:** **10 December 2026, 23:59 IST** (Account + 3x250-word Idea Submission)

---

## Urgent Quick Facts

| Item | Verified Detail | Source |
|---|---|---|
| **Event** | 24-Hour AI Hackathon · Research Colloquium on AI (RCAI 2027), NIT Calicut | [hackathon.php](https://rcai2027.nitc.ac.in/hackathon.php) · [Archived](sources/hackathon.php.txt) |
| **Idea Deadline** | **10 Dec 2026, 23:59 IST** *(Signup portal open now)* | [Signup](https://rcai2027.nitc.ac.in/hackathon/registrations/hackathon-signup.php) · [Form Audit](sources/extracted/registration-forms-audit.md) |
| **Shortlist / Final Reg** | **17 Dec 2026** (~30 teams: max 10 NITC + 20 External) · Final reg **25 Dec** *(conflict: 15 Dec on `creg.php`)* | [01-rules-discrepancies-and-checklist.md](docs/01-rules-discrepancies-and-checklist.md) |
| **On-Campus Dates** | Workshop: **7 Jan (13:00–17:00)** · Build: **7 Jan 17:00 -> 8 Jan 17:00** · Top-10 Demo Floor: **9–10 Jan** | [techpgm.php](https://rcai2027.nitc.ac.in/techpgm.php) · [COEIR](https://coeir.org/rc2027/) |
| **External Team Fee** | **₹3,000 per team** (3–4 students, incl. 18% GST, non-refundable once paid) | [creg.php](https://rcai2027.nitc.ac.in/creg.php) · [Archived](sources/creg.php.txt) |
| **Prize Pool** | **₹1,75,000 total** (1st ₹75,000 · 2nd ₹50,000 · 3rd ₹25,000 · Popular ₹25,000) | [hackflyer2027.pdf](https://rcai2027.nitc.ac.in/assets/file/hackflyer2027.pdf) · [OCR](sources/extracted/hackflyer2027.pdf.txt) |
| **Primary Contact** | `rcai2027@nitc.ac.in` · `+91 80788 40854` | [contact.php](https://rcai2027.nitc.ac.in/contact.php) |

---

## Launch the Interactive Hackathon Hub Website

Serve the repository over HTTP locally so all interactive modules, JSON data, PDFs, and archived source viewers load seamlessly:

```bash
python3 -m http.server 8080
# Then open http://localhost:8080/
```

The website ([index.html](index.html)) includes:
- **Command Brief:** Live countdowns, urgent discrepancy register, and external-team quick facts
- **Rules & Logistics:** Full rules, programme comparison (NITC vs COEIR), travel & external-team budget estimator
- **Idea Lab & Drafter:** Live `<=250`-word counters for all 3 submission fields + prior-work disclosure + 10 project blueprints
- **Models & Datasets:** Open-weight model matrix (`Sarvam`, `gpt-oss`, `Gemma`, `Mistral Small`), datasets, & DPDP checklist
- **24h Runbook & Checklists:** Persistent interactive checklists (`localStorage`) + role split + pitch spine
- **People & Ecosystem:** Chairs, all 18 speakers, committees, sponsors (`AHTREL`, `RegulationFlow`), & clubs
- **Source Library:** Every official URL, PDF, template, dataset, and model card linked to **both the live web URL and the local archived file**

---

## Knowledge Base Map (`docs/` & `templates/`)

| Document | What's Inside |
|---|---|
| [01 · Rules, Discrepancies & Checklist](docs/01-rules-discrepancies-and-checklist.md) | Master timeline, 13-item Discrepancy Register, external eligibility, signup form field constraints, IP/privacy rules |
| [02 · Idea Submission Workbook](docs/02-idea-submission-workbook.md) | 3x250-word field guide, Theme 1 & Theme 2 deep breakdowns, 10 feasible project blueprints & demo scripts |
| [03 · Models & Architecture](docs/03-models-and-architecture.md) | Sarvam / gpt-oss / Gemma / Mistral Small specs, licenses, VRAM/RAM matrix, Ollama commands, 5-layer governed architecture |
| [04 · Datasets & Compliance](docs/04-datasets-and-compliance.md) | I-BLEND, NASA POWER, OPSD, GRID-INDIA/CEA, Microsoft Presidio Indian PII recognizers, DPDP Act 2023 engineering map |
| [05 · 24h Runbook & Demo Playbook](docs/05-24hr-runbook-and-demo-playbook.md) | Workshop checklist, hour-by-hour build plan, 3/4-person role split, offline contingency kit, Top-10 stall & Popular Prize guide |
| [06 · People, Sponsors & Ecosystem](docs/06-people-sponsors-and-ecosystem.md) | Hackathon chairs, all 18 speakers, committees, COEIR/FAIR, CoE-AI (NEOHIVE/SAMUDRA/CLICK), sponsors, 2024 predecessor |
| [07 · Logistics, Travel & Budget](docs/07-logistics-travel-and-budget.md) | Fee breakdown, Jan 9–10 dual programme comparison, CLT/CCJ travel routes to NITC, packing list, contacts |
| [08 · Complete Source Index](docs/08-source-index.md) | Master inventory of all 100+ archived snapshots, PDFs, templates, extracted texts, and live external source URLs |
| [Original Deep-Research Dossier](RCAI-2027-Deep-Research.md) | Full original 27-section dossier ([HTML](RCAI-2027-Deep-Research.html) · [PDF](RCAI-2027-Deep-Research.pdf)) |
| [Templates](templates/) | [Idea Submission Template](templates/idea-submission-template.md) · [Prior-Work Disclosure](templates/prior-work-disclosure.md) · [Clarification Email](templates/clarification-email.txt) |
