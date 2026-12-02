#!/usr/bin/env python3
"""Verify JSON integrity, local file links, markdown relative links, JS syntax, and HTTP serving."""

import http.server
import json
import re
import socketserver
import subprocess
import threading
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def verify_json_and_sources():
    hdata = json.loads((ROOT / "data/hackathon-data.json").read_text(encoding="utf-8"))
    sdata = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
    assert len(hdata["ideas"]) == 10, "Expected 10 ideas"
    assert len(hdata["speakers"]) == 18, "Expected 18 speakers"
    assert len(sdata) >= 100, "Expected >=100 sources"

    missing = []
    bad_urls = []
    for rec in sdata:
        url = rec.get("live_url", "")
        if url and not url.startswith("https://"):
            bad_urls.append(url)
        for key in ("local_path", "local_html", "local_extracted"):
            rel = rec.get(key) or ""
            if rel and not (ROOT / rel).exists():
                missing.append((rec["title"], key, rel))

    assert not bad_urls, f"Invalid live URLs: {bad_urls}"
    assert not missing, f"Missing local source targets: {missing}"
    print(f"[OK] JSON & sources verified: {len(sdata)} source records, 0 missing local files")


def verify_markdown_links():
    md_files = [ROOT / "README.md"] + sorted((ROOT / "docs").glob("*.md")) + sorted((ROOT / "templates").glob("*.md"))
    link_re = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    broken = []
    for mf in md_files:
        text = mf.read_text(encoding="utf-8")
        for m in link_re.finditer(text):
            target = m.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path = target.split("#", 1)[0]
            if not target_path:
                continue
            resolved = (mf.parent / target_path).resolve()
            if not resolved.exists():
                broken.append((str(mf.relative_to(ROOT)), target))
    assert not broken, f"Broken relative markdown links: {broken}"
    print(f"[OK] Verified relative links across {len(md_files)} markdown files (0 broken)")


def verify_html_and_js():
    html_text = (ROOT / "index.html").read_text(encoding="utf-8")
    href_re = re.compile(r'(?:href|src)="([^"]+)"')
    broken = []
    for m in href_re.finditer(html_text):
        target = m.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        if not (ROOT / target).exists():
            broken.append(target)
    assert not broken, f"Broken local refs in index.html: {broken}"

    for js_file in ("assets/app.js", "data/bundle.js", "data/docs-bundle.js"):
        subprocess.run(["node", "--check", str(ROOT / js_file)], check=True)

    # Verify every #doc= link in index.html and every docs_catalog entry exists in docs-bundle.js
    bundle_json = (ROOT / "data/docs-bundle.js").read_text(encoding="utf-8")
    docs_map = json.loads(bundle_json.split("window.__RCAI_DOCS__ = ", 1)[1].rstrip(";\n "))
    hdata = json.loads((ROOT / "data/hackathon-data.json").read_text(encoding="utf-8"))
    for entry in hdata.get("docs_catalog", []):
        assert entry["path"] in docs_map, f"Missing from docs-bundle: {entry['path']}"
    for m in re.finditer(r'href="#doc=([^"]+)"', html_text):
        assert m.group(1) in docs_map, f"Missing #doc target in index.html: {m.group(1)}"
    print(f"[OK] index.html, Node JS syntax, and docs-bundle ({len(docs_map)} docs) verified")


def verify_http_server():
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(ROOT), **kwargs)
        def log_message(self, format, *args):
            pass

    with socketserver.TCPServer(("127.0.0.1", 0), QuietHandler) as httpd:
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        try:
            for path in [
                "index.html",
                "assets/style.css",
                "assets/app.js",
                "data/bundle.js",
                "data/hackathon-data.json",
                "data/sources.json",
                "docs/08-source-index.md",
                "sources/hackflyer2027.pdf",
                "RCAI-2027-Deep-Research.html",
            ]:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/{path}", timeout=5) as resp:
                    assert resp.status == 200, f"Unexpected HTTP status {resp.status} for {path}"
        finally:
            httpd.shutdown()
    print("[OK] Local HTTP static server smoke test passed (all 9 endpoints returned 200)")


def verify_file_sizes():
    oversized = []
    for f in ROOT.rglob("*"):
        if f.is_file() and f.name != "RCAI-2027-Source-Archive.zip" and ".git" not in f.parts:
            mb = f.stat().st_size / (1024 * 1024)
            if mb > 95:
                oversized.append((str(f.relative_to(ROOT)), round(mb, 2)))
    assert not oversized, f"Files near/over GitHub 100MB limit: {oversized}"
    print("[OK] All tracked files are well under GitHub's 100 MB limit")


if __name__ == "__main__":
    verify_json_and_sources()
    verify_markdown_links()
    verify_html_and_js()
    verify_http_server()
    verify_file_sizes()
    print("ALL VERIFICATION CHECKS PASSED")
