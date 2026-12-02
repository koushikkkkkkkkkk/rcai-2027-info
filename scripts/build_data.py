#!/usr/bin/env python3
"""Generate structured JSON datasets (data/sources.json, data/hackathon-data.json),
rendered document bundle (data/docs-bundle.js), and the master source index
(docs/08-source-index.md) for the RCAI 2027 Hackathon Hub."""

import csv
import html
import json
import posixpath
import re
from pathlib import Path
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
SOURCES_DIR = ROOT / "sources"
EXTRACTED_DIR = SOURCES_DIR / "extracted"
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"

MD = MarkdownIt("gfm-like", {"html": False, "linkify": True, "typographer": False})


def categorize_url(url: str) -> str:
    if "rcai2027.nitc.ac.in" in url:
        return "Official RCAI 2027 Site"
    if "coeai.nitc.ac.in" in url:
        return "CoE-AI (NIT Calicut)"
    if "coeir.org" in url:
        return "COEIR (FAIR)"
    if "linkedin.com" in url:
        return "LinkedIn Profiles (Blocked HTTP 999)"
    if any(k in url for k in ["regulationflow", "dpdpflow"]):
        return "Sponsors & Privacy Tools"
    if any(k in url for k in ["aerounwired", "kattangalsec", "rignitc", "teamunwired", "worldnitcaa"]):
        return "NITCAA & Student Clubs"
    return "External Reference"


def build_sources():
    records = []

    audit_path = ROOT / "source-audit.csv"
    with audit_path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            url = row["url"].strip()
            status = row["status"].strip()
            txt_file = row["archive_text_file"].strip()
            local_txt = f"sources/{txt_file}" if txt_file and (SOURCES_DIR / txt_file).exists() else ""
            html_candidate = txt_file[:-4] + ".html" if txt_file.endswith(".txt") else ""
            local_html = f"sources/{html_candidate}" if html_candidate and (SOURCES_DIR / html_candidate).exists() else ""

            note = (
                "Automated direct access blocked by LinkedIn (HTTP 999)"
                if status == "999"
                else (
                    "Legacy URL returned 404; use /research-colloquium-2024/"
                    if status == "404"
                    else "Retrieved public page snapshot (2 Dec 2026 IST)"
                )
            )
            records.append({
                "title": url.replace("https://", "").rstrip("/"),
                "category": categorize_url(url),
                "live_url": url,
                "local_path": local_txt or local_html,
                "local_html": local_html,
                "status": status,
                "notes": note,
            })

    extra_official = [
        ("RCAI 2027 Dedicated Hackathon Flyer (PDF)", "Official PDFs & Flyers",
         "https://rcai2027.nitc.ac.in/assets/file/hackflyer2027.pdf", "sources/hackflyer2027.pdf",
         "sources/extracted/hackflyer2027.pdf.txt", "200", "Dedicated 24h hackathon flyer + OCR text"),
        ("RCAI 2027 General Colloquium Flyer (PDF)", "Official PDFs & Flyers",
         "https://rcai2027.nitc.ac.in/assets/file/flyer2027.pdf", "sources/flyer2027.pdf",
         "sources/extracted/flyer2027.pdf.txt", "200", "General flyer (shows older ₹1.5L / 10 Jan wording) + OCR text"),
        ("RCAI 2027 Full Colloquium Brochure (PDF, 14 pp.)", "Official PDFs & Flyers",
         "https://rcai2027.nitc.ac.in/assets/file/brochure2027.pdf", "sources/brochure2027.pdf",
         "sources/extracted/brochure2027.pdf.txt", "200", "14-page official brochure + extracted text"),
        ("Project Proposal Flyers 1–4 (PNG + OCR)", "Official PDFs & Flyers",
         "https://rcai2027.nitc.ac.in/cproject.php", "sources/1.png",
         "sources/extracted/cproject-flyers-1-to-4.txt", "200", "NITC faculty/student ₹1Cr project call images (1.png..4.png)"),
        ("Project Proposal Submission Template (DOCX)", "Official Templates",
         "https://rcai2027.nitc.ac.in/assets/templates/Template-for-project-proposal-submission.docx",
         "sources/Template-for-project-proposal-submission.docx",
         "sources/Template-for-project-proposal-submission.docx.txt", "200", "NITC-only project proposal call template"),
        ("Conference Paper Word Template (DOCX)", "Official Templates",
         "https://rcai2027.nitc.ac.in/assets/templates/conference-template.docx",
         "sources/conference-template.docx",
         "sources/conference-template.docx.txt", "200", "Paper track Word template"),
        ("Conference Paper LaTeX Template (ZIP)", "Official Templates",
         "https://rcai2027.nitc.ac.in/assets/templates/conference-latex-template.zip",
         "sources/conference-latex-template.zip", "", "200", "IEEEtran LaTeX template archive"),
        ("Conference Bibliography Package (ZIP)", "Official Templates",
         "https://rcai2027.nitc.ac.in/assets/templates/latexb.zip",
         "sources/latexb.zip", "", "200", "IEEEtran bibliography ZIP"),
        ("Registration & Portal HTML Form Audit", "Extracted Audits",
         "https://rcai2027.nitc.ac.in/hackathon/registrations/hackathon-signup.php",
         "sources/extracted/registration-forms-audit.md", "", "200",
         "Parsed <form> fields, maxlength=30 team_name, NITC vs Other JS rules"),
        ("Original Deep-Research Dossier (Markdown)", "Research Dossier",
         "https://rcai2027.nitc.ac.in/hackathon.php", "RCAI-2027-Deep-Research.md", "", "local",
         "Complete 27-section baseline research dossier (2 Dec 2026)"),
        ("Original Deep-Research Dossier (HTML)", "Research Dossier",
         "https://rcai2027.nitc.ac.in/hackathon.php", "RCAI-2027-Deep-Research.html", "", "local",
         "Standalone HTML rendering of baseline dossier"),
        ("Original Deep-Research Dossier (PDF)", "Research Dossier",
         "https://rcai2027.nitc.ac.in/hackathon.php", "RCAI-2027-Deep-Research.pdf", "", "local",
         "Printable PDF version of baseline dossier"),
    ]
    for title, cat, url, loc, ext, status, note in extra_official:
        records.append({
            "title": title,
            "category": cat,
            "live_url": url,
            "local_path": loc,
            "local_extracted": ext,
            "status": status,
            "notes": note,
        })

    external_refs = [
        ("Microsoft CMT Submission Portal (Paper/Project Tracks)", "Official Portals & Maps",
         "https://cmt3.research.microsoft.com/RCAI2027", "", "verified", "Peer-review portal for papers/projects (separate from hackathon portal)"),
        ("NIT Calicut Official Event Map", "Official Portals & Maps",
         "https://maps.app.goo.gl/cUtbP9fAWkPEQrnSA", "sources/venue.php.html", "verified", "Linked from venue.php"),
        ("RCAI 2027 Event Facebook Page", "Official Portals & Maps",
         "https://www.facebook.com/profile.php?id=61595529317393", "", "recorded", "Linked on event navigation/footer"),
        ("NITC Recap: Research Colloquium 2024", "COEIR & Past Edition",
         "https://nitc.ac.in/news-and-events/research-colloquium-2024-on-clean-energy", "", "verified", "2024 Clean Energy colloquium & ₹15L C-CECE announcement"),
        ("Dr. Vinod Pathari — NITC Faculty Profile", "People & Chairs",
         "https://nitc.ac.in/department/computer-science-amp-engineering/faculty-and-staff/faculty/f6ebabe0-ef35-4efd-964a-59325844b7c5",
         "", "verified", "Published NITC Hackathon Chair; Information Security Management"),
        ("Dr. Hiran V Nath — Personal Academic Site", "People & Chairs",
         "https://sites.google.com/site/hiranvnath/", "", "verified", "Published NITC Hackathon Chair; Cyber security & US patents"),
        ("Dr. Hiran V Nath — NITC BioCV", "People & Chairs",
         "https://people.cse.nitc.ac.in/hiranvnath/biocv", "", "verified", "NITC CSE faculty biography"),
        ("Dr. Srijith P K — IIT Hyderabad Profile", "People & Chairs",
         "https://iith.ac.in/cse/srijith/", "", "verified", "Speaker; PhD IISc, BTech NITC"),
        ("Dr. Shabana K M — Academic Profile", "People & Chairs",
         "https://shabanakm.github.io/", "", "verified", "Speaker; PhD IIT Palakkad, MTech NITC"),
        ("Dr. Anjana Karumathil — IIMB Alumni / Forbes Bio", "People & Chairs",
         "https://www.iimb.ac.in/programmes/doctoral-programme/alumni", "", "verified", "Speaker; PhD IIMB, BTech NITC"),
        ("Nikkitha Shanker — SuperBryn / Kalaari Profile", "People & Chairs",
         "https://kalaari.com/insights-from-the-fronlines/why-we-invested-in-superbryn-2", "", "verified", "Speaker; NITC alumna, voice-AI observability"),
        ("Sarvam AI Official Hugging Face Hub", "Open-Weight Models",
         "https://huggingface.co/sarvamai", "docs/03-models-and-architecture.md", "verified", "Includes sarvamai/sarvam-m (24B Apache 2.0) & legacy research checkpoints"),
        ("Sarvam-M Model Card (24B, Apache 2.0)", "Open-Weight Models",
         "https://huggingface.co/sarvamai/sarvam-m", "docs/03-models-and-architecture.md", "verified", "Built on Mistral Small; English + 10 Indic languages"),
        ("OpenAI gpt-oss-20b Model Card (Apache 2.0)", "Open-Weight Models",
         "https://huggingface.co/openai/gpt-oss-20b", "docs/03-models-and-architecture.md", "verified", "21B total / 3.6B active MoE; MXFP4 ~16 GB memory class"),
        ("OpenAI gpt-oss-120b Model Card (Apache 2.0)", "Open-Weight Models",
         "https://huggingface.co/openai/gpt-oss-120b", "docs/03-models-and-architecture.md", "verified", "117B total / 5.1B active MoE; ~80 GB GPU class"),
        ("Ollama gpt-oss Library", "Open-Weight Models",
         "https://ollama.com/library/gpt-oss", "docs/03-models-and-architecture.md", "verified", "Local serving via ollama run gpt-oss:20b"),
        ("Google Gemma Official Documentation", "Open-Weight Models",
         "https://ai.google.dev/gemma/docs/core", "docs/03-models-and-architecture.md", "verified", "Gemma 3 open-weight docs & Gemma Terms of Use"),
        ("Google Gemma 3 Release Collection (HF)", "Open-Weight Models",
         "https://huggingface.co/collections/google/gemma-3-release-67c6c6f89c4f76621268bb6d", "docs/03-models-and-architecture.md", "verified", "1B / 4B / 12B / 27B checkpoints"),
        ("Mistral Small 3.1 24B Instruct Card (Apache 2.0)", "Open-Weight Models",
         "https://huggingface.co/mistralai/Mistral-Small-3.1-24B-Instruct-2503", "docs/03-models-and-architecture.md", "verified", "24B multimodal/function-calling open-weight checkpoint"),
        ("I-BLEND Dataset Paper (Nature Scientific Data)", "Datasets & Tools",
         "https://www.nature.com/articles/sdata201915", "docs/04-datasets-and-compliance.md", "verified", "52-month 1-min Indian campus energy dataset (IIIT-Delhi)"),
        ("I-BLEND Dataset Figshare Collection", "Datasets & Tools",
         "https://doi.org/10.6084/m9.figshare.c.3893581", "docs/04-datasets-and-compliance.md", "verified", "Direct DOI for I-BLEND files"),
        ("NASA POWER Portal & API", "Datasets & Tools",
         "https://power.larc.nasa.gov/", "docs/04-datasets-and-compliance.md", "verified", "Solar irradiance & meteorology API"),
        ("Open Power System Data (OPSD)", "Datasets & Tools",
         "https://open-power-system-data.org/", "docs/04-datasets-and-compliance.md", "verified", "Open electricity time-series & plant data"),
        ("GRID-INDIA Ancillary / Dispatch Portal", "Datasets & Tools",
         "https://drancillary.grid-india.in/", "docs/04-datasets-and-compliance.md", "verified", "Official Indian grid dispatch / ancillary portal"),
        ("National Power Portal (NPP India)", "Datasets & Tools",
         "https://npp.gov.in/", "docs/04-datasets-and-compliance.md", "verified", "Centralized Indian power-sector data portal"),
        ("Central Electricity Authority (CEA India)", "Datasets & Tools",
         "https://cea.nic.in/", "docs/04-datasets-and-compliance.md", "verified", "Official Indian electricity generation & planning authority"),
        ("Microsoft Presidio Documentation", "Datasets & Tools",
         "https://presidio.dataprivacystack.org/", "docs/04-datasets-and-compliance.md", "verified", "PII detection & anonymization docs"),
        ("Microsoft Presidio GitHub Repository", "Datasets & Tools",
         "https://github.com/microsoft/presidio", "docs/04-datasets-and-compliance.md", "verified", "Open-source analyzer & anonymizer code"),
        ("MeitY Data Protection Framework (DPDP Act 2023)", "Datasets & Tools",
         "https://www.meity.gov.in/data-protection-framework", "docs/04-datasets-and-compliance.md", "verified", "Official Ministry of Electronics & IT DPDP portal"),
        ("Official Gazette of India", "Datasets & Tools",
         "https://egazette.gov.in/", "docs/04-datasets-and-compliance.md", "verified", "Official publication portal for DPDP Act 2023"),
    ]
    for title, cat, url, loc, status, note in external_refs:
        records.append({
            "title": title,
            "category": cat,
            "live_url": url,
            "local_path": loc,
            "status": status,
            "notes": note,
        })

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "sources.json").write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")

    md_lines = [
        "# 08 · Master Source Library (Live URLs + Local Archived Snapshots)",
        "",
        "Every official page, PDF, flyer, template, model card, dataset, and profile is linked below to **both** the live external source (so anyone can read the original online) and the local archived snapshot inside `sources/` (in case a remote page changes or goes offline).",
        "",
        "> **Note on LinkedIn:** Automated reads of the 19 LinkedIn links returned `HTTP 999` (blocked by LinkedIn). Original URLs are preserved below for manual browser viewing.",
        "",
    ]

    by_cat = {}
    for rec in records:
        by_cat.setdefault(rec["category"], []).append(rec)

    for cat, items in by_cat.items():
        md_lines.append(f"## {cat} ({len(items)})")
        md_lines.append("")
        md_lines.append("| Source | Live External Link | Local Archive / Doc | Status | Notes |")
        md_lines.append("|---|---|---|---|---|")
        for item in items:
            live = f"[Open Live Source]({item['live_url']})" if item["live_url"] else "—"
            lp = item.get("local_path") or ""
            loc_parts = []
            if lp:
                loc_parts.append(f"[{Path(lp).name}](../{lp})")
            if item.get("local_html"):
                lh = item["local_html"]
                loc_parts.append(f"[HTML](../{lh})")
            if item.get("local_extracted"):
                le = item["local_extracted"]
                loc_parts.append(f"[Extracted Text](../{le})")
            loc_str = " · ".join(loc_parts) if loc_parts else "External only"
            md_lines.append(f"| {item['title']} | {live} | {loc_str} | `{item['status']}` | {item['notes']} |")
        md_lines.append("")

    all_src_files = sorted(
        str(p.relative_to(ROOT))
        for p in SOURCES_DIR.rglob("*")
        if p.is_file()
    )
    md_lines.append(f"## Complete Local `sources/` Inventory ({len(all_src_files)} files)")
    md_lines.append("")
    for rel in all_src_files:
        md_lines.append(f"- [`{rel}`](../{rel})")

    (DOCS_DIR / "08-source-index.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return len(records), len(all_src_files)


def slugify(text: str, seen: dict) -> str:
    clean = re.sub(r"<[^>]+>", "", text)
    base = re.sub(r"[^a-z0-9]+", "-", clean.lower()).strip("-") or "section"
    count = seen.get(base, 0)
    seen[base] = count + 1
    return base if count == 0 else f"{base}-{count}"


def render_markdown_doc(rel_path: str, raw_text: str, doc_paths: set) -> dict:
    # Convert GitHub task list markers before rendering
    pre = re.sub(r"^- \[ \]\s+", "- ☐ ", raw_text, flags=re.MULTILINE)
    pre = re.sub(r"^- \[x\]\s+", "- ☑ ", pre, flags=re.MULTILINE | re.IGNORECASE)

    rendered = MD.render(pre)

    # Add heading IDs + build TOC
    toc = []
    seen_slugs = {}

    def heading_sub(m):
        tag = m.group(1)
        inner = m.group(2)
        level = int(tag[1])
        slug = slugify(html.unescape(inner), seen_slugs)
        plain = re.sub(r"<[^>]+>", "", html.unescape(inner)).strip()
        if level in (2, 3):
            toc.append({"level": level, "id": slug, "text": plain})
        return f'<{tag} id="{slug}">{inner}</{tag}>'

    rendered = re.sub(r"<(h[1-4])>(.*?)</\1>", heading_sub, rendered, flags=re.DOTALL)

    # Wrap tables in .table-wrap for responsive horizontal scrolling
    rendered = rendered.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")

    # Rewrite links: external -> target="_blank"; internal reader docs -> #doc=<repo_rel>
    base_dir = posixpath.dirname(rel_path)

    def link_sub(m):
        href = m.group(1)
        label = m.group(2)
        if href.startswith(("http://", "https://")):
            return f'<a href="{href}" target="_blank" rel="noopener noreferrer">{label} ↗</a>'
        if href.startswith(("mailto:", "#")):
            return m.group(0)
        path_only = href.split("#", 1)[0].rstrip("/")
        if not path_only:
            return m.group(0)
        resolved = posixpath.normpath(posixpath.join(base_dir, path_only)) if base_dir else posixpath.normpath(path_only)
        if resolved in doc_paths:
            return f'<a href="#doc={html.escape(resolved)}" data-doc-link="{html.escape(resolved)}">{label}</a>'
        return f'<a href="{html.escape(resolved)}" target="_blank" rel="noopener noreferrer">{label}</a>'

    rendered = re.sub(r'<a href="([^"]+)">(.*?)</a>', link_sub, rendered, flags=re.DOTALL)

    # Extract title from first H1 or filename
    h1_m = re.search(r"<h1[^>]*>(.*?)</h1>", rendered, flags=re.DOTALL)
    title = re.sub(r"<[^>]+>", "", html.unescape(h1_m.group(1))).strip() if h1_m else Path(rel_path).name

    return {
        "path": rel_path,
        "title": title,
        "kind": "markdown",
        "toc": toc,
        "html": rendered,
        "raw": raw_text,
    }


def build_docs_bundle():
    # Collect all Markdown and Text files worth reading inside the styled hub
    md_files = (
        [ROOT / "README.md", ROOT / "RCAI-2027-Deep-Research.md"]
        + sorted((ROOT / "docs").glob("*.md"))
        + sorted((ROOT / "templates").glob("*.md"))
        + sorted((ROOT / "sources" / "extracted").glob("*.md"))
    )
    txt_files = (
        [ROOT / "ARCHIVE-README.txt"]
        + sorted((ROOT / "templates").glob("*.txt"))
        + sorted((ROOT / "sources" / "extracted").glob("*.txt"))
        + sorted((ROOT / "sources").glob("*.txt"))
    )

    doc_paths = {str(p.relative_to(ROOT)).replace("\\", "/") for p in (md_files + txt_files)}
    bundle = {}

    for p in md_files:
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        raw = p.read_text(encoding="utf-8", errors="replace")
        bundle[rel] = render_markdown_doc(rel, raw, doc_paths)

    for p in txt_files:
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        raw = p.read_text(encoding="utf-8", errors="replace")
        escaped = html.escape(raw)
        bundle[rel] = {
            "path": rel,
            "title": p.name,
            "kind": "text",
            "toc": [],
            "html": f'<h1>{html.escape(p.name)}</h1><p class="muted">Archived plain-text snapshot (<code>{html.escape(rel)}</code>).</p><pre class="code-block doc-pre">{escaped}</pre>',
            "raw": raw,
        }

    (DATA_DIR / "docs-bundle.js").write_text(
        "window.__RCAI_DOCS__ = " + json.dumps(bundle, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )
    return len(bundle)


def build_hackathon_data():
    data = {
        "meta": {
            "event": "RCAI 2027 · 24-Hour AI Hackathon",
            "full_title": "Research Colloquium on Artificial Intelligence (RCAI 2027)",
            "tagline": "Grounded Intelligence — Pragmatic AI for Engineering, Employability & Enterprise",
            "host": "National Institute of Technology Calicut (NITC), Kerala, India",
            "organizers": "COEIR (FAIR) & CoE-AI (NITC), supported by NITCAA",
            "snapshot_date": "2026-12-02 IST",
            "primary_url": "https://rcai2027.nitc.ac.in/hackathon.php",
            "signup_url": "https://rcai2027.nitc.ac.in/hackathon/registrations/hackathon-signup.php",
            "login_url": "https://rcai2027.nitc.ac.in/hackathon/registrations/hackathon-login.php",
            "contact_email": "rcai2027@nitc.ac.in",
            "contact_phone": "+91 80788 40854",
        },
        "docs_catalog": [
            {"path": "docs/01-rules-discrepancies-and-checklist.md", "label": "01 · Rules, Discrepancies & Checklist", "category": "Core Playbooks", "summary": "Master timeline, 13 official conflicts, external eligibility, signup form constraints, IP/privacy clauses."},
            {"path": "docs/02-idea-submission-workbook.md", "label": "02 · Idea Submission Workbook", "category": "Core Playbooks", "summary": "3x250-word field templates, Theme 1 & Theme 2 deep breakdowns, 10 vetted 24h project blueprints."},
            {"path": "docs/03-models-and-architecture.md", "label": "03 · Open-Weight Models & Architecture", "category": "Core Playbooks", "summary": "Sarvam, gpt-oss, Gemma 3 & Mistral Small specs, licenses, VRAM footprints, Ollama commands, 5-layer design."},
            {"path": "docs/04-datasets-and-compliance.md", "label": "04 · Datasets & DPDP Compliance", "category": "Core Playbooks", "summary": "I-BLEND, NASA POWER, OPSD, GRID-INDIA/CEA, Presidio Indian PII recognizers, DPDP Act 2023 map."},
            {"path": "docs/05-24hr-runbook-and-demo-playbook.md", "label": "05 · 24h Runbook & Demo Playbook", "category": "Core Playbooks", "summary": "Workshop checklist, hour-by-hour build schedule, 3/4-person split, offline kit, Top-10 stall & pitch spine."},
            {"path": "docs/06-people-sponsors-and-ecosystem.md", "label": "06 · People, Sponsors & Ecosystem", "category": "Core Playbooks", "summary": "Chairs, all 18 speakers, committees, COEIR/FAIR, CoE-AI, NITCAA, 6 clubs, AHTREL, RegulationFlow, 2024 archive."},
            {"path": "docs/07-logistics-travel-and-budget.md", "label": "07 · Logistics, Travel & Budget", "category": "Core Playbooks", "summary": "External fees (₹3,000 incl. 18% GST), Jan 9–10 dual programme comparison, CLT/CCJ travel, packing list."},
            {"path": "docs/08-source-index.md", "label": "08 · Master Source Index", "category": "Core Playbooks", "summary": "Complete table of all 112 live URLs and 109 local archived files."},
            {"path": "RCAI-2027-Deep-Research.md", "label": "Original 27-Section Deep-Research Dossier", "category": "Dossier & Audits", "summary": "Complete verbatim 27-section baseline investigation report (2 Dec 2026)."},
            {"path": "sources/extracted/registration-forms-audit.md", "label": "Registration & Portal Form HTML Audit", "category": "Dossier & Audits", "summary": "Parsed form fields, maxlength=30 team name, NITC vs Other JS validation rules."},
            {"path": "sources/extracted/brochure2027.pdf.txt", "label": "Full Brochure Text (14 pp.)", "category": "Dossier & Audits", "summary": "Extracted text from brochure2027.pdf."},
            {"path": "sources/extracted/hackflyer2027.pdf.txt", "label": "Hackathon Flyer OCR Text", "category": "Dossier & Audits", "summary": "OCR text from hackflyer2027.pdf."},
            {"path": "sources/extracted/flyer2027.pdf.txt", "label": "General Colloquium Flyer OCR Text", "category": "Dossier & Audits", "summary": "OCR text from flyer2027.pdf."},
            {"path": "templates/idea-submission-template.md", "label": "Idea Submission Template (3x250w)", "category": "Templates", "summary": "Copy-ready Markdown template for the three portal fields."},
            {"path": "templates/prior-work-disclosure.md", "label": "Prior-Work & AI Disclosure Template", "category": "Templates", "summary": "Checklist for declaring reused code, datasets, weights, and AI assistants."},
            {"path": "templates/clarification-email.txt", "label": "Organizer Clarification Email Draft", "category": "Templates", "summary": "Ready-to-send email to rcai2027@nitc.ac.in covering deadlines, fees, and external eligibility."},
            {"path": "README.md", "label": "Repository README", "category": "Dossier & Audits", "summary": "Top-level repository overview and file map."},
        ],
        "dates": [
            {"id": "open", "stage": "Team Signup & Idea Portal Opens", "date_label": "30 Nov 2026, 23:59 IST", "iso": "2026-11-30T23:59:00+05:30", "status": "Published", "action": "Create external captain account and draft 3x250-word fields."},
            {"id": "idea_close", "stage": "Initial Registration & Idea Submission Closes", "date_label": "10 Dec 2026, 23:59 IST", "iso": "2026-12-10T23:59:00+05:30", "status": "Published (Hard Deadline)", "action": "Submit team details, 3x<=250-word fields, and prior-work disclosure."},
            {"id": "shortlist", "stage": "Shortlist & All-Team Feedback", "date_label": "17 Dec 2026", "iso": "2026-12-17T18:00:00+05:30", "status": "Published", "action": "Check captain email/portal for ~30 shortlisted teams (10 NITC + 20 External cap)."},
            {"id": "final_reg", "stage": "Final Shortlisted Team Registration", "date_label": "25 Dec 2026 (Conflict: 15 Dec on creg.php)", "iso": "2026-12-25T23:59:00+05:30", "status": "Conflict", "action": "Pay ₹3,000 external team fee only after clarifying 15 Dec vs 25 Dec with organizers."},
            {"id": "workshop", "stage": "Preparation / Intro Workshop", "date_label": "7 Jan 2027, 13:00–17:00 IST", "iso": "2027-01-07T13:00:00+05:30", "status": "Published", "action": "Arrive on NITC campus by 12:30; note exact rubric & submission upload instructions."},
            {"id": "build", "stage": "24-Hour In-Person Build", "date_label": "7 Jan 17:00 → 8 Jan 17:00 IST", "iso": "2027-01-07T17:00:00+05:30", "status": "Conflict (8–9 Jan on CoE-AI card)", "action": "Build, test, evaluate baseline, harden offline demo, submit by 8 Jan 17:00."},
            {"id": "showcase", "stage": "Top-10 Demo Floor / Stalls", "date_label": "9–10 Jan 2027 (Conflict: 10 Jan on general flyer)", "iso": "2027-01-09T09:00:00+05:30", "status": "Conflict", "action": "Stay available both Saturday & Sunday at NITC."},
            {"id": "top3", "stage": "Top-3 Winner Presentations (COEIR)", "date_label": "10 Jan 2027, 14:00–15:00 IST", "iso": "2027-01-10T14:00:00+05:30", "status": "Conflict (COEIR only)", "action": "Prepare 3-min/5-min deck; do not book early Sunday departure."},
            {"id": "awards", "stage": "Awards & Valedictory", "date_label": "10 Jan 2027, 16:30–17:00 IST", "iso": "2027-01-10T16:30:00+05:30", "status": "Published (Both Programmes)", "action": "Attend closing & awards before departing."},
        ],
        "discrepancies": [
            {"topic": "Final registration deadline", "version_a": "hackathon.php & hackflyer2027.pdf: Idea 10 Dec, Shortlist 17 Dec, Final 25 Dec", "version_b": "creg.php: Hackathon Registration Deadline 15 Dec 2026", "action": "Submit idea by 10 Dec; email rcai2027@nitc.ac.in before paying since 15 Dec precedes the 17 Dec shortlist."},
            {"topic": "Meaning of 'Registration Closes 10 Dec'", "version_a": "hackathon.php timeline splits 10 Dec (idea) and 25 Dec (final registration)", "version_b": "hackathon.php footer says 'Registration closes on 10 December 2026 at 23:59 IST'", "action": "Treat 10 Dec 23:59 IST as mandatory signup + idea cutoff."},
            {"topic": "Total prize pool", "version_a": "hackathon.php & hackflyer2027.pdf: ₹1,75,000 (75k+50k+25k+25k Popular)", "version_b": "flyer2027.pdf: Prizes worth up to ₹1.5 Lakh", "action": "Ranked prizes sum to ₹1.5L; Popular prize adds ₹25k. Confirm if ranked winners can stack Popular."},
            {"topic": "Hackathon build dates", "version_a": "hackathon.php, brochure2027.pdf, techpgm.php, COEIR: 7–8 Jan 2027", "version_b": "coeai.nitc.ac.in/upevents.php: 8–9 Jan 2027", "action": "Strong majority says 7–8 Jan; verify in writing before booking nonrefundable travel."},
            {"topic": "Finalist demo dates", "version_a": "hackathon.php & hackflyer2027.pdf: 9–10 Jan 2027", "version_b": "flyer2027.pdf: 10 Jan 2027", "action": "Plan stay through Sunday evening 10 Jan."},
            {"topic": "Saturday & Sunday schedules", "version_a": "NITC techpgm.php: 08:30 start, 5 masterclasses Sun 10:30–13:00, no Top-3 slot listed", "version_b": "COEIR rc2027: 08:00 start, Physical AI panel Sun 09:30, Top-3 hackathon talks Sun 14:00", "action": "Arrive early and prepare for a Top-3 presentation slot on Sunday 14:00."},
            {"topic": "Theme listing on COEIR", "version_a": "hackathon.php & hackflyer2027.pdf list both Energy and Digital Privacy themes", "version_b": "COEIR rc2027 summary mentions only Energy", "action": "Both themes are official; name your chosen theme clearly and verify if needed."},
            {"topic": "Refund policy", "version_a": "creg.php: No cancellation or refund once paid", "version_b": "policies.php: Conditional refund & duplicate-payment error clauses", "action": "Assume nonrefundable; do not pay until shortlisted & confirmed."},
            {"topic": "Project funding vs Hackathon prizes", "version_a": "cproject.php: Up to ₹1 Cr (NITC faculty+students only)", "version_b": "sponsors.php: 8–12 grants of ₹75k–₹6L; brochure: ₹25L/₹50L/₹1Cr", "action": "External hackathon teams compete for the ₹1.75L pool, not the NITC faculty grant call."},
        ],
        "prizes": [
            {"rank": "1st Prize", "amount": 75000, "label": "₹75,000", "basis": "Jury / Final Evaluation"},
            {"rank": "2nd Prize", "amount": 50000, "label": "₹50,000", "basis": "Jury / Final Evaluation"},
            {"rank": "3rd Prize", "amount": 25000, "label": "₹25,000", "basis": "Jury / Final Evaluation"},
            {"rank": "Popular Prize", "amount": 25000, "label": "₹25,000", "basis": "Attendee Feedback"},
        ],
        "fees": [
            {"category": "External Hackathon Team", "fee_inr": 3000, "cap": "Max 20 teams", "notes": "Per team (3–4 students), incl. 18% GST. Non-refundable once paid per creg.php."},
            {"category": "NITC Hackathon Team", "fee_inr": 1500, "cap": "Max 10 teams", "notes": "Requires @nitc.ac.in captain email on signup."},
            {"category": "Non-NITC Student Delegate (General Colloquium)", "fee_inr": 1500, "cap": "Early Bird (till 15 Dec)", "notes": "Individual colloquium pass (Late ₹2,000, Spot ₹2,500). Clarify if hackathon fee covers colloquium meals/sessions."},
        ],
        "ideas": [
            {"id": 1, "title": "Campus Energy Anomaly Triage", "theme": "Theme 1: Energy", "difficulty": "High Feasibility (Top Pick)", "core": "Replay 1-min building meter stream, forecast expected load conditioned on weather/calendar, flag abnormal intervals, output grounded operator incident card.", "data": "I-BLEND (IIIT-Delhi) + NASA POWER", "metrics": "Held-out MAE/RMSE vs persistence baseline; anomaly precision/recall; abstention on missing data", "risk": "Statistical anomaly != confirmed equipment fault; label as historical replay."},
            {"id": 2, "title": "Permission-Aware Enterprise RAG", "theme": "Theme 2: Privacy", "difficulty": "High Feasibility (Top Pick)", "core": "Multi-tenant doc pipeline enforcing pre-retrieval RBAC/ABAC, prompt-injection defense, local open-weight generation with citations, and instant access revocation.", "data": "Synthetic multi-tenant enterprise corpus + adversarial injection suite", "metrics": "0% unauthorized retrieval leakage; injection block rate; authorized QA accuracy; revocation latency", "risk": "Post-generation filtering or UI-only checks leak data."},
            {"id": 3, "title": "DPDP-Ready Indian PII Support-Ticket Gateway", "theme": "Theme 2: Privacy", "difficulty": "Fastest Privacy Demo", "core": "Detect & mask Indian PII (PAN, Aadhaar, GSTIN, UPI, phones, names) locally before LLM triage; reversible token vault for authorized DPO only.", "data": "Microsoft Presidio + custom Indian recognizers + Sarvam-M / Gemma 3 + synthetic tickets", "metrics": "Entity-level recall/F1 on Indian/Hinglish PII; routing utility post-masking; 0 PII in logs", "risk": "Missed spaced/transliterated IDs or unredacted debug logs."},
            {"id": 4, "title": "Solar PV Underperformance & Fault Triage", "theme": "Theme 1: Energy", "difficulty": "Medium-High", "core": "Compare PV generation against weather-conditioned clear-sky expectation, isolate inverter/soiling/shading residuals, generate maintenance ticket.", "data": "NASA POWER irradiance/temp + OPSD / public solar plant traces", "metrics": "Residual RMSE; synthetic fault recall; false alarm rate", "risk": "Reanalysis weather differs from on-site pyranometer irradiance."},
            {"id": 5, "title": "Deadline-Aware EV Fleet Charging Scheduler", "theme": "Theme 1: Energy", "difficulty": "Domain-Heavy", "core": "Optimize depot EV charging under feeder kW caps, Indian ToD tariffs, and departure deadlines with human dispatcher override.", "data": "Public/synthetic EV charging sessions + ToD tariff schedules + OR-Tools", "metrics": "Peak kW & tariff cost vs FIFO greedy baseline; 0 deadline/SoC violations", "risk": "Silently violating charger or battery SoC constraints."},
            {"id": 6, "title": "Battery State-of-Health & Thermal Triage", "theme": "Theme 1: Energy", "difficulty": "Domain-Heavy", "core": "Predict capacity fade/SoH from charge-discharge curves with conformal uncertainty bounds and technician escalation.", "data": "NASA / CALCE public battery cycling datasets", "metrics": "Cross-cell holdout MAE; conformal coverage; false-safe rate", "risk": "Overclaiming cross-chemistry safety guarantees."},
            {"id": 7, "title": "Consent & Purpose-Bound AI Document Gateway", "theme": "Theme 2: Privacy", "difficulty": "High Feasibility", "core": "Enforce DPDP purpose tags and live consent tokens prior to vector indexing/retrieval; live revocation wipes cache & blocks reuse.", "data": "Synthetic customer docs + consent ledger (SQLite) + Presidio", "metrics": "100% prohibited-purpose block rate; deletion propagation latency", "risk": "Claiming a checkbox alone equals legal DPDP compliance."},
            {"id": 8, "title": "Privacy-Preserving Smart Meter Analytics", "theme": "Cross-Theme (T1 + T2)", "difficulty": "Medium-High", "core": "Aggregate/noise-calibrate household smart-meter streams before central forecasting; measure forecast utility vs privacy leakage tradeoff.", "data": "I-BLEND / smart meter traces + calibrated aggregation", "metrics": "MAE vs aggregation granularity; linkage attack resistance", "risk": "Calling plain averaging 'differential privacy' without formal accounting."},
            {"id": 9, "title": "Architecture Privacy-Risk & Data-Flow Mapper", "theme": "Theme 2: Privacy", "difficulty": "Medium", "core": "Deterministically parse service/OpenAPI/YAML specs into a data-flow graph, detect unconsented/unencrypted PII flows, draft remediation via local LLM.", "data": "Synthetic microservice YAML/OpenAPI specs + graph policy rules", "metrics": "Detection precision/recall on seeded vulnerable architectures", "risk": "Generating generic diagrams without deterministic policy checks."},
            {"id": 10, "title": "Building Load-Shifting Recommender", "theme": "Theme 1: Energy", "difficulty": "Medium", "core": "Forecast next-24h non-critical/HVAC load and propose operator-approved shift schedules under comfort & tariff constraints.", "data": "I-BLEND + NASA POWER + commercial ToD tariffs", "metrics": "Peak demand & tariff cost vs rule-based baseline; comfort violations", "risk": "Assuming unrealistically large shiftable load fractions."},
        ],
        "models": [
            {"family": "Sarvam", "checkpoint": "sarvamai/sarvam-m", "params": "24B dense (on Mistral Small)", "license": "Apache 2.0", "memory": "~14–16 GB (Q4)", "strength": "English + 10 Indic languages; hybrid reasoning; strong for Indian PII/enterprise text", "caveat": "Older sarvam-2b/sarvam-1 checkpoints use a non-commercial Research License—use sarvam-m for Apache 2.0.", "url": "https://huggingface.co/sarvamai/sarvam-m"},
            {"family": "gpt-oss", "checkpoint": "openai/gpt-oss-20b", "params": "21B total / 3.6B active MoE", "license": "Apache 2.0", "memory": "~16 GB VRAM/unified (MXFP4)", "strength": "Fast local MoE reasoning, function calling, structured JSON; ollama run gpt-oss:20b", "caveat": "Requires harmony chat template in Transformers; verify 16 GB laptop headroom.", "url": "https://huggingface.co/openai/gpt-oss-20b"},
            {"family": "gpt-oss", "checkpoint": "openai/gpt-oss-120b", "params": "117B total / 5.1B active MoE", "license": "Apache 2.0", "memory": "~80 GB VRAM", "strength": "High-reasoning server-class open-weight checkpoint", "caveat": "Not laptop-runnable; requires 80 GB GPU server.", "url": "https://huggingface.co/openai/gpt-oss-120b"},
            {"family": "Gemma", "checkpoint": "google/gemma-3-4b-it / 12b-it / 27b-it", "params": "1B / 4B / 12B / 27B", "license": "Google Gemma Terms of Use", "memory": "4B Q4 ~3.5 GB · 12B ~8 GB · 27B ~17 GB", "strength": "Most reliable on standard student laptops (4B/12B); 128K context; multimodal text+image", "caveat": "Custom Gemma license (not Apache 2.0); accept terms on HF or pull via Ollama.", "url": "https://ai.google.dev/gemma/docs/core"},
            {"family": "Mistral Small", "checkpoint": "mistralai/Mistral-Small-3.1-24B-Instruct-2503", "params": "24B dense", "license": "Apache 2.0", "memory": "~14–16 GB (4-bit)", "strength": "128K context, strong function calling & enterprise RAG, multimodal", "caveat": "'Small' still needs 16 GB+ memory when quantized; test latency offline.", "url": "https://huggingface.co/mistralai/Mistral-Small-3.1-24B-Instruct-2503"},
        ],
        "datasets": [
            {"name": "I-BLEND (IIIT-Delhi)", "theme": "Theme 1: Energy", "summary": "52 months of 1-min electrical meter data from 7 Indian campus buildings + 10-min occupancy + calendar.", "caveat": "Historical 2013–2017 Delhi data; not NITC live telemetry and not appliance NILM.", "url": "https://doi.org/10.6084/m9.figshare.c.3893581", "paper_url": "https://www.nature.com/articles/sdata201915"},
            {"name": "NASA POWER API", "theme": "Theme 1: Energy", "summary": "Global solar irradiance, temperature, humidity & wind analysis-ready time series.", "caveat": "Reanalysis is not an operational forecast; cache slice locally.", "url": "https://power.larc.nasa.gov/"},
            {"name": "Open Power System Data (OPSD)", "theme": "Theme 1: Energy", "summary": "Versioned electricity load, wind/solar generation, and power-plant datasets.", "caveat": "Primarily European data; check upstream source licences.", "url": "https://open-power-system-data.org/"},
            {"name": "GRID-INDIA / NPP / CEA", "theme": "Theme 1: Energy", "summary": "Official Indian grid dispatch, ancillary services, and generation statistics.", "caveat": "Verify granularity & format before build; pre-download tables.", "url": "https://npp.gov.in/"},
            {"name": "Microsoft Presidio", "theme": "Theme 2: Privacy", "summary": "Modular PII analyzer & anonymizer (NER, regex, checksums); extend with PAN/Aadhaar/GSTIN/UPI recognizers.", "caveat": "Not a 100% recall guarantee or compliance certificate; benchmark false negatives.", "url": "https://github.com/microsoft/presidio"},
            {"name": "India DPDP Act 2023 & MeitY Rules", "theme": "Theme 2: Privacy", "summary": "Legal mandates on consent, purpose limitation, security safeguards (Sec 8), erasure, and breach penalties.", "caveat": "Reference official MeitY/Gazette text, not vendor marketing summaries.", "url": "https://www.meity.gov.in/data-protection-framework"},
        ],
        "chairs": [
            {"name": "Dr. Vinod Pathari", "role": "NITC Hackathon Chair", "affiliation": "Associate Prof., CSE, NIT Calicut", "expertise": "Information Security Management (BTech REC Calicut, MTech IITK, PhD IITB)", "contact": "pathari@nitc.ac.in", "url": "https://nitc.ac.in/department/computer-science-amp-engineering/faculty-and-staff/faculty/f6ebabe0-ef35-4efd-964a-59325844b7c5"},
            {"name": "Dr. Hiran V Nath", "role": "NITC Hackathon Chair", "affiliation": "Assistant Prof., CSE, NIT Calicut", "expertise": "Cyber Security, APT surveillance, malware forensics, US9959406B2 & US10262139B2, CRC nodal officer", "contact": "hiranvnath@nitc.ac.in", "url": "https://sites.google.com/site/hiranvnath/"},
            {"name": "Lijiya A", "role": "Hackathon Session (Organizing Committee)", "affiliation": "NIT Calicut", "expertise": "Assistive & sustainability AI (CoE-AI research)", "contact": "", "url": "https://rcai2027.nitc.ac.in/team.php"},
            {"name": "Ashraf Alam", "role": "Hackathon Session (Organizing Committee)", "affiliation": "NIT Calicut", "expertise": "Hackathon session coordination", "contact": "", "url": "https://rcai2027.nitc.ac.in/team.php"},
            {"name": "Bobby Rajagopal", "role": "Alumni Hackathon Chair (COEIR promo) & Steering Committee", "affiliation": "Head of AI & Digital Transformation, DSAT Consulting Services (UAE)", "expertise": "Enterprise AI architecture & industry outreach (NITC 1998)", "contact": "", "url": "https://coeir.org/rc2027/"},
            {"name": "Dipanjan Dutta", "role": "Alumni Hackathon Chair (COEIR promo) & Speaker", "affiliation": "Head of Solutions Engineering, Sanas AI, Bengaluru", "expertise": "Enterprise integration & speech/voice systems (NITC 1996)", "contact": "", "url": "https://rcai2027.nitc.ac.in/panel.php"},
        ],
        "speakers": [
            {"name": "Dipanjan Dutta", "role": "Head of Solutions Engineering, Sanas AI, Bengaluru", "batch": "1996", "focus": "Enterprise AI integration & voice systems"},
            {"name": "Harisankar Radhakrishnan", "role": "CEO, Technopark, Thiruvananthapuram", "batch": "—", "focus": "Kerala tech ecosystem & scaling"},
            {"name": "Anjana A Karumathil", "role": "Associate Professor of Practice, IIM Kozhikode", "batch": "2000", "focus": "Algorithmic transparency & accountable AI"},
            {"name": "Shabana K M", "role": "Senior Project Scientist, WSAI, IIT Madras", "batch": "2013", "focus": "AI in education & evaluation"},
            {"name": "Deepak Warrier", "role": "Chief AI Officer, Mstack AI, Bengaluru", "batch": "1998", "focus": "Enterprise AI strategy & ROI"},
            {"name": "Bhaswar Goswami", "role": "Co-founder & COO, Secondbrain.AI, Pune", "batch": "1998", "focus": "Productization & enterprise operations"},
            {"name": "Nikkitha Shanker", "role": "Co-founder & CEO, SuperBryn (SF Bay Area)", "batch": "2012", "focus": "AI testing, observability & failure detection"},
            {"name": "Anupama Reddy", "role": "Country Manager, Managed Services Delivery, HP, Gurugram", "batch": "—", "focus": "Enterprise service operations at scale"},
            {"name": "Shantanu Chandra", "role": "MD / Head of Applied Science, CIB Payments, JPMorganChase, Seattle", "batch": "1998", "focus": "Financial applied science & governance"},
            {"name": "Abbad Maliyekkal", "role": "Founder, IQUED/Pentadots; HTIC IITM Research Park", "batch": "2023", "focus": "Early-stage prototyping & healthcare"},
            {"name": "Abhilash Edacherian", "role": "Assistant Prof., King Khalid University (General Chair)", "batch": "1998", "focus": "Research-to-practice & COEIR"},
            {"name": "Pradeep Kumar Ashok", "role": "Senior Research Scientist, UT Austin (General Chair)", "batch": "1998", "focus": "Drilling automation & physical AI"},
            {"name": "S D Madhu Kumar", "role": "Professor, NIT Calicut; Chair CoE-AI (General Chair)", "batch": "—", "focus": "Cloud, cybersecurity & AI systems"},
            {"name": "Bobby Rajagopal", "role": "Head AI & Digital Transformation, DSAT Consulting, UAE", "batch": "1998", "focus": "Enterprise architecture & mentorship"},
            {"name": "Srijith P K", "role": "Associate Professor, IIT Hyderabad", "batch": "2002", "focus": "Probabilistic & Bayesian ML, uncertainty"},
            {"name": "Sukumaran Mathoor", "role": "IC Pro Solutions (NITC) / IXS Academy (COEIR)", "batch": "1981", "focus": "Industry 4.0 & employability"},
            {"name": "Nabeel P M", "role": "Principal Project Scientist, IIT Madras", "batch": "—", "focus": "Medical instrumentation & validation"},
            {"name": "Vinod Sankaranarayanan", "role": "Head, Digital Health & DPI, Thoughtworks, Bengaluru", "batch": "1998", "focus": "Digital Public Infrastructure & ownership"},
        ],
        "sponsors": [
            {"name": "AHTREL", "tier": "Hackathon Sponsor", "details": "Named on hackflyer2027.pdf & COEIR; no public sponsor brief or verified website found (do not confuse with Ather Energy).", "url": "https://rcai2027.nitc.ac.in/assets/file/hackflyer2027.pdf"},
            {"name": "RegulationFlow", "tier": "Bronze Sponsor", "details": "Enterprise privacy & AI governance workflow software (DPDP/GDPR/EU AI Act); related DPDPFlow product.", "url": "https://regulationflow.com/"},
        ],
        "clubs": [
            {"name": "AeroModelling Club / AeroUnwired", "url": "https://www.aerounwired.org/", "focus": "Drones, planes, rockets"},
            {"name": "Cyber Security Club (kattangalsec)", "url": "https://kattangalsec.in/", "focus": "Security & CTFs"},
            {"name": "Team Unwired", "url": "https://teamunwired.in/about", "focus": "SAE & engineering vehicles"},
            {"name": "Robotics Interest Group (RIG)", "url": "https://rignitc.com/", "focus": "Robotics & mechatronics"},
            {"name": "Open AI Student Collective (NITC)", "url": "https://coeir.org/rc2027/", "focus": "Listed on COEIR event page"},
            {"name": "AlgoZenith (NITC)", "url": "https://coeir.org/rc2027/", "focus": "Listed on COEIR event page"},
        ],
        "programme_nitc": {
            "saturday_9_jan": [
                ["08:30–09:30", "Registration / welcome"],
                ["09:30–10:30", "Inauguration, Director's address (GenAI → Grounded Intelligence)"],
                ["10:30–11:15", "Plenary: Pragmatic AI for Engineering"],
                ["11:30–13:00", "Panel 1: Trustworthy & Explainable AI"],
                ["13:00–14:00", "Lunch & Top-10 Hackathon Display"],
                ["14:00–15:30", "5 Parallel Technical Sessions (4 talks/topic)"],
                ["15:30–17:00", "Panel 2: What Makes AI Useful in Engineering"],
                ["18:00–19:30", "UnGoogleable Talks (3 entrepreneurs)"],
                ["19:30 onward", "Networking Dinner & Cultural Programme"],
            ],
            "sunday_10_jan": [
                ["09:00–09:15", "Recap"],
                ["09:15–10:00", "Industry Plenary: Enterprise AI — Business to Measurable Value"],
                ["10:30–13:00", "5 Parallel Hands-On Masterclasses"],
                ["13:00–14:00", "Lunch: Impossible / Really Hard Problems"],
                ["14:00–15:00", "Research Tasting Menu (Faculty funding pitches)"],
                ["15:00–16:30", "Panel 3: Employability in the Age of AI"],
                ["16:30–17:00", "Awards & Valedictory"],
            ],
        },
        "travel": {
            "address": "National Institute of Technology Calicut, NIT Campus P.O., Kozhikode, Kerala 673601, India",
            "map_url": "https://maps.app.goo.gl/cUtbP9fAWkPEQrnSA",
            "rail": "Kozhikode Railway Station (CLT), ~22–23 km northeast. Walk/auto (~800 m) to Palayam Bus Stand (or KSRTC Mofussil Stand ~2.7 km) for frequent buses toward Mukkam via Kunnamangalam & NIT/REC (~40–50 min), or direct taxi/auto.",
            "air": "Calicut International Airport (CCJ, Karipur), ~28–45 km depending on route (~60–90 min). Use the official prepaid airport taxi counter outside Arrivals (app cabs can be scarce).",
            "road": "Via Kunnamangalam (~7 km from NITC) on the Kozhikode–Kunnamangalam–Mukkam Road.",
        },
        "checklists": {
            "pre_submission": [
                "Verify all 3–4 team members are >=18 and enrolled in an engineering institute",
                "Send clarification email to rcai2027@nitc.ac.in (deadlines, external fee inclusions, 7–8 Jan dates)",
                "Lock team name (max 30 chars) and create External ('Other') account on hackathon-signup.php",
                "Draft 3 submission fields (each <=250 words; aim 200–230 words)",
                "Complete Prior-Work & AI Coding Assistant disclosure list",
                "Submit full application before 10 Dec 2026, 23:59 IST",
                "Wait for 17 Dec shortlist confirmation before paying ₹3,000 fee (non-refundable)",
            ],
            "pre_travel_and_kit": [
                "Confirm 7 Jan 13:00 workshop, 7–8 Jan build, and 9–10 Jan stay arrangements",
                "Book refundable lodging near Kattangal / Kunnamangalam / Kozhikode",
                "Pre-pull Ollama/HF open-weight models + dataset slices + pip/npm packages on 2 laptops + USB",
                "Pack College ID, Gov Photo ID, payment receipt, shortlist email, and printed 1-pagers",
                "Pack 4G/5G hotspot, power bank, surge-protected multi-socket strip, HDMI/USB-C adapters",
                "Verify zero real PII or secrets exist in repo, UI screenshots, or log files",
            ],
            "build_24h": [
                "0–2h: Lock API/data schema & verify 100% offline local model inference",
                "2–6h: End-to-end deterministic/baseline pipeline working end-to-end",
                "6–12h: Core AI integration + citations/constraints + sleep rotation",
                "12–16h: Pre-retrieval RBAC/Presidio gates + uncertainty fallback + human escalation + audit logs",
                "16–20h: Quantitative evaluation vs baseline + airplane-mode offline verification",
                "20–22h: Architecture slide, evidence table, prior-work disclosure & backup video",
                "22–24h: Feature freeze at 15:30, clean-start test, pitch rehearsal & upload by 17:00",
            ],
        },
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "hackathon-data.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    n_sources, n_local = build_sources()
    build_hackathon_data()
    n_docs = build_docs_bundle()
    hdata = (DATA_DIR / "hackathon-data.json").read_text(encoding="utf-8")
    sdata = (DATA_DIR / "sources.json").read_text(encoding="utf-8")
    (DATA_DIR / "bundle.js").write_text(
        f"window.__RCAI_DATA__ = {hdata};\nwindow.__RCAI_SOURCES__ = {sdata};\n",
        encoding="utf-8",
    )
    print(f"Generated data/sources.json ({n_sources} records, {n_local} local files), data/hackathon-data.json, data/bundle.js, and data/docs-bundle.js ({n_docs} rendered docs/texts)")
