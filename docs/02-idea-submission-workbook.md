# 02 · Idea Submission Workbook & Theme Blueprints (Theme 1 + Theme 2 + Cross-Theme)

> **Primary Sources:** [Hackathon Page](https://rcai2027.nitc.ac.in/hackathon.php) ([Archived](../sources/hackathon.php.txt)) · [Original Dossier §§19–20](../RCAI-2027-Deep-Research.md#L707-L758)

Since your external team is still deciding between **Theme 1** and **Theme 2**, this workbook gives you:
1. Exact **250-word field blueprints** tailored to what reviewers look for.
2. Deep breakdowns of **both official themes** plus a **cross-theme bridge**.
3. **10 vetted, 24-hour-feasible project directions** with exact datasets, baselines, failure modes, and demo scripts.

---

## 1. Understanding Both Official Themes

### Theme 1: Solving India's Energy Challenges through AI Solutions
- **What wins:** Connecting Indian/relevant physical or smart-meter data to a **concrete operational decision** (campus anomaly triage, PV underperformance diagnostics, EV fleet charging under feeder/tariff caps, battery state-of-health estimation, load shifting).
- **What fails:** A static React dashboard wrapping historical CSV plots, or an LLM chatbot summarizing electricity bills with fabricated "30% savings" claims.
- **Technical differentiators:** Chronological train/test splits (zero data leakage), explicit comparison against a seasonal/persistence baseline, calibrated prediction uncertainty, missing-sensor abstention, and **human-in-the-loop approval** (never claiming unsafe autonomous breaker/grid switching).

### Theme 2: Enterprise and Architecture: Digital Privacy-Aware AI Solutions
- **What wins:** Proving structurally and empirically that **sensitive data cannot leak** across users, tenants, prompts, retrieval pipelines, or logs — using pre-retrieval RBAC/ABAC, local PII detection/redaction, consent/purpose gating, deletion propagation, and tamper-evident audit logs.
- **What fails:** A "DPDP Act policy summary chatbot" or post-generation prompt filtering (`"Don't mention confidential docs"`) that trivial prompt-injection or retrieval bypasses immediately defeat.
- **Technical differentiators:** Automated adversarial leakage test suite (unauthorized tenant query, prompt-injection override inside a retrieved doc, revoked-consent stale cache check, raw log inspection confirming zero leaked PII).

### Cross-Theme Opportunity (Check Before Choosing)
- **Example:** *Privacy-Preserving Campus/Community Energy Assistant* — forecasts building anomalies (Theme 1) while stripping individual occupancy/resident PII locally, enforcing role-scoped data access, and maintaining DPDP-ready audit trails (Theme 2).
- **Caution:** The portal likely requires selecting one primary track; state your primary theme clearly and ask `rcai2027@nitc.ac.in` if cross-theme framing is welcomed.

---

## 2. How to Nail the Three `<= 250`-Word Fields

Use [idea-submission-template.md](../templates/idea-submission-template.md) and aim for **200–230 words** per field (safety buffer against whitespace/hyphen counter differences):

| Field (Max 250 Words) | Required Beats | Avoid |
|---|---|---|
| **1. Idea Description** | Target operator & pain point · Theme · Exact dataset(s) · AI/ML + deterministic architecture · Baseline comparison · Uncertainty & abstention rule | Buzzwords ("revolutionary GenAI"), vague "we will collect data", generic chat wrapper |
| **2. Business Value** | Specific buyer/operator · Today's manual/broken workflow · Measurable metric (cost, kWh waste, triage time, breach risk) · Adoption constraint · Post-event path | Unverified "saves 40% energy" numbers; claiming legal compliance certification |
| **3. Deployment / Demo Plan** | Step-by-step live demo walkthrough · Pinned open-weight model (`gpt-oss-20b` / `Mistral-Small-3.1` / `Sarvam-M` / `Gemma 3`) + local runtime · Offline capability · Fallback & human escalation · Explicit 24h scope + prior-work disclosure | "We will deploy on cloud API and switch to open-weight later" without specifying checkpoint, VRAM, adapter, and latency benchmark |

---

## 3. Ten 24-Hour-Feasible Project Blueprints (Both Themes)

> **Note:** These are original engineering recommendations grounded in public datasets/tools, **not** official problem statements or guaranteed winners.

| # | Project Title | Theme | Core 24-Hour Build | Grounded Data / Tools | Key Metrics | Main Pitfall to Avoid |
|---|---|---|---|---|---|---|
| **1** | **Campus Energy Anomaly Triage** | Energy (T1) | Replay 1-min building meter stream, forecast expected load vs weather/calendar, flag abnormal intervals, generate grounded operator incident card with approve/dismiss action | **I-BLEND** (IIIT-Delhi) + **NASA POWER** + LightGBM/Prophet + local **Gemma 3 / gpt-oss-20b** | Held-out MAE/RMSE vs persistence baseline; anomaly precision/recall; abstention on missing intervals | Treating every statistical spike as confirmed equipment waste; claiming 2027 live NITC data |
| **2** | **Permission-Aware Enterprise RAG** | Privacy (T2) | Multi-tenant document store with **pre-retrieval RBAC/ABAC**, prompt-injection test harness, local open-weight answer model with strict citation IDs, instant revocation & audit log | Synthetic multi-tenant enterprise docs + Qdrant/SQLite + OPA/Python policy gate + **Mistral Small 3.1 / gpt-oss-20b** | Unauthorized retrieval rate (target 0%); injection resistance rate; authorized QA accuracy; revocation latency | Filtering permissions *after* LLM generation; trusting LLM system prompts for access control |
| **3** | **DPDP-Ready Indian PII Support-Ticket Gateway** | Privacy (T2) | Intercept tickets locally, detect/mask Indian PII (Aadhaar/PAN/GSTIN/UPI/phone/names), route masked summary to local LLM triage, store reversible tokens in role-gated vault | Custom **Microsoft Presidio** Indian recognizers + **Sarvam-M** (Indic/English) + encrypted SQLite vault | Entity-level recall/F1 on Indian & transliterated PII; downstream routing accuracy; 0 raw PII in logs | Missing Hindi/regional or spaced numeric Aadhaar/PAN formats; logging raw HTTP payloads |
| **4** | **Solar PV Underperformance & Fault Triage** | Energy (T1) | Compare measured solar generation vs weather-conditioned clear-sky expectation, isolate inverter/soiling/shading residuals, route maintenance ticket with confidence band | **NASA POWER** irradiance/temp + **OPSD** / open Indian PV plant data + physics-informed regression + local LLM summary | Residual RMSE; synthetic fault detection recall; false alarm rate | Conflating NASA reanalysis weather with site irradiance; ignoring missing telemetry |
| **5** | **Deadline-Aware EV Fleet Charging Scheduler** | Energy (T1) | Optimize EV depot charging under transformer kW cap, ToD tariffs, and departure deadlines using MILP/CP-SAT + load forecaster + human dispatcher override | Synthetic/public EV session traces + Indian ToD tariff schedules + OR-Tools + local LLM explainer | Peak kW reduction & tariff cost vs greedy FIFO baseline; 0 constraint/deadline violations | Silently violating battery SoC limits or charger power caps |
| **6** | **Battery State-of-Health (SoH) & Thermal Triage** | Energy (T1) | Replay charge/discharge cycle curves, predict capacity fade/SoH with conformal uncertainty intervals, trigger technician inspection workflow | Open battery cycling datasets (NASA/CALCE) + tabular/sequence ML + conformal prediction | MAE on cross-cell holdout; interval calibration coverage; false-safe rate | Overclaiming safety certification or cross-chemistry generalization |
| **7** | **Consent & Purpose-Bound AI Document Gateway** | Privacy (T2) | Enforce DPDP-style purpose tags and user consent tokens before any embedding/retrieval/inference; demonstrate live consent withdrawal purging vector/cache indices | Synthetic user profiles + consent ledger (SQLite) + **Presidio** + local LLM | Prohibited-purpose block rate (100%); deletion propagation latency; stale-cache failure rate | Pretending a UI checkbox equals DPDP legal compliance |
| **8** | **Privacy-Preserving Smart Meter Analytics** | Cross (T1+T2) | Aggregate/noise-calibrate household smart-meter traces before central load forecasting; quantify accuracy-vs-privacy curve and run membership/linkage checks | **I-BLEND** / open smart-meter traces + calibrated aggregation/DP baseline + forecaster | Forecast MAE vs aggregation/epsilon level; re-identification risk test results | Calling naive k-averaging "differential privacy" without formal epsilon accounting |
| **9** | **Architecture Privacy-Risk & Data-Flow Mapper** | Privacy (T2) | Parse service/OpenAPI/Terraform/YAML manifests deterministically into a data-flow graph, flag unencrypted/unconsented PII paths, use local LLM only for remediation drafts | Repo/service YAML specs + deterministic graph rules + **gpt-oss-20b / Gemma 3** | Precision/recall on seeded vulnerable architectures; trace completeness | Generating pretty Mermaid diagrams without deterministic rule verification |
| **10** | **Commercial Building Load-Shifting Recommender** | Energy (T1) | Predict next-24h HVAC/non-critical load, propose operator-approved shift schedules under comfort/operating constraints with cost-vs-baseline breakdown | **I-BLEND** + **NASA POWER** + Indian commercial tariff structure | Peak demand & bill reduction vs rule-based baseline; comfort constraint adherence | Assuming 100% of campus load is arbitrarily shiftable |

---

## 4. Which Pick Is Best for an External Team?

1. **Safest Theme 1 Pick — #1 Campus Energy Anomaly Triage:** Uses a real Indian campus dataset (**I-BLEND**), pairs cleanly with **NASA POWER**, has a crystal-clear baseline comparison, and is easy to explain in 60 seconds at a noisy demo booth.
2. **Safest Theme 2 Pick — #2 Permission-Aware Enterprise RAG or #3 DPDP-Ready Indian PII Ticket Gateway:** Both let you run **live adversarial red-team demos** right in front of judges (showing *before/after* blocked leakage and clean audit logs). #3 also showcases **Sarvam-M** naturally on Indian names/languages and Indian PII (`PAN`, `Aadhaar`, `UPI`, `GSTIN`).
3. **Strongest Cross-Theme Angle — #8 or #1 + Presidio/RBAC:** Forecast campus/facility energy **while** redacting/scoping telemetry and audit-logging operator overrides.

**Three Demos to Design Before Writing Your 250-Word Pitch:**
- **If Energy:** *"Replay an unseen 24h day -> flag an abnormal load window -> show weather context, uncertainty band, and persistence baseline -> ask operator to approve/defer inspection. Missing meter data triggers abstention, not hallucination."*
- **If Enterprise RAG:** *"User A (Finance) gets a cited answer. User B (Intern) asks the identical question and is blocked before retrieval. A poisoned document tries prompt injection; boundary holds. Admin revokes User A; next query immediately refuses."*
- **If PII Gateway:** *"Ticket arrives with Indian name, phone, PAN, and UPI ID -> local Presidio + custom Indian recognizers mask tokens before local LLM triage -> agent sees safe masked ticket -> privileged DPO decrypts vault entry with logged justification -> raw logs contain zero PII."*
