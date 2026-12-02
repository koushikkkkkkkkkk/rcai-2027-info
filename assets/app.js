(function () {
  "use strict";

  const DATA = window.__RCAI_DATA__ || {};
  const SOURCES = window.__RCAI_SOURCES__ || [];
  const DOCS = window.__RCAI_DOCS__ || {};
  const main = document.getElementById("mainContent");
  const sidebar = document.getElementById("sidebar");
  const navToggle = document.getElementById("navToggle");

  const STORAGE_KEYS = {
    checks: "rcai2027_checklists_v1",
    draft: "rcai2027_idea_draft_v1",
    budget: "rcai2027_budget_v1",
  };

  let currentView = "brief";
  let currentDocPath = null;

  function esc(str) {
    return String(str == null ? "" : str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function countWords(text) {
    const t = String(text || "").trim();
    return t ? t.split(/\s+/).length : 0;
  }

  function formatCountdown(isoTarget) {
    const target = new Date(isoTarget).getTime();
    const now = Date.now();
    const diff = target - now;
    if (Number.isNaN(target)) return "TBD";
    if (diff <= 0) return "Passed / Active";
    const days = Math.floor(diff / 86400000);
    const hours = Math.floor((diff % 86400000) / 3600000);
    return `${days}d ${hours}h left`;
  }

  function loadJSON(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (_) {
      return fallback;
    }
  }

  function saveJSON(key, val) {
    try {
      localStorage.setItem(key, JSON.stringify(val));
    } catch (_) {}
  }

  function statusBadge(status) {
    const s = String(status || "");
    if (/conflict/i.test(s)) return `<span class="badge badge-warn">${esc(s)}</span>`;
    if (/999|404/i.test(s)) return `<span class="badge badge-danger">${esc(s)}</span>`;
    if (/published|200|verified/i.test(s)) return `<span class="badge badge-ok">${esc(s)}</span>`;
    return `<span class="badge badge-neutral">${esc(s)}</span>`;
  }

  function setRouteHash(hash) {
    if (window.location.hash !== hash) {
      window.location.hash = hash;
    } else {
      syncFromHash();
    }
  }

  function syncNavHighlight() {
    document.querySelectorAll(".nav-btn").forEach((b) => {
      const match = !currentDocPath && b.dataset.view === currentView;
      b.classList.toggle("active", match);
    });
    document.querySelectorAll("#sidebar a[data-doc]").forEach((a) => {
      a.classList.toggle("active", currentDocPath === a.dataset.doc);
    });
  }

  function syncFromHash() {
    const raw = window.location.hash || "#view=brief";
    if (raw.startsWith("#doc=")) {
      const path = decodeURIComponent(raw.slice(5));
      if (DOCS[path]) {
        currentDocPath = path;
        currentView = "doc";
      } else {
        currentDocPath = null;
        currentView = "docs";
      }
    } else if (raw.startsWith("#view=")) {
      currentDocPath = null;
      currentView = decodeURIComponent(raw.slice(6)) || "brief";
    } else {
      currentDocPath = null;
      currentView = "brief";
    }
    syncNavHighlight();
    render();
    window.scrollTo({ top: 0, behavior: "auto" });
  }

  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (sidebar.classList.contains("open")) {
        sidebar.classList.remove("open");
        navToggle.setAttribute("aria-expanded", "false");
      }
      setRouteHash(`#view=${btn.dataset.view}`);
    });
  });

  sidebar.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-doc]");
    if (a && sidebar.classList.contains("open")) {
      sidebar.classList.remove("open");
      navToggle.setAttribute("aria-expanded", "false");
    }
  });

  navToggle.addEventListener("click", () => {
    const open = sidebar.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", String(open));
  });

  window.addEventListener("hashchange", syncFromHash);

  function docHref(path) {
    if (DOCS[path]) return `#doc=${encodeURIComponent(path)}`;
    return esc(path);
  }

  function renderDocsHub() {
    const catalog = DATA.docs_catalog || [];
    const cats = Array.from(new Set(catalog.map((d) => d.category)));

    main.innerHTML = `
      <div class="section-head">
        <h1>Knowledge Docs Hub (${catalog.length} Formatted Playbooks, Audits &amp; Templates)</h1>
        <p>Every guide, template, OCR flyer extraction, form audit, and the original 27-section dossier renders cleanly inside this hub—no raw text walls.</p>
      </div>

      <div class="toolbar">
        <input id="docsHubFilter" type="search" class="input" placeholder="Search playbooks, models, DPDP, templates...">
        <a class="btn-subtle" href="#doc=docs/08-source-index.md">Open 112-Source Master Index</a>
      </div>

      <div id="docsHubGrid"></div>
    `;

    const grid = document.getElementById("docsHubGrid");
    const filter = document.getElementById("docsHubFilter");

    function draw(q) {
      const needle = (q || "").toLowerCase();
      let html = "";
      cats.forEach((cat) => {
        const items = catalog.filter(
          (d) => d.category === cat && [d.label, d.summary, d.path].join(" ").toLowerCase().includes(needle)
        );
        if (!items.length) return;
        html += `<h2 style="margin:18px 0 10px;font-size:18px;">${esc(cat)}</h2>`;
        html += `<div class="grid-3">`;
        html += items.map((d) => `
          <div class="doc-card">
            <div>
              <h3>${esc(d.label)}</h3>
              <p style="margin-top:6px;">${esc(d.summary)}</p>
            </div>
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
              <a class="btn-primary" href="${docHref(d.path)}">Read Formatted Doc</a>
              <a class="btn-subtle" href="${esc(d.path)}" target="_blank" rel="noopener noreferrer">Raw ↗</a>
            </div>
          </div>`).join("");
        html += `</div>`;
      });
      grid.innerHTML = html || `<p class="muted">No matching documents.</p>`;
    }

    filter.addEventListener("input", (e) => draw(e.target.value));
    draw("");
  }

  function renderDocViewer() {
    const doc = DOCS[currentDocPath];
    if (!doc) {
      renderDocsHub();
      return;
    }

    const catalog = DATA.docs_catalog || [];
    const idx = catalog.findIndex((c) => c.path === doc.path);
    const prev = idx > 0 ? catalog[idx - 1] : null;
    const next = idx >= 0 && idx < catalog.length - 1 ? catalog[idx + 1] : null;
    const toc = doc.toc || [];

    main.innerHTML = `
      <div class="doc-reader-bar">
        <div class="doc-breadcrumb">
          <a href="#view=docs">Knowledge Docs</a> / <span>${esc(doc.path)}</span>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
          <button type="button" class="btn-subtle" id="copyRawDocBtn">Copy Content</button>
          <a class="btn-subtle" href="${esc(doc.path)}" target="_blank" rel="noopener noreferrer">Open Raw File ↗</a>
        </div>
      </div>

      <div class="doc-layout">
        <article class="doc-paper">
          <div class="doc-prose" id="docProse">${doc.html}</div>
          <div class="doc-pager">
            <div>${prev ? `<a class="btn-subtle" href="${docHref(prev.path)}">← ${esc(prev.label)}</a>` : ""}</div>
            <div>${next ? `<a class="btn-primary" href="${docHref(next.path)}">${esc(next.label)} →</a>` : `<a class="btn-subtle" href="#view=docs">All Knowledge Docs</a>`}</div>
          </div>
        </article>

        ${toc.length ? `
          <aside class="doc-toc" aria-label="Document outline">
            <div class="doc-toc-title">On This Page</div>
            ${toc.map((h) => `<a href="#${esc(h.id)}" data-toc-id="${esc(h.id)}" class="${h.level === 3 ? "toc-l3" : ""}">${esc(h.text)}</a>`).join("")}
          </aside>
        ` : ""}
      </div>
    `;

    // Smoothly scroll to heading anchors without overwriting the #doc= route hash
    main.querySelectorAll(".doc-toc a[data-toc-id]").forEach((a) => {
      a.addEventListener("click", (e) => {
        e.preventDefault();
        const target = document.getElementById(a.dataset.tocId);
        if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    });

    document.getElementById("copyRawDocBtn").addEventListener("click", async (e) => {
      try {
        await navigator.clipboard.writeText(doc.raw || "");
        e.target.textContent = "Copied!";
        setTimeout(() => {
          e.target.textContent = "Copy Content";
        }, 1600);
      } catch (_) {
        e.target.textContent = "Use Open Raw File";
      }
    });
  }

  function renderBrief() {
    const rows = DATA.dates || [];
    const disc = DATA.discrepancies || [];
    const prizes = DATA.prizes || [];

    main.innerHTML = `
      <div class="section-head">
        <h1>Command Brief — External Team Snapshot</h1>
        <p>Everything verified for the RCAI 2027 24-Hour AI Hackathon at NIT Calicut (snapshot 2 Dec 2026 IST). Read the discrepancy register before paying fees or booking travel.</p>
      </div>

      <div class="kpi-strip">
        <div class="kpi-box warn">
          <div class="kpi-label">Idea Submission Closes</div>
          <div class="kpi-val">10 Dec 2026</div>
          <div class="kpi-note">23:59 IST · ${esc(formatCountdown("2026-12-10T23:59:00+05:30"))}</div>
        </div>
        <div class="kpi-box accent">
          <div class="kpi-label">External Team Fee</div>
          <div class="kpi-val">₹3,000 / team</div>
          <div class="kpi-note">3–4 students · incl. 18% GST · max 20 external teams</div>
        </div>
        <div class="kpi-box accent">
          <div class="kpi-label">Total Prize Pool</div>
          <div class="kpi-val">₹1,75,000</div>
          <div class="kpi-note">1st ₹75k · 2nd ₹50k · 3rd ₹25k · Popular ₹25k</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-label">On-Campus Window</div>
          <div class="kpi-val">7–10 Jan 2027</div>
          <div class="kpi-note">Workshop 7 Jan 13:00 · Build 7–8 Jan · Finals 9–10 Jan</div>
        </div>
      </div>

      <div class="banner-warn">
        <strong>Do Not Pay Yet:</strong> <code>creg.php</code> states registration fees are <strong>non-refundable</strong> once paid and lists a conflicting <strong>15 Dec</strong> deadline, even though the shortlist is published on <strong>17 Dec</strong>. Submit your team signup + 3x250-word idea by <strong>10 Dec 23:59 IST</strong> and email <a href="mailto:rcai2027@nitc.ac.in">rcai2027@nitc.ac.in</a> using our <a href="#doc=templates%2Fclarification-email.txt">clarification email draft</a>.
      </div>

      <div class="panel">
        <h2>Complete Date Sequence</h2>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Stage</th><th>Published Date / Time</th><th>Status</th><th>Action</th></tr>
            </thead>
            <tbody>
              ${rows.map((r) => `
                <tr>
                  <td><strong>${esc(r.stage)}</strong></td>
                  <td class="num">${esc(r.date_label)}</td>
                  <td>${statusBadge(r.status)}</td>
                  <td>${esc(r.action)}</td>
                </tr>`).join("")}
            </tbody>
          </table>
        </div>
      </div>

      <div class="panel">
        <h2>Discrepancy Register (${disc.length} Conflicts Found Across Official Sources)</h2>
        <div class="toolbar">
          <input type="search" id="discFilter" class="input" placeholder="Filter discrepancies (e.g. refund, date, prize, COEIR)...">
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Topic</th><th>Version A</th><th>Version B</th><th>Safest Action</th></tr>
            </thead>
            <tbody id="discBody"></tbody>
          </table>
        </div>
      </div>

      <div class="panel">
        <h2>Prize Breakdown</h2>
        <div class="grid-2">
          <div class="table-wrap">
            <table>
              <thead><tr><th>Award</th><th>Amount</th><th>Basis</th></tr></thead>
              <tbody>
                ${prizes.map((p) => `<tr><td><strong>${esc(p.rank)}</strong></td><td class="num">${esc(p.label)}</td><td>${esc(p.basis)}</td></tr>`).join("")}
              </tbody>
            </table>
          </div>
          <div>
            <h3>Jury &amp; Selection Reality Check</h3>
            <p class="muted">Each idea is reviewed by at least 3 reviewers (~30 teams shortlisted; feedback promised to all). Top 10 teams get demo stalls on 9–10 Jan. <strong>No named hackathon jury or weighted rubric is published publicly</strong>—prepare evidence across data grounding, baseline metrics, local open-weight models, security/privacy, and human escalation.</p>
            <p><a href="#doc=docs%2F01-rules-discrepancies-and-checklist.md">Read formatted rules &amp; discrepancies doc</a> · <a href="https://rcai2027.nitc.ac.in/hackathon.php" target="_blank" rel="noopener noreferrer">Official hackathon.php ↗</a></p>
          </div>
        </div>
      </div>
    `;

    const discBody = document.getElementById("discBody");
    const discFilter = document.getElementById("discFilter");
    function drawDisc(q) {
      const needle = (q || "").toLowerCase();
      const filtered = disc.filter((d) =>
        [d.topic, d.version_a, d.version_b, d.action].join(" ").toLowerCase().includes(needle)
      );
      discBody.innerHTML = filtered.map((d) => `
        <tr>
          <td><strong>${esc(d.topic)}</strong></td>
          <td>${esc(d.version_a)}</td>
          <td>${esc(d.version_b)}</td>
          <td>${esc(d.action)}</td>
        </tr>`).join("") || `<tr><td colspan="4" class="muted">No matching conflicts.</td></tr>`;
    }
    drawDisc("");
    discFilter.addEventListener("input", (e) => drawDisc(e.target.value));
  }

  function renderRules() {
    const budget = loadJSON(STORAGE_KEYS.budget, {
      teamSize: 4,
      travelPerPerson: 2500,
      nights: 4,
      hotelPerNightTotal: 3200,
      mealsAndMisc: 4000,
    });
    const fees = DATA.fees || [];
    const prog = DATA.programme_nitc || {};
    const travel = DATA.travel || {};

    main.innerHTML = `
      <div class="section-head">
        <h1>Rules, External Eligibility, Fees &amp; Travel</h1>
        <p>Verified portal constraints, legal/IP boundaries, external-team budget calculator, official NITC schedule, and Kozhikode travel routes.</p>
      </div>

      <div class="grid-2">
        <div class="panel">
          <h2>External Team Eligibility &amp; Portal Constraints</h2>
          <ul>
            <li><strong>Team Size:</strong> 3–4 students; Member 1 is Captain; 1 optional advisor. One team per participant.</li>
            <li><strong>Age &amp; Enrollment:</strong> All members &gt;= 18 years old and currently enrolled in an engineering college/institute in India.</li>
            <li><strong>Signup Portal Category:</strong> Choose <code>Other</code> (External) on <a href="https://rcai2027.nitc.ac.in/hackathon/registrations/hackathon-signup.php" target="_blank" rel="noopener noreferrer">hackathon-signup.php ↗</a>.</li>
            <li><strong>Exact Form Limits:</strong> Team name <code>maxlength="30"</code>; Institute name <code>maxlength="255"</code>; Password <code>minlength="8"</code>.</li>
            <li><strong>Idea Limits:</strong> 3 separate fields capped at <strong>250 words each</strong> + mandatory declaration of prior code, data, models, papers, and AI coding assistants.</li>
            <li><strong>Unresolved Edge Cases:</strong> Mixed-college teams, MCA/B.Sc/Diploma eligibility, and mixed NITC+External classification are not published—verify via email.</li>
          </ul>
          <p><a href="#doc=sources%2Fextracted%2Fregistration-forms-audit.md">Read formatted signup form HTML audit</a></p>
        </div>

        <div class="panel">
          <h2>External Team Budget Estimator (INR)</h2>
          <div class="grid-2">
            <div class="field-group">
              <div class="field-header"><label for="bSize">Team Size (3 or 4)</label></div>
              <select id="bSize" class="select">
                <option value="3" ${budget.teamSize == 3 ? "selected" : ""}>3 students</option>
                <option value="4" ${budget.teamSize == 4 ? "selected" : ""}>4 students</option>
              </select>
            </div>
            <div class="field-group">
              <div class="field-header"><label for="bTravel">Round-trip travel / member (₹)</label></div>
              <input id="bTravel" type="number" min="0" step="100" class="input" value="${esc(budget.travelPerPerson)}">
            </div>
            <div class="field-group">
              <div class="field-header"><label for="bNights">Hotel nights (external stay)</label></div>
              <input id="bNights" type="number" min="0" max="7" class="input" value="${esc(budget.nights)}">
            </div>
            <div class="field-group">
              <div class="field-header"><label for="bHotel">Lodging / night (team total ₹)</label></div>
              <input id="bHotel" type="number" min="0" step="100" class="input" value="${esc(budget.hotelPerNightTotal)}">
            </div>
          </div>
          <div class="field-group">
            <div class="field-header"><label for="bMisc">Meals, local transit, prints &amp; contingency (team total ₹)</label></div>
            <input id="bMisc" type="number" min="0" step="100" class="input" value="${esc(budget.mealsAndMisc)}">
          </div>
          <div class="banner-info" id="budgetSummary"></div>
        </div>
      </div>

      <div class="panel">
        <h2>Published Fee Categories (Incl. 18% GST)</h2>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Category</th><th>Fee (₹)</th><th>Cap / Tier</th><th>Notes</th></tr></thead>
            <tbody>
              ${fees.map((f) => `<tr><td><strong>${esc(f.category)}</strong></td><td class="num">₹${esc(f.fee_inr)}</td><td>${esc(f.cap)}</td><td>${esc(f.notes)}</td></tr>`).join("")}
            </tbody>
          </table>
        </div>
      </div>

      <div class="grid-2">
        <div class="panel">
          <h2>NITC Official Programme (9–10 Jan 2027)</h2>
          <h3>Saturday 9 January</h3>
          <div class="table-wrap"><table><tbody>
            ${(prog.saturday_9_jan || []).map((r) => `<tr><td class="num">${esc(r[0])}</td><td>${esc(r[1])}</td></tr>`).join("")}
          </tbody></table></div>
          <h3>Sunday 10 January</h3>
          <div class="table-wrap"><table><tbody>
            ${(prog.sunday_10_jan || []).map((r) => `<tr><td class="num">${esc(r[0])}</td><td>${esc(r[1])}</td></tr>`).join("")}
          </tbody></table></div>
          <p class="muted" style="margin-top:10px;">Note: COEIR's programme starts 30 min earlier and explicitly includes a <strong>Top-3 Hackathon Presentations</strong> slot on Sun 14:00–15:00.</p>
        </div>

        <div class="panel">
          <h2>NIT Calicut Travel &amp; Campus Access</h2>
          <p><strong>Address:</strong> ${esc(travel.address)}</p>
          <p><a class="btn-subtle" href="${esc(travel.map_url)}" target="_blank" rel="noopener noreferrer">Open Official Google Map ↗</a> <a class="btn-subtle" href="#doc=docs%2F07-logistics-travel-and-budget.md">Full Logistics Doc</a></p>
          <ul>
            <li><strong>By Rail (CLT):</strong> ${esc(travel.rail)}</li>
            <li><strong>By Air (CCJ):</strong> ${esc(travel.air)}</li>
            <li><strong>By Road:</strong> ${esc(travel.road)}</li>
          </ul>
          <p class="muted"><strong>Unpublished:</strong> Exact hackathon hall/building, overnight gate policy, hostel availability, and GPU/Wi-Fi quotas. Confirm before booking nonrefundable stays.</p>
        </div>
      </div>
    `;

    function updateBudget() {
      const size = Number(document.getElementById("bSize").value) || 4;
      const tr = Number(document.getElementById("bTravel").value) || 0;
      const nights = Number(document.getElementById("bNights").value) || 0;
      const hotel = Number(document.getElementById("bHotel").value) || 0;
      const misc = Number(document.getElementById("bMisc").value) || 0;
      saveJSON(STORAGE_KEYS.budget, { teamSize: size, travelPerPerson: tr, nights, hotelPerNightTotal: hotel, mealsAndMisc: misc });
      const total = 3000 + size * tr + nights * hotel + misc;
      const perPerson = Math.round(total / size);
      document.getElementById("budgetSummary").innerHTML =
        `<strong>Estimated External Team Total:</strong> ₹${total.toLocaleString("en-IN")} (includes ₹3,000 fixed team fee) · <strong>Per Member (${size}):</strong> ₹${perPerson.toLocaleString("en-IN")}`;
    }
    ["bSize", "bTravel", "bNights", "bHotel", "bMisc"].forEach((id) => {
      document.getElementById(id).addEventListener("input", updateBudget);
    });
    updateBudget();
  }

  function renderIdeas() {
    const draft = loadJSON(STORAGE_KEYS.draft, {
      teamName: "",
      theme: "Theme 1: Solving India's Energy Challenges",
      idea: "",
      business: "",
      demo: "",
      priorWork: "",
      aiTools: "Gemini / Claude / GitHub Copilot (scaffolding, docs, test generation)",
    });
    const ideas = DATA.ideas || [];

    main.innerHTML = `
      <div class="section-head">
        <h1>Idea Lab &amp; 3x250-Word Submission Drafter</h1>
        <p>Draft all three portal fields with live word-limit enforcement (autosaved in your browser), then explore 10 vetted 24-hour blueprints across both themes.</p>
      </div>

      <div class="panel">
        <div class="toolbar" style="justify-content:space-between;">
          <h2 style="margin:0;">Interactive Idea Submission Drafter (Portal Limits Enforced)</h2>
          <a class="btn-subtle" href="#doc=docs%2F02-idea-submission-workbook.md">Read Idea Workbook</a>
        </div>
        <div class="grid-2">
          <div class="field-group">
            <div class="field-header">
              <label for="dTeam">Team Name</label>
              <span class="counter" id="cTeam">0 / 30 chars</span>
            </div>
            <input id="dTeam" class="input" style="width:100%;" maxlength="40" placeholder="Max 30 characters" value="${esc(draft.teamName)}">
          </div>
          <div class="field-group">
            <div class="field-header"><label for="dTheme">Primary Theme</label></div>
            <select id="dTheme" class="select" style="width:100%;">
              <option ${draft.theme.includes("Theme 1") ? "selected" : ""}>Theme 1: Solving India's Energy Challenges</option>
              <option ${draft.theme.includes("Theme 2") ? "selected" : ""}>Theme 2: Enterprise &amp; Architecture — Digital Privacy-Aware AI</option>
              <option ${draft.theme.includes("Cross") ? "selected" : ""}>Cross-Theme (Energy + Privacy — verify eligibility)</option>
            </select>
          </div>
        </div>

        <div class="field-group">
          <div class="field-header">
            <label for="dIdea">1. Idea Description (Target 200–230 words; hard cap 250)</label>
            <span class="counter" id="cIdea">0 / 250 words</span>
          </div>
          <textarea id="dIdea" class="textarea" placeholder="Operator &amp; problem -> theme -> grounded dataset -> AI/ML method beyond a wrapper -> baseline metric -> uncertainty/safety boundary">${esc(draft.idea)}</textarea>
        </div>

        <div class="field-group">
          <div class="field-header">
            <label for="dBiz">2. Business Value (Target 200–230 words; hard cap 250)</label>
            <span class="counter" id="cBiz">0 / 250 words</span>
          </div>
          <textarea id="dBiz" class="textarea" placeholder="Buyer/operator -> current workflow -> measurable impact -> governance &amp; adoption constraints -> post-event path">${esc(draft.business)}</textarea>
        </div>

        <div class="field-group">
          <div class="field-header">
            <label for="dDemo">3. Deployment &amp; Demo Plan (Target 200–230 words; hard cap 250)</label>
            <span class="counter" id="cDemo">0 / 250 words</span>
          </div>
          <textarea id="dDemo" class="textarea" placeholder="End-to-end live demo -> pinned open-weight model &amp; hardware -> offline capability -> fallback &amp; human escalation -> 24h scope">${esc(draft.demo)}</textarea>
        </div>

        <div class="grid-2">
          <div class="field-group">
            <div class="field-header"><label for="dPrior">Pre-existing Code, Data, Models &amp; Papers Disclosure</label></div>
            <textarea id="dPrior" class="textarea" style="min-height:80px;" placeholder="e.g. I-BLEND dataset, Microsoft Presidio (MIT), openai/gpt-oss-20b (Apache 2.0)">${esc(draft.priorWork)}</textarea>
          </div>
          <div class="field-group">
            <div class="field-header"><label for="dAi">AI Coding Assistants Disclosure</label></div>
            <textarea id="dAi" class="textarea" style="min-height:80px;">${esc(draft.aiTools)}</textarea>
          </div>
        </div>

        <div class="toolbar">
          <button type="button" class="btn-primary" id="copyDraftBtn">Copy Markdown</button>
          <button type="button" class="btn-subtle" id="downloadDraftBtn">Download submission-draft.md</button>
          <span class="muted" id="draftMsg"></span>
        </div>
      </div>

      <div class="panel">
        <h2>10 Vetted Project Blueprints (Theme 1, Theme 2 &amp; Cross-Theme)</h2>
        <div class="toolbar">
          <select id="ideaThemeFilter" class="select">
            <option value="">All Themes (10)</option>
            <option value="Theme 1">Theme 1: Energy</option>
            <option value="Theme 2">Theme 2: Privacy</option>
            <option value="Cross-Theme">Cross-Theme</option>
          </select>
          <input id="ideaSearch" type="search" class="input" placeholder="Search blueprints, datasets, or metrics...">
        </div>
        <div class="table-wrap">
          <table>
            <thead><tr><th>#</th><th>Title &amp; Theme</th><th>24h Core Build</th><th>Grounded Data</th><th>Metrics &amp; Main Risk</th></tr></thead>
            <tbody id="ideasBody"></tbody>
          </table>
        </div>
      </div>
    `;

    function updateDraftUI() {
      const next = {
        teamName: document.getElementById("dTeam").value,
        theme: document.getElementById("dTheme").value,
        idea: document.getElementById("dIdea").value,
        business: document.getElementById("dBiz").value,
        demo: document.getElementById("dDemo").value,
        priorWork: document.getElementById("dPrior").value,
        aiTools: document.getElementById("dAi").value,
      };
      saveJSON(STORAGE_KEYS.draft, next);

      const tc = document.getElementById("cTeam");
      tc.textContent = `${next.teamName.length} / 30 chars`;
      tc.classList.toggle("over", next.teamName.length > 30);

      [
        ["cIdea", next.idea],
        ["cBiz", next.business],
        ["cDemo", next.demo],
      ].forEach(([cid, txt]) => {
        const w = countWords(txt);
        const el = document.getElementById(cid);
        el.textContent = `${w} / 250 words`;
        el.classList.toggle("over", w > 250);
      });
    }

    function buildDraftMarkdown() {
      const d = loadJSON(STORAGE_KEYS.draft, draft);
      return [
        `# RCAI 2027 Hackathon Submission Draft`,
        `- **Team Name (${d.teamName.length}/30 chars):** ${d.teamName}`,
        `- **Theme:** ${d.theme}`,
        ``,
        `## 1. Idea Description (${countWords(d.idea)}/250 words)`,
        d.idea,
        ``,
        `## 2. Business Value (${countWords(d.business)}/250 words)`,
        d.business,
        ``,
        `## 3. Deployment & Demo Plan (${countWords(d.demo)}/250 words)`,
        d.demo,
        ``,
        `## Prior Work & Third-Party Components Disclosure`,
        d.priorWork,
        ``,
        `## AI Coding Assistants Disclosure`,
        d.aiTools,
      ].join("\n");
    }

    ["dTeam", "dTheme", "dIdea", "dBiz", "dDemo", "dPrior", "dAi"].forEach((id) => {
      document.getElementById(id).addEventListener("input", updateDraftUI);
    });
    updateDraftUI();

    document.getElementById("copyDraftBtn").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(buildDraftMarkdown());
        document.getElementById("draftMsg").textContent = "Copied Markdown to clipboard.";
      } catch (_) {
        document.getElementById("draftMsg").textContent = "Clipboard blocked—use Download instead.";
      }
    });

    document.getElementById("downloadDraftBtn").addEventListener("click", () => {
      const blob = new Blob([buildDraftMarkdown()], { type: "text/markdown;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "rcai-2027-submission-draft.md";
      a.click();
      URL.revokeObjectURL(url);
    });

    const ideasBody = document.getElementById("ideasBody");
    const themeSel = document.getElementById("ideaThemeFilter");
    const searchEl = document.getElementById("ideaSearch");

    function drawIdeas() {
      const t = themeSel.value;
      const q = searchEl.value.toLowerCase();
      const rows = ideas.filter((item) => {
        if (t && !item.theme.includes(t)) return false;
        if (q && ![item.title, item.theme, item.core, item.data, item.metrics, item.risk].join(" ").toLowerCase().includes(q)) return false;
        return true;
      });
      ideasBody.innerHTML = rows.map((x) => `
        <tr>
          <td class="num"><strong>#${x.id}</strong></td>
          <td><strong>${esc(x.title)}</strong><br>${statusBadge(x.theme)}<br><span class="muted">${esc(x.difficulty)}</span></td>
          <td>${esc(x.core)}</td>
          <td>${esc(x.data)}</td>
          <td><strong>Metrics:</strong> ${esc(x.metrics)}<br><span class="muted"><strong>Risk:</strong> ${esc(x.risk)}</span></td>
        </tr>`).join("") || `<tr><td colspan="5" class="muted">No matching blueprints.</td></tr>`;
    }
    themeSel.addEventListener("change", drawIdeas);
    searchEl.addEventListener("input", drawIdeas);
    drawIdeas();
  }

  function renderTech() {
    const models = DATA.models || [];
    const datasets = DATA.datasets || [];

    main.innerHTML = `
      <div class="section-head">
        <h1>Open-Weight Models, Datasets &amp; Sovereign Architecture</h1>
        <p>Verified checkpoints, licenses, laptop vs GPU RAM footprints, offline serving commands, and Theme 1 + Theme 2 data/compliance sources.</p>
      </div>

      <div class="panel">
        <h2>Hackathon-Named Open-Weight Model Matrix</h2>
        <div class="toolbar">
          <select id="modelFilter" class="select">
            <option value="all">All Named Checkpoints (5)</option>
            <option value="apache">Apache 2.0 Only</option>
            <option value="laptop">Laptop-Feasible (&lt;=16 GB class)</option>
          </select>
          <a class="btn-subtle" href="#doc=docs%2F03-models-and-architecture.md">Full Architecture &amp; Migration Guide</a>
          <a class="btn-subtle" href="#doc=docs%2F04-datasets-and-compliance.md">Datasets &amp; DPDP Compliance Doc</a>
        </div>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Family &amp; Checkpoint</th><th>Params</th><th>License</th><th>Memory</th><th>Strength &amp; Caveat</th><th>Link</th></tr></thead>
            <tbody id="modelsBody"></tbody>
          </table>
        </div>
        <h3>Pre-Travel Local Caching Commands (Verify Offline Before Leaving)</h3>
        <pre class="code-block">ollama pull gemma3:4b          # Safe ~3.5 GB laptop fallback
ollama pull gpt-oss:20b        # ~16 GB unified memory / VRAM, Apache 2.0 MoE
ollama pull mistral-small3.1   # 24B Apache 2.0 if 16-24GB+ memory available</pre>
      </div>

      <div class="panel">
        <h2>Grounded Datasets &amp; Privacy Tools (Both Themes)</h2>
        <div class="grid-2">
          ${datasets.map((d) => `
            <div class="kpi-box">
              <div class="kpi-label">${esc(d.theme)}</div>
              <div class="kpi-val" style="font-size:17px;">${esc(d.name)}</div>
              <p style="margin:6px 0;">${esc(d.summary)}</p>
              <p class="muted" style="font-size:12.5px;margin:0 0 8px;"><strong>Caveat:</strong> ${esc(d.caveat)}</p>
              <a href="${esc(d.url)}" target="_blank" rel="noopener noreferrer">Official Source ↗</a>
              ${d.paper_url ? ` · <a href="${esc(d.paper_url)}" target="_blank" rel="noopener noreferrer">Data Paper ↗</a>` : ""}
            </div>`).join("")}
        </div>
      </div>

      <div class="panel">
        <h2>5-Layer Governed &amp; Sovereign Architecture (Recommended)</h2>
        <pre class="code-block">[1. Input &amp; Policy Gate]   -&gt; Auth/RBAC + Consent check + Local Presidio PII masking BEFORE indexing/prompts
         |
[2. Domain / Rules Core]   -&gt; Energy: chronological ML + physics/MILP | Privacy: pre-retrieval tenant filter
         |
[3. Open-Weight Inference] -&gt; Pinned local model (gpt-oss-20b / Gemma 3 / Mistral Small / Sarvam-M) + strict JSON citations
         |
[4. Fallback &amp; Escalation] -&gt; Missing data / low confidence / policy conflict -&gt; FAIL CLOSED + human approval queue
         |
[5. Observability &amp; Audit] -&gt; Log actor, decision, doc IDs, latency, overrides — verify ZERO raw PII in logs</pre>
      </div>
    `;

    const modelsBody = document.getElementById("modelsBody");
    const modelFilter = document.getElementById("modelFilter");
    function drawModels() {
      const mode = modelFilter.value;
      const rows = models.filter((m) => {
        if (mode === "apache") return m.license.includes("Apache");
        if (mode === "laptop") return !m.checkpoint.includes("120b");
        return true;
      });
      modelsBody.innerHTML = rows.map((m) => `
        <tr>
          <td><strong>${esc(m.family)}</strong><br><code class="mono">${esc(m.checkpoint)}</code></td>
          <td>${esc(m.params)}</td>
          <td>${statusBadge(m.license)}</td>
          <td class="num">${esc(m.memory)}</td>
          <td>${esc(m.strength)}<br><span class="muted"><strong>Caveat:</strong> ${esc(m.caveat)}</span></td>
          <td><a href="${esc(m.url)}" target="_blank" rel="noopener noreferrer">Model Card ↗</a></td>
        </tr>`).join("");
    }
    modelFilter.addEventListener("change", drawModels);
    drawModels();
  }

  function renderRunbook() {
    const lists = DATA.checklists || {};
    const state = loadJSON(STORAGE_KEYS.checks, {});

    function renderListBlock(key, title, items) {
      const checkedCount = items.filter((_, i) => state[`${key}_${i}`]).length;
      const pct = items.length ? Math.round((checkedCount / items.length) * 100) : 0;
      return `
        <div class="panel">
          <div class="field-header">
            <h2 style="margin:0;">${esc(title)}</h2>
            <span class="mono">${checkedCount} / ${items.length} (${pct}%)</span>
          </div>
          <div class="progress-track"><div class="progress-fill" style="width:${pct}%"></div></div>
          <div>
            ${items.map((txt, idx) => {
              const id = `${key}_${idx}`;
              const checked = !!state[id];
              return `
                <label class="checklist-item ${checked ? "done" : ""}">
                  <input type="checkbox" data-cid="${esc(id)}" ${checked ? "checked" : ""}>
                  <span>${esc(txt)}</span>
                </label>`;
            }).join("")}
          </div>
        </div>`;
    }

    main.innerHTML = `
      <div class="section-head">
        <h1>24-Hour Runbook, Checklists &amp; Demo Playbook</h1>
        <p>Persistent team checklists (saved locally in browser), 3/4-person role split, and pitch structure for Jan 7–10 at NIT Calicut.</p>
      </div>

      <div class="toolbar">
        <button type="button" class="btn-subtle" id="resetChecksBtn">Reset All Checkboxes</button>
        <a class="btn-subtle" href="#doc=docs%2F05-24hr-runbook-and-demo-playbook.md">Read Full Runbook</a>
      </div>

      ${renderListBlock("pre_sub", "Phase 1 · Pre-Submission (Before 10 Dec 2026)", lists.pre_submission || [])}
      ${renderListBlock("kit", "Phase 2 · Pre-Travel & Offline Contingency Kit (Before 7 Jan 2027)", lists.pre_travel_and_kit || [])}
      ${renderListBlock("build", "Phase 3 · 24-Hour Build Execution (7 Jan 17:00 → 8 Jan 17:00)", lists.build_24h || [])}

      <div class="grid-2">
        <div class="panel">
          <h2>3 vs 4 Member Role Split</h2>
          <ul>
            <li><strong>Role A (Captain / Integration / Pitch):</strong> Portal rules, prior-work log, live demo script, slides, timekeeping.</li>
            <li><strong>Role B (Data / ML / Evaluation):</strong> Chronological split, deterministic/persistence baseline, MAE / recall / leakage tests.</li>
            <li><strong>Role C (Local AI / Security / Backend):</strong> Ollama/vLLM serving, Presidio/RBAC/consent gates, fallback &amp; audit logs.</li>
            <li><strong>Role D (Frontend / Domain / QA):</strong> Clean operator UI, live adversarial red-team triggers, offline test runner. <em>(If 3 members: fold UI into A/C—never drop testing!)</em></li>
          </ul>
        </div>
        <div class="panel">
          <h2>Modular Pitch Spine (1-Min / 3-Min / 5-Min)</h2>
          <ol>
            <li><strong>Operator &amp; Pain:</strong> Exact user + decision, why generic AI fails.</li>
            <li><strong>Live Workflow:</strong> Grounded input -&gt; local open-weight model -&gt; human approval &amp; audit trail.</li>
            <li><strong>Measured Evidence:</strong> Baseline vs proposed metrics + 0 unauthorized leaks + latency.</li>
            <li><strong>Sovereign Control &amp; Failure Mode:</strong> Local weights, fail-closed escalation.</li>
            <li><strong>Honest Disclosure:</strong> Reused components vs 24h event-built contribution.</li>
          </ol>
        </div>
      </div>
    `;

    main.querySelectorAll('input[type="checkbox"][data-cid]').forEach((cb) => {
      cb.addEventListener("change", () => {
        const next = loadJSON(STORAGE_KEYS.checks, {});
        next[cb.dataset.cid] = cb.checked;
        saveJSON(STORAGE_KEYS.checks, next);
        renderRunbook();
      });
    });

    document.getElementById("resetChecksBtn").addEventListener("click", () => {
      saveJSON(STORAGE_KEYS.checks, {});
      renderRunbook();
    });
  }

  function renderPeople() {
    const chairs = DATA.chairs || [];
    const speakers = DATA.speakers || [];
    const sponsors = DATA.sponsors || [];
    const clubs = DATA.clubs || [];

    main.innerHTML = `
      <div class="section-head">
        <h1>People, Organizers, Speakers &amp; Ecosystem</h1>
        <p>Verified hackathon chairs, all 18 colloquium speakers, sponsors, and supporting NITC clubs. Note: chairs &amp; speakers are NOT confirmed hackathon judges.</p>
      </div>

      <div class="banner-info">
        <strong>Official Contacts:</strong> <a href="mailto:rcai2027@nitc.ac.in">rcai2027@nitc.ac.in</a> · <strong>+91 80788 40854</strong> · CoE-AI: <a href="mailto:office.coeai@nitc.ac.in">office.coeai@nitc.ac.in</a> · COEIR: <a href="mailto:info@coeir.org">info@coeir.org</a>
      </div>

      <div class="panel">
        <h2>Hackathon Chairs &amp; Session Leads</h2>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Name</th><th>Published Role</th><th>Affiliation &amp; Verified Background</th><th>Link</th></tr></thead>
            <tbody>
              ${chairs.map((c) => `
                <tr>
                  <td><strong>${esc(c.name)}</strong>${c.contact ? `<br><span class="mono">${esc(c.contact)}</span>` : ""}</td>
                  <td>${esc(c.role)}</td>
                  <td>${esc(c.affiliation)}<br><span class="muted">${esc(c.expertise)}</span></td>
                  <td><a href="${esc(c.url)}" target="_blank" rel="noopener noreferrer">Source ↗</a></td>
                </tr>`).join("")}
            </tbody>
          </table>
        </div>
      </div>

      <div class="panel">
        <h2>All 18 Published Panel &amp; Keynote Speakers</h2>
        <div class="toolbar">
          <input id="speakerFilter" type="search" class="input" placeholder="Search speakers by name, company, batch, or topic...">
        </div>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Name</th><th>Published Role / Affiliation</th><th>NITC Batch</th><th>Domain Angle</th></tr></thead>
            <tbody id="speakersBody"></tbody>
          </table>
        </div>
      </div>

      <div class="grid-2">
        <div class="panel">
          <h2>Sponsors</h2>
          ${sponsors.map((s) => `
            <div style="margin-bottom:12px;">
              <strong>${esc(s.name)}</strong> · ${statusBadge(s.tier)}<br>
              <span class="muted">${esc(s.details)}</span><br>
              <a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">Source ↗</a>
            </div>`).join("")}
        </div>
        <div class="panel">
          <h2>Supporting NITC Student Clubs</h2>
          <ul>
            ${clubs.map((cl) => `<li><a href="${esc(cl.url)}" target="_blank" rel="noopener noreferrer"><strong>${esc(cl.name)} ↗</strong></a> — ${esc(cl.focus)}</li>`).join("")}
          </ul>
          <p><a href="#doc=docs%2F06-people-sponsors-and-ecosystem.md">Read Full Committees &amp; 2024 Predecessor Doc</a></p>
        </div>
      </div>
    `;

    const sb = document.getElementById("speakersBody");
    const sf = document.getElementById("speakerFilter");
    function drawSpeakers(q) {
      const needle = (q || "").toLowerCase();
      const rows = speakers.filter((s) => [s.name, s.role, s.batch, s.focus].join(" ").toLowerCase().includes(needle));
      sb.innerHTML = rows.map((s) => `
        <tr>
          <td><strong>${esc(s.name)}</strong></td>
          <td>${esc(s.role)}</td>
          <td class="num">${esc(s.batch)}</td>
          <td>${esc(s.focus)}</td>
        </tr>`).join("") || `<tr><td colspan="4" class="muted">No matching speakers.</td></tr>`;
    }
    sf.addEventListener("input", (e) => drawSpeakers(e.target.value));
    drawSpeakers("");
  }

  function renderSources() {
    const cats = Array.from(new Set(SOURCES.map((s) => s.category)));

    main.innerHTML = `
      <div class="section-head">
        <h1>Master Source Library (${SOURCES.length} Verified References)</h1>
        <p>Every official page, PDF, flyer, template, dataset, model card, and profile is linked directly to <strong>both the live original URL</strong> and the <strong>formatted local archive</strong>.</p>
      </div>

      <div class="toolbar">
        <select id="srcCat" class="select">
          <option value="">All Categories (${SOURCES.length})</option>
          ${cats.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join("")}
        </select>
        <input id="srcSearch" type="search" class="input" placeholder="Search URL, title, file, or notes...">
        <a class="btn-subtle" href="#doc=docs%2F08-source-index.md">Open Complete File Inventory</a>
      </div>

      <div class="panel">
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Source</th><th>Category</th><th>Live URL</th><th>Local Archive / Doc</th><th>Status</th><th>Notes</th></tr>
            </thead>
            <tbody id="srcBody"></tbody>
          </table>
        </div>
      </div>
    `;

    const body = document.getElementById("srcBody");
    const catSel = document.getElementById("srcCat");
    const qEl = document.getElementById("srcSearch");

    function renderLocalLink(path, label) {
      if (DOCS[path]) {
        return `<a href="#doc=${encodeURIComponent(path)}">${esc(label)}</a>`;
      }
      return `<a href="${esc(path)}" target="_blank" rel="noopener noreferrer">${esc(label)} ↗</a>`;
    }

    function drawSources() {
      const cat = catSel.value;
      const q = qEl.value.toLowerCase();
      const rows = SOURCES.filter((s) => {
        if (cat && s.category !== cat) return false;
        if (q && ![s.title, s.category, s.live_url, s.local_path, s.notes].join(" ").toLowerCase().includes(q)) return false;
        return true;
      });
      body.innerHTML = rows.map((s) => {
        const localLinks = [];
        if (s.local_path) localLinks.push(renderLocalLink(s.local_path, "Archive"));
        if (s.local_html) localLinks.push(renderLocalLink(s.local_html, "HTML"));
        if (s.local_extracted) localLinks.push(renderLocalLink(s.local_extracted, "Extracted"));
        return `
          <tr>
            <td><strong>${esc(s.title)}</strong></td>
            <td>${esc(s.category)}</td>
            <td>${s.live_url ? `<a href="${esc(s.live_url)}" target="_blank" rel="noopener noreferrer">Open Source ↗</a>` : "—"}</td>
            <td>${localLinks.length ? localLinks.join(" · ") : '<span class="muted">External</span>'}</td>
            <td>${statusBadge(s.status)}</td>
            <td class="muted">${esc(s.notes)}</td>
          </tr>`;
      }).join("") || `<tr><td colspan="6" class="muted">No matching sources.</td></tr>`;
    }

    catSel.addEventListener("change", drawSources);
    qEl.addEventListener("input", drawSources);
    drawSources();
  }

  function render() {
    if (currentDocPath) {
      return renderDocViewer();
    }
    switch (currentView) {
      case "brief": return renderBrief();
      case "docs": return renderDocsHub();
      case "rules": return renderRules();
      case "ideas": return renderIdeas();
      case "tech": return renderTech();
      case "runbook": return renderRunbook();
      case "people": return renderPeople();
      case "sources": return renderSources();
      default: return renderBrief();
    }
  }

  syncFromHash();
})();
