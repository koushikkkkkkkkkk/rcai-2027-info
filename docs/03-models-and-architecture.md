# 03 · Open-Weight Models, Local Serving & Sovereign AI Architecture

> **Official Rule ([hackathon.php](https://rcai2027.nitc.ac.in/hackathon.php) | [Archived](../sources/hackathon.php.txt)):**
> *"Build on open-weight models that can run locally, on-premises or at the edge. Examples include **Sarvam, gpt-oss, Gemma and Mistral Small**. Hosted APIs may be used for prototyping. However, the final demonstration should run on an open-weight model or demonstrate a credible migration path to one."*

Remember: **"Open weight" != "Open source"** — check the exact license of every checkpoint you pick, and never assume a 24B model runs fast on an 8 GB laptop without testing it beforehand!

---

## 1. Verified Comparison of the Four Hackathon-Named Model Families

| Family | Recommended Pinned Checkpoint(s) | Params (Active) | License (Verify Model Card) | Approx. Local Memory (Quantized) | Best Use Case in RCAI 2027 | Official Links |
|---|---|---|---|---|---|---|
| **Sarvam** | `sarvamai/sarvam-m` *(built on Mistral Small)* | **24B** dense | **Apache 2.0** (`sarvam-m`) | ~14–16 GB VRAM/RAM (Q4_K_M) | English + **10 Indic languages**, Indian enterprise/ticket/policy workflows | [Hugging Face Hub](https://huggingface.co/sarvamai) · [sarvam-m](https://huggingface.co/sarvamai/sarvam-m) |
| **Sarvam (Legacy Base)** | `sarvamai/sarvam-2b-v0.5` / `sarvam-1` | **2B** | **Sarvam AI Research License** (non-commercial!) | ~2–4 GB RAM/VRAM | Lightweight Indic text only if non-commercial research use fits rules | [Hugging Face Hub](https://huggingface.co/sarvamai) |
| **gpt-oss** | `openai/gpt-oss-20b` / `openai/gpt-oss-120b` | **21B total (3.6B active MoE)** / 117B (5.1B active) | **Apache 2.0** | **~16 GB VRAM/unified memory** for `gpt-oss-20b` (native MXFP4); ~80 GB for `120b` | Tool-calling, reasoning, structured JSON outputs, fast local MoE inference | [gpt-oss-20b](https://huggingface.co/openai/gpt-oss-20b) · [gpt-oss-120b](https://huggingface.co/openai/gpt-oss-120b) · [Ollama Library](https://ollama.com/library/gpt-oss) |
| **Gemma** | `google/gemma-3-4b-it`, `12b-it`, `27b-it` (or `1b-it` CPU/edge) | **1B / 4B / 12B / 27B** | **Google Gemma Terms of Use** (custom open-weight terms; login/accept required) | **4B Q4 ~3.5 GB**; 12B Q4 ~8 GB; 27B Q4 ~17 GB | **Runs cleanly on student laptops (4B/12B)**, 128K context, multimodal text+image (4B/12B/27B) | [Gemma Docs](https://ai.google.dev/gemma/docs/core) · [Gemma 3 HF](https://huggingface.co/collections/google/gemma-3-release-67c6c6f89c4f76621268bb6d) |
| **Mistral Small** | `mistralai/Mistral-Small-3.1-24B-Instruct-2503` | **24B** dense | **Apache 2.0** | ~14–16 GB VRAM (4-bit) / ~48 GB FP16 | Enterprise RAG, function calling, 128K context, vision+text | [Mistral Small 3.1 HF](https://huggingface.co/mistralai/Mistral-Small-3.1-24B-Instruct-2503) |

---

## 2. Hardware Reality Check for External Teams Traveling with Laptops

Because **NITC has NOT publicly promised lab GPUs or cloud credits** to hackathon teams:
1. **8–16 GB RAM laptop (CPU / integrated GPU / 4–8 GB VRAM):**
   - Use **`gemma-3-4b-it`** (Q4_K_M ~3.3 GB) or **`gemma-3-1b-it`** (~1 GB) via Ollama/llama.cpp for guaranteed fast offline execution at your NITC stall.
   - For Theme 1 (Energy), pair a **compact tabular/time-series ML model** (LightGBM / XGBoost / Ridge / Prophet / OR-Tools — milliseconds on CPU!) with a small local LLM only for operator incident summaries & structured Q&A.
2. **16–24 GB VRAM GPU or Apple Silicon (24–32 GB+ Unified Memory):**
   - **`gpt-oss:20b`** (fits in ~16 GB with MXFP4; 3.6B active MoE makes token generation fast!)
   - **`gemma-3-12b-it`** or quantized **`Mistral-Small-3.1-24B`** / **`sarvam-m`**.
3. **If you rent a GPU / prototype on a Hosted API (e.g., for testing during build):**
   - Remember: **venue Wi-Fi is NOT guaranteed.** Never depend solely on a live cloud API during the Top-10 demo!
   - Always have an **offline local checkpoint** (`ollama pull gemma3:4b` or `ollama pull gpt-oss:20b`) cached on disk BEFORE arriving at NIT Calicut.

### Quick Local Serving Commands (Pre-Cache Before Travel!)

```bash
# Option A: Ollama (fastest cross-platform local setup)
ollama pull gpt-oss:20b        # ~16 GB memory class, Apache 2.0
ollama pull gemma3:4b          # Lightweight laptop-safe fallback (~3.3 GB)
ollama pull mistral-small3.1   # 24B class if you have 16-24GB+ VRAM/unified mem

# Verify offline OpenAI-compatible API endpoint locally
curl http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"gemma3:4b","messages":[{"role":"user","content":"Ping"}]}'
```

*(Note: For `openai/gpt-oss-20b` in Hugging Face `transformers`, always apply `tokenizer.apply_chat_template` so OpenAI's **harmony response format** is preserved.)*

---

## 3. Credible API-to-Open-Weight Migration Path (If Prototyping with Hosted APIs)

If you use a hosted API during early prototyping, judges will penalize `"we will switch to Gemma/Mistral later"` unless you present **concrete engineering proof**:
1. **Abstraction Layer:** Route all LLM calls through an OpenAI-compatible client interface (`base_url` switchable between hosted endpoint and `http://localhost:11434/v1` / vLLM).
2. **Pinned Target Checkpoint + License:** Exact Hugging Face ID + license compatibility check (e.g. `openai/gpt-oss-20b`, Apache 2.0).
3. **Sizing & Cost Math:** Measured prompt/output token sizes, KV-cache memory at your target context length, GPU/RAM spec required (e.g. single 24 GB L4 / RTX 4090 or 16 GB Mac).
4. **Quality Parity Benchmark:** Run your **actual evaluation suite** (e.g. 50 test cases) on both the hosted API and the local open-weight model and show the delta side by side.

---

## 4. Reference 5-Layer Sovereign & Governed AI Architecture

Both hackathon chairs (**Dr. Vinod Pathari** — Information Security Management; **Dr. Hiran V Nath** — Cyber Security, APT/Malware Forensics) have deep security backgrounds. Build your system so **security & governance are structural, not cosmetic**:

```text
[1. Input & Policy Gate]
    -> Validate auth/role/consent token BEFORE reading or retrieving data
    -> Local PII detection/masking (Presidio + Indian recognizers) before any prompt leaves trust boundary
          |
          v
[2. Grounded Domain / Deterministic Core]
    -> Energy: chronological time-series ML / physics check / MILP constraints
    -> Enterprise: pre-retrieval RBAC/ABAC filter + deterministic policy rules
          |
          v
[3. Open-Weight Local Inference]
    -> Pinned local model (gpt-oss-20b / Gemma 3 / Mistral Small 3.1 / Sarvam-M)
    -> Strict JSON schema output + mandatory source-chunk citations
          |
          v
[4. Uncertainty, Fallback & Human Escalation]
    -> Missing data / low retrieval score / low model confidence / constraint conflict
    -> FAIL CLOSED -> deterministic safe fallback + Human-in-the-Loop approval queue
          |
          v
[5. Observability & Tamper-Evident Audit Log]
    -> Log: timestamp, actor role, policy decision, doc IDs accessed, latency, confidence, human override
    -> Verify: ZERO raw PII or secrets ever written to application logs
```

### Mandatory Governance Checklist (Directly Addressing `hackathon.php`)
- **Sovereign:** Weights, embeddings, vector DB, and logs stay on-premises/local; zero hidden telemetry calls.
- **Explainable:** Every output cites exact source IDs, feature/residual attributions, or deterministic constraint checks (not just post-hoc LLM text).
- **Secure:** Pre-retrieval access enforcement + injection resistance + no secrets in repo/logs.
- **Observable:** Latency, token/compute cost, error rates, abstention counts, and audit trails visible in an operator view.
- **Responsible & Human Escalation:** Explicit confidence thresholds where uncertain predictions pause and escalate to an engineer/DPO rather than guessing or acting autonomously.
