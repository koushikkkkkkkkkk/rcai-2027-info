# Prior Work, Third-Party Components & AI Assistant Disclosure Template

> **Rule ([hackathon.php](https://rcai2027.nitc.ac.in/hackathon.php) | [Archived](../sources/hackathon.php.txt)):**
> Teams must confirm originality and **declare all pre-existing code, datasets, models, papers, and AI coding assistants** in the registration form. Undeclared prior work may lead to disqualification.

## 1. Team-Authored Prior Work (Pre-Hackathon)
*List any personal repos, boilerplate utilities, research notes, or earlier prototypes.*
- None / [List repo, commit hash, and exact scope reused]

## 2. Open-Weight Models & Licenses
| Component | Exact Model / Checkpoint | License | Role in System |
|---|---|---|---|
| Local LLM | e.g. `openai/gpt-oss-20b` or `mistralai/Mistral-Small-3.1-24B-Instruct-2503` or `sarvamai/sarvam-m` | Apache 2.0 | Grounded reasoning / summarization |
| Embeddings / NER | e.g. `sentence-transformers/...` / `en_core_web_lg` | Apache 2.0 / MIT | Retrieval / PII detection |

## 3. Datasets & External APIs
| Dataset / API | Source URL | License / Terms | Synthetic vs Historical |
|---|---|---|---|
| e.g. I-BLEND | https://doi.org/10.6084/m9.figshare.c.3893581 | CC-BY 4.0 (verify) | Historical campus meter replay (2013–2017) |
| e.g. NASA POWER | https://power.larc.nasa.gov/ | NASA Open Data | Historical weather/irradiance slice |
| Synthetic Enterprise Corpus | Team-authored during event | Team IP | 100% synthetic (zero real PII) |

## 4. Libraries, Frameworks & Reusable Components
- e.g. Microsoft Presidio (`presidio-analyzer`, `presidio-anonymizer`) — MIT License
- e.g. Ollama / vLLM / llama.cpp — MIT / Apache 2.0
- e.g. FastAPI / React / SQLite — MIT / Public Domain

## 5. AI Coding Assistants Used
- [ ] Tool(s) used (e.g., Gemini / Claude / GitHub Copilot / Cursor) for scaffolding, boilerplate, test generation, and documentation.
- Core architecture, domain evaluation, custom recognizers/models, and final integration were designed, verified, and tested by the team.

## 6. Event-Built Contribution Statement (for 7–8 Jan 2027)
- Clearly separate what existed before 7 January 17:00 IST from what was designed, trained/configured, integrated, and evaluated during the 24-hour window.
