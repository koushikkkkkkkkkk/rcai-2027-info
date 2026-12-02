# 05 · 24-Hour Build Runbook, Role Split & Top-10 Demo Playbook

> **Primary Sources:** [Hackathon Page](https://rcai2027.nitc.ac.in/hackathon.php) ([Archived](../sources/hackathon.php.txt)) · [Technical Programme](https://rcai2027.nitc.ac.in/techpgm.php) ([Archived](../sources/techpgm.php.txt)) · [COEIR 2027](https://coeir.org/rc2027/) ([Archived](../sources/coeir.org_rc2027.txt))

All timing and execution strategies below combine **Published** schedule slots (`7 Jan 13:00` workshop, `7 Jan 17:00 → 8 Jan 17:00` build, `9–10 Jan` showcase) with **Recommended** engineering playbooks.

---

## 1. Pre-Build Workshop (Thu 7 Jan 2027, 13:00–17:00)

- **Arrive at campus before 12:30** to clear registration/ID checks and find the workshop hall.
- **Listen carefully for unpublished rules:**
  - Exact submission repo/zip/video upload deadline at `8 Jan 17:00`
  - Whether a weighted rubric or track-specific judging criteria are announced in person
  - Whether Top-10 shortlisting happens Friday evening (`8 Jan`) or Saturday morning (`9 Jan`)
  - Wifi/power rules, hardware safety restrictions, and Top-3 presentation format on `10 Jan`
- **Do NOT touch core coding yet unless permitted:** Use 13:00–17:00 to lock your API contract, verify local Ollama/Python environments work **100% offline** on all team laptops, and confirm your test suite runs cleanly.

---

## 2. Role Split (3-Person vs 4-Person Team)

| Role | 4-Person Team | 3-Person Team | Core Ownership |
|---|---|---|---|
| **Role A — Captain / Integration / Pitch** | Member 1 | Member 1 (combine w/ UI) | Portal/rules compliance, prior-work disclosure log, end-to-end demo script, slides, timekeeping |
| **Role B — Data / ML / Evaluation** | Member 2 | Member 2 | Chronological data split, persistence/statistical baseline, metrics (`MAE`, `Recall`, `Leakage = 0`), abstention logic |
| **Role C — Local AI / Security / Backend** | Member 3 | Member 3 | Local model runtime (Ollama/vLLM), Presidio/RBAC/consent gates, fallback + human escalation, tamper-evident audit logs |
| **Role D — Frontend / Domain / QA** | Member 4 | *Shared across A & C* | Clean operator UI, live adversarial red-team buttons, offline test runner, documentation & README |

**Golden Rule:** Never drop testing (`Role B/C`) when adapting to 3 people. Judges care more about a **bulletproof 3-screen workflow with real evaluation numbers** than a fragile 10-page dashboard.

---

## 3. Hour-by-Hour 24-Hour Build Plan (7 Jan 17:00 → 8 Jan 17:00)

| Elapsed | Clock Time | Milestone & Concrete Exit Criteria |
|---|---|---|
| **0–2 h** | 7 Jan 17:00–19:00 | **Lock contract & skeleton:** Confirm exact schema between data/ML backend, local LLM endpoint, and UI; verify local dataset slice + local open-weight model (`gemma3:4b` / `gpt-oss:20b`) respond offline. |
| **2–6 h** | 7 Jan 19:00–23:00 | **End-to-end baseline path:** Working baseline (persistence forecast or deterministic RBAC/regex filter) wired from input -> SQLite -> UI. Zero AI magic needed yet—prove the pipe works! |
| **6–12 h** | 7 Jan 23:00–05:00 | **Core AI + domain integration:** Wire open-weight model with strict JSON schema/citations + uncertainty thresholds. *(Rotate 2-hour sleep shifts so nobody burns out before morning.)* |
| **12–16 h** | 8 Jan 05:00–09:00 | **Control plane & security:** Pre-retrieval access gates, PII log redaction check, fail-closed fallback when uncertain, human approval/override queue, audit trail export. |
| **16–20 h** | 8 Jan 09:00–13:00 | **Benchmarking & offline hardening:** Run full evaluation script (`baseline vs proposed`, `adversarial leakage tests`), capture real latency/VRAM stats, kill Wi-Fi and test full **airplane-mode run**. |
| **20–22 h** | 8 Jan 13:00–15:00 | **Evidence pack & pitch deck:** 1-page architecture summary, baseline table, license/prior-work disclosure table, backup recorded demo video (for contingency only, not to replace live demo unless permitted). |
| **22–24 h** | 8 Jan 15:00–17:00 | **Feature freeze at 15:30!** Clean `git clone` / fresh-terminal start test, final rehearsal of 1-min / 3-min / 5-min pitch, submit required artifacts before 17:00. |

---

## 4. Offline-First Contingency Kit (Preventing Demo Death at NITC)

Venue Wi-Fi across 30+ competing teams and 350+ colloquium attendees is a classic single point of failure. Pack and pre-test:
1. **Pre-pulled Ollama / Hugging Face weights** stored locally on **at least two team laptops** (plus USB-C SSD copy).
2. **Pre-cached dataset slices** (CSV/Parquet/SQLite) + **offline Python `venv` / `uv` / `node_modules` wheels** so `pip install` or `npm install` never needs internet during the build.
3. **Personal 4G/5G hotspot + power bank + 4-socket surge-protected extension strip** (labeled with team name).
4. **One-command launcher** (`./run_demo.sh` or `docker compose up`) that starts backend + local LLM + frontend in under 15 seconds.
5. **Deterministic "Golden Replay" toggle** in the UI for noisy stall demos (still running real local inference, just pre-loading reproducible scenarios with one click).

---

## 5. Modular Pitch Spine (1-Min, 3-Min, and 5-Min Versions)

Because pitch duration is **not published**, prepare three modular lengths using the same spine:

1. **Hook & Operator (15s):** Name the exact operator (e.g., *campus energy manager* / *enterprise DPO & support desk*) and why generic AI fails them.
2. **Live Workflow (60–90s):** Show **real input -> grounded ML/policy gate -> local open-weight output -> human approval & audit log**. For Privacy, show a **live blocked attack**; for Energy, show a **live baseline comparison + missing-data abstention**.
3. **Measured Evidence (30s):** Quote your actual tested numbers (`MAE vs persistence`, `0/50 unauthorized leaks`, `latency ms/query`, `RAM footprint`).
4. **Sovereign Architecture & Failure Mode (30s):** Point to local weights (`Apache 2.0`), zero PII in logs, and fail-closed human escalation.
5. **Prior-Work Honesty (10s):** Explicitly state what components were reused (`Presidio`, `I-BLEND`, `gpt-oss-20b`) vs what your team built and tested in the 24 hours.

---

## 6. Top-10 Demo Stall (9–10 Jan) & Popular Prize (₹25,000) Playbook

- **Stall Setup:** Notice `sponsors.php` / COEIR describe commercial 3x3m stalls, which does **not** guarantee identical fittings for student Top-10 tables. Bring printed A3/A4 **1-page architecture cheat-sheets** you can tape to a table or hand to visitors.
- **Zero Real Data on Public Screens:** Never display real personal records on an open demo floor.
- **Winning the Popular Prize (₹25,000, attendee feedback):**
  - Colloquium attendees include faculty, alumni, industry guests, and fellow students walking past during **Sat 13:00–14:00 Lunch & Top-10 Showcase**.
  - Design a **10-second interactive hook** visitors can click themselves (e.g., *"Try to trick our Privacy RAG into leaking the CEO's salary"* or *"Inject a fake 3 AM chiller fault and watch the triage card catch it"*).
  - Keep explanation plain, visual, and honest — no buzzword wall.
