# Best Practices for Software Engineer Resumes & Personal Resume Repositories in the AI-Recruiting-Agent Era (2025–2026)

> **Scope:** Primary-source research grounded in official specifications, peer-reviewed / arXiv studies, and first-party recruiting platform documentation, paired with an empirical audit of `ZhengHe-MD/resume` (`RenderCV v2.8` / Typst 0.15.1 → GitHub Pages at `https://zhenghe-md.github.io/resume/`).
> **Date:** December 2026

---

## Executive Summary & Signal Maturity Matrix

In 2025–2026, technical recruiting split into two simultaneous pipelines:

1. **Inbound ATS + LLM Criteria Screening** (e.g., Ashby AI-Assisted Application Review, Greenhouse Structured/Orchestrated Hiring, LinkedIn Hiring Assistant): Parses submitted PDFs/profiles into structured text and scores them against explicit job criteria (*meets / does not meet / undecided*) while keeping humans in the loop for final advancement.
2. **Outbound AI Sourcing Agents** (e.g., SeekOut, Juicebox / PeopleGPT, LinkedIn Hiring Assistant): Runs semantic/vector search across hundreds of millions of public profiles—cross-referencing **GitHub repositories, academic publications, technical articles, and personal web pages**—to verify "proof of work" and bypass an inbound funnel flooded by AI-generated spam ("workslop").

Because of this split, optimizing a software engineer's resume repository is **not** about tricking black-box keyword filters. It is about **eliminating machine-parsing friction**, **anchoring an unambiguous public identity graph**, and **maximizing verifiable engineering specificity** so both LLM evaluators and skeptical human hiring managers converge on the same high-signal conclusion.

### Signal Maturity Matrix

| Category | Practices | Evidence Status (2025–2026) | Priority for This Repo |
| :--- | :--- | :--- | :--- |
| **Proven, High-ROI** | Clean, single-column reading-order PDF text stream (no PUA icon junk, no soft-hyphen word breaks); explicit canonical skill names + scale metrics; verifiable proof-of-work links (GitHub, IEEE, InfoQ, Blog); consistent dates/titles across EN/ZH; semantic HTML with valid `<title>`, meta tags, and Schema.org `ProfilePage` + `Person` JSON-LD (`sameAs` identity graph). | Widely consumed today by ATS parsers, Google Search / Knowledge Graph, SeekOut, Juicebox, LinkedIn, and human reviewers. | **P0 / P1 (Must-do)** |
| **Low-Cost, Emerging / Speculative** | Serving clean Markdown twins (`resume.md`, `resume-en.md`) with `<link rel="alternate" type="text/markdown">`; publishing `llms.txt` and `llms-full.txt`; exporting standard JSON Resume (`resume.json` v1.0.0); root-level `robots.txt` allowing AI search bots (`OAI-SearchBot`, `PerplexityBot`). | **Not** used for Google Search ranking (per Google's John Mueller), but actively used in **B2A / coding-agent / direct-fetch workflows** (Cursor, Claude Code, Mintlify, Cloudflare Markdown for Agents) and cheap to auto-generate on every `make build`. | **P1 (Auto-generate at near-zero maintenance)** |
| **Experimental / High-Effort Niche** | Personal remote **MCP (Model Context Protocol) server** exposing resume/project tools over Streamable HTTP or `stdio` (e.g., `jsonresume/mcp` or FastMCP). | Great portfolio *demo* if targeting AI-tooling / developer-platform roles, but almost no mainstream recruiter uses a candidate's custom MCP server for hiring today. | **P3 (Optional showcase, not a core dependency)** |
| **Counterproductive / Harmful Anti-Patterns** | Hidden white-text / 1pt / metadata **prompt injection** or keyword stuffing; generic LLM-polished "workslop" phrasing; image-only or unverified multi-column PDFs; broken links; contradictory timelines across EN/ZH or LinkedIn. | Actively detected and penalized by adversarial document pipelines (`arXiv:2605.28999`), triggers hiring-manager trust rejection (Greenhouse reports), or silently corrupts ATS parsing. | **Avoid strictly** |

---

## 1. How AI Recruiting Agents & Modern ATS Actually Work (2025–2026)

### 1.1 Inbound ATS & LLM Criteria Screening
* **Ashby (AI-Assisted Application Review & AI Talent Rediscovery):** Evaluates incoming resumes against custom job-specific criteria configured by the hiring team (distinguishing must-haves vs. nice-to-haves), producing a per-criterion verdict (*meets*, *does not meet*, or *undecided*) and an **AI Job Criteria Met Percentage**, while preserving original resume rendering for human decision-making ([Ashby](https://www.ashbyhq.com/)). Its *AI Talent Rediscovery* also semantically re-evaluates past applicants and automatically refreshes stale work history/education from public sources.
* **Greenhouse (Orchestrated Hiring & AI Ecosystem):** Uses structured parsing, optional anonymization, and scorecard-mapped evaluation, and supports external AI integrations including Model Context Protocol (MCP) connectors ([Greenhouse](https://www.greenhouse.com/)). Greenhouse's 2025–2026 hiring reports emphasize that enterprise ATS platforms generally rely on explicit knockout questions and human-in-the-loop review rather than opaque AI auto-rejections—but massive inbound AI spam has caused severe reviewer fatigue.
* **LinkedIn Hiring Assistant:** Converts natural-language recruiter briefs into structured market-mapping queries across LinkedIn's graph, evaluates applicants against approved project skills, and drafts outreach with human approval gates ([LinkedIn Talent Solutions](https://business.linkedin.com/talent-solutions)).

### 1.2 Outbound AI Sourcing Agents (Proof-of-Work Indexing)
Because inbound funnels are saturated with AI-tailored applications, technical recruiters increasingly rely on outbound AI sourcing agents that verify engineering claims against primary public artifacts:
* **SeekOut:** Indexes over 1 billion profiles including **GitHub repositories, commit/language depth, patents, and scientific publications**, scoring engineers on actual code/research footprint rather than self-reported resume buzzwords ([SeekOut](https://www.seekout.com/)).
* **Juicebox (PeopleGPT):** Indexes 800M+ profiles across 30+ web sources via semantic vector search (built on Amazon OpenSearch), explicitly aggregating **GitHub activity, technical publications, speaking engagements, and personal websites** to answer natural-language queries such as *"Senior Go backend engineer with distributed tracing and observability experience"* ([Juicebox](https://juicebox.ai/)).

### 1.3 What Academic Audits Reveal About LLM Resume Screeners
Recent peer-reviewed and arXiv evaluations (2025–2026) reveal three critical properties of LLM-based resume evaluation that directly inform how to structure a resume:

1. **Decision-Basis Fragility & Naming Sensitivity:** In *"Validating the Decision Basis of LLM Resume Screeners"* (Cho, Berman, & Black, Dec 2026, arXiv), testing 10 LLMs with controlled single-variable resume edits showed that models frequently weigh equivalent qualifications inconsistently based on minor formatting or naming variations (e.g., how interchangeable technologies are named), and improving a single qualification sometimes leaves scores unchanged or lower.
   * *Implication:* Never force an LLM to infer standard stack names from vague descriptions. Use **canonical, unambiguous technology names** (e.g., `OpenTelemetry Collector`, `Jaeger`, `Prometheus`, `VictoriaMetrics`, `Go`, `gRPC`, `Thrift`, `Zoekt`) directly inside both Experience bullets and the Skills section.
2. **External Validity Limits on Ambiguous Resumes:** In *"Measuring Validity in LLM-based Resume Screening"* (Castleman, Shen, Metevier, Springer, & Korolova, Feb 2026, arXiv), controlled pairwise tests found that general-purpose LLMs struggle to reliably distinguish objectively stronger candidates when resumes lack concrete, comparable signals.
   * *Implication:* **Concrete scale, scope, and verifiable outcomes** (e.g., *"migrated 200+ → 700+ microservices"*, *"led 2–10 engineers"*, *"tail-based sampling via OpenTelemetry Collector"*) create crisp, high-separation evidence for criteria-based rubrics.
3. **RAG-Grounded Verification:** Multi-agent RAG resume screening pipelines (2025–2026 CVPR/NAACL workshops and frameworks like AutoScreen-FW) dynamically retrieve external grounding data—institutions, publications, and linked artifacts—rather than trusting standalone PDF text.
   * *Implication:* Making your public resume page, publications (IEEE/InfoQ), and GitHub profile **machine-linkable and consistent** directly improves RAG grounding.

---

## 2. Empirical Audit of This Repository (`ZhengHe-MD/resume`)

Inspecting the actual source files (`resume.zh.yaml`, `resume.en.yaml`, `index.html`, `Makefile`, `.github/workflows/deploy.yml`) and running `pdfinfo` + `pdftotext` against the built artifacts (`dist/resume-en.pdf`, `dist/resume.pdf`, `dist/resume-en.html`, `dist/resume.html`, `build/resume.en.md`, `build/resume.zh.md`) uncovered several **concrete, immediate bugs and structural gaps**:

### 2.1 PDF Parsing & Text-Stream Issues (Verified via `pdftotext` & `pdfinfo`)
* **What works well already:** Typst 0.15.1 produces clean **Tagged PDF 1.7** documents (`Tagged: yes`, `Title: He Zheng - CV`, `Author: He Zheng`, `Encrypted: no`), which is far superior to legacy LaTeX or Canva/Figma image-based PDFs ([Typst Docs](https://typst.app/docs/), [RenderCV Docs](https://docs.rendercv.com/)).
* **Bug 1 — Date-Column Stream Reordering:** In RenderCV's `classic` theme, dates are rendered in a right-hand grid column. Running `pdftotext dist/resume-en.pdf -` outputs every date **after** the entire entry's bullets—and even displaces `Dec 2015` (from **Awards → National Scholarship**) to the **very bottom of the document after `Languages & Interests`**. Naive text-stream ATS parsers or LLM chunkers can misassociate `Apr 2019 – present` with `iQIYI, Inc` (which immediately follows it in the text stream) rather than `PalFish, Inc`.
* **Bug 2 — Private Use Area (PUA) Icon Junk in Contact Lines:** Because `design.header.connections.show_icons: true`, `pdftotext` prefixes every contact field with FontAwesome PUA codepoints (`\uf3c5`, `\uf0e0`, `\uf095`, `\uf0c1`, `\uf09b`), e.g., ` ranchardzheng@gmail.com` and ` ZhengHe-MD`. Furthermore, `display_urls_instead_of_usernames: false` causes plain-text extractors (which drop PDF link annotations) to see bare `ZhengHe-MD` with no `github.com/` prefix.
* **Bug 3 — Justified Hyphenation Corrupts Keywords:** `typography-alignment: "justified"` causes Typst to hyphenate line breaks. In `pdftotext`, English words get soft hyphens (`ques­tion`, `manage­ment`), and in `dist/resume.pdf` (Chinese), `tail-based` wraps at the hyphen and extracts as `tailbased`—silently breaking exact-match search for `tail-based sampling`.

### 2.2 HTML & Markdown Artifact Bugs
* **Bug 4 — Empty `<title>` Tags in RenderCV HTML:** Both `dist/resume-en.html` and `dist/resume.html` currently emit an empty `<title></title>` element. Search engines, link previews, and AI browsers rely on `<title>` for document identification.
* **Bug 5 — Missing Slash in RenderCV Markdown Website Link:** Both `build/resume.en.md` and `build/resume.zh.md` render `- Website: [zhenghe-md.github.ioblog](https://zhenghe-md.github.io/blog/)` (RenderCV's URL display formatter strips the `/` before `blog`).
* **Gap 6 — No Machine-Readable Endpoints Published to `dist/`:** RenderCV already generates `build/resume.zh.md` and `build/resume.en.md` on every build, yet `Makefile` never copies or publishes them into `dist/`. There is also no `dist/llms.txt`, `dist/llms-full.txt`, `dist/resume.json`, Schema.org JSON-LD, OpenGraph/canonical metadata, or `sitemap.xml`.

### 2.3 Content & Cross-Language Parity Gaps
* **Gap 7 — Third-Person Summary in `resume.en.yaml`:** The English summary is written in third person (*"He has earned..."*, *"he also has..."*, *"He leads..."*), which is non-standard for engineering resumes and reads awkwardly to both human hiring managers and LLM evaluators.
* **Gap 8 — Severe ZH ↔ EN Content & Seniority Disparity:**
  * `resume.zh.yaml` lists `技术专家` (Staff/Principal / Tech Lead) at PalFish and `高级软件工程师` (Senior SWE) at iQIYI; `resume.en.yaml` down-levels both to generic `Software Engineer`.
  * `resume.en.yaml` omits the entire **Observability Platform** bullet (Prometheus → VictoriaMetrics cluster, unified deploy/SQL/alert/RBAC event correlation), omits all **scale metrics** (`200+ → 700+` microservices, `2–10` person team, `40+` tech talks, `100+` interviews), and omits both **InfoQ publications**.
* **Gap 9 — Temporal Contradiction in `resume.zh.yaml`:** The PalFish entry has `end_date: present` (`2019.04 – 至今`), yet the Summary writes `"在上家公司的技术中台部门带领一个服务端研发小组，有 2 年团队管理经验"` (*"at my previous company..."*). Both human reviewers and LLM consistency checkers immediately flag `end_date: present` contradicting `"previous company"`.
* **Gap 10 — Missing Skills & Identity Links:** `resume.en.yaml`'s Skills section omits `OpenTelemetry`, `Jaeger`, `VictoriaMetrics`, `Zoekt`, `Distributed Tracing`, `Observability`, and `BPMN 2.0` despite them being the candidate's signature strengths. Neither resume includes LinkedIn or ORCID links, and the Chinese bullets reference the two blog/InfoQ articles by title in plain text instead of hyperlinking them.

---

## 3. Section A: Repository & Machine-Readable Endpoints (Auto-Generated on `make build`)

All machine-readable endpoints should be **derived deterministically from `resume.en.yaml` and `resume.zh.yaml` during `make build`** via a small Python script (e.g., `scripts/build_site.py`, run with `uv run`). That keeps YAML as the single source of truth with zero ongoing manual drift.

### A.1 Proven, High-ROI Web & PDF Layer

1. **Schema.org `ProfilePage` + `Person` JSON-LD in `index.html`** *(Proven)*
   * Per [Google Search Central — ProfilePage Structured Data](https://developers.google.com/search/docs/appearance/structured-data/profile-page), [Schema.org/ProfilePage](https://schema.org/ProfilePage), [Schema.org/Person](https://schema.org/Person), and [W3C JSON-LD 1.1](https://www.w3.org/TR/json-ld11/), embed a `<script type="application/ld+json">` block in `index.html` wrapping a `ProfilePage` around a `mainEntity` of type `Person`.
   * Use a stable `@id` (`https://zhenghe-md.github.io/resume/#person`), explicit `jobTitle`, `knowsAbout` (e.g., `Distributed Tracing`, `Observability`, `OpenTelemetry`, `Go`, `Microservices`, `Code Search`, `Zoekt`), `alumniOf` (Renmin University of China, UIBE), and a rich `sameAs` array linking all authoritative profiles (GitHub, Blog, LinkedIn, ORCID, IEEE author profile / papers, InfoQ articles) for Knowledge Graph entity disambiguation.
   * Add standard `<meta name="description">`, `<link rel="canonical" href="https://zhenghe-md.github.io/resume/">`, and OpenGraph tags (`og:title`, `og:description`, `og:url`, `og:type="profile"`).

2. **Post-Process `dist/resume.html` and `dist/resume-en.html`** *(Proven)*
   * Patch RenderCV's empty `<title></title>` to `<title>郑鹤 — 简历</title>` and `<title>He Zheng — Resume</title>`.
   * Add `<link rel="canonical">` and `<link rel="alternate" type="text/markdown" href="./resume-en.md">` (and `./resume.md` for ZH) plus `<link rel="alternate" hreflang="zh" href="...">` / `hreflang="en"`.

3. **Fix Typst/RenderCV PDF Text-Stream Hygiene** *(Proven)*
   * Set `design.typography.alignment: left` (disabling justified hyphenation) to eliminate soft hyphens (`ques­tion`, `tailbased`) in `pdftotext` output.
   * Test `design.header.connections.show_icons: false` (or verify whether disabling icons removes the FontAwesome PUA glyphs `\uf3c5`/`\uf0e0` from `pdftotext`) and set `display_urls_instead_of_usernames: true` so `github.com/ZhengHe-MD` is preserved even when a parser strips PDF annotations.
   * Check whether switching `design.theme` (e.g., `engineeringresumes` or `engineeringclassic`) or adjusting `templates` places dates inline with company/institution headers rather than in a separate right-hand column that reorders `pdftotext` output (especially fixing the displaced `Dec 2015` award date). Verify every change by adding a `pdftotext` sanity check to `Makefile` / CI!

### A.2 Low-Cost, Emerging Agent-Readiness Layer

4. **Publish Clean Markdown Twins (`dist/resume.md`, `dist/resume-en.md`)** *(High-ROI for Agents)*
   * Raw HTML inflates LLM token consumption by 4–5× compared to Markdown; in 2025–2026, infrastructure providers like [Cloudflare ("Markdown for Agents")](https://developers.cloudflare.com/) and [Mintlify](https://mintlify.com/) standardized Markdown delivery via `.md` URLs and `<link rel="alternate" type="text/markdown" href="...">` discovery tags.
   * Since RenderCV already generates `build/resume.zh.md` and `build/resume.en.md`, copy them to `dist/resume.md` and `dist/resume-en.md` (with a 1-line regex fix for the `zhenghe-md.github.ioblog` slash bug), link them from `index.html` (both `<head>` `<link rel="alternate">` and visible UI buttons or subtle links), and note them in `README.md`.

5. **Generate `dist/llms.txt` and `dist/llms-full.txt`** *(Speculative for SEO, Useful for B2A / Coding Agents)*
   * **Evidence Reality Check:** Google's John Mueller has explicitly stated (2025–2026) that **Google Search does not use `llms.txt`** for indexing or ranking, and large-scale crawler logs show consumer search bots rarely fetch it autonomously. However, major AI labs (Anthropic, OpenAI, Cloudflare) publish `llms.txt` themselves, and **developer/coding agents** (Cursor, Claude Code, Windsurf, custom recruiting/research agents given a URL) actively read `/llms.txt` and `/llms-full.txt` when pointed at a site.
   * **Per the official spec ([llmstxt.org](https://llmstxt.org/)):**
     * `dist/llms.txt`: Starts with `# He Zheng (郑鹤) — Software Engineer Resume`, followed by a `>` blockquote summary, brief context, and `##` sections with `- [Title](URL): Description` links to `resume-en.md`, `resume.md`, `resume.json`, `resume-en.pdf`, `resume.pdf`, GitHub, Blog, InfoQ articles, and IEEE papers.
     * `dist/llms-full.txt`: De facto convention (popularized by Mintlify and llmstxt ecosystem) concatenating the full English and Chinese Markdown resumes plus structured publication links into a single plain-text file ingestible in one HTTP request.
   * *Note on GitHub Pages subpath:* Because this repo deploys to `https://zhenghe-md.github.io/resume/`, agents looking at the domain root check `https://zhenghe-md.github.io/llms.txt`. If you also own the `ZhengHe-MD/ZhengHe-MD.github.io` root repo, link `/resume/llms.txt` from the root `llms.txt` as well, and include `<link rel="alternate" type="text/plain" title="LLMs Index" href="./llms.txt">` in `dist/index.html`.

6. **Auto-Generate `dist/resume.json` (JSON Resume v1.0.0 Schema)** *(Emerging / Interoperable)*
   * Follow the official [JSON Resume Schema (Draft-07, v1.0.0)](https://jsonresume.org/schema) (`$schema: https://raw.githubusercontent.com/jsonresume/resume-schema/v1.0.0/schema.json`).
   * Map `resume.en.yaml` deterministically to `basics`, `work`, `education`, `publications`, `awards`, `skills`, `languages`, and `interests` in `scripts/build_site.py`, using ISO 8601 dates (`YYYY-MM`).
   * **Why it's worth generating automatically:** Zero manual maintenance once scripted; directly consumable by JSON Resume tools, `jsonresume/mcp`, and programmatic talent-intelligence scripts; and provides a clean structured JSON representation alongside Schema.org JSON-LD.

7. **`robots.txt` & `sitemap.xml` — Crucial RFC 9309 GitHub Pages Caveat**
   * Under **[RFC 9309 (Robots Exclusion Protocol)](https://www.rfc-editor.org/rfc/rfc9309.html)**, `robots.txt` is **only valid at the domain root** (`https://zhenghe-md.github.io/robots.txt`). A `robots.txt` placed at `https://zhenghe-md.github.io/resume/robots.txt` is **ignored by compliant crawlers**.
   * **Action:** Do *not* rely on a subpath `robots.txt` inside this repo alone. Instead, verify `https://zhenghe-md.github.io/robots.txt` (in your user-site repo `ZhengHe-MD/ZhengHe-MD.github.io`) to ensure it does not disallow `/resume/` and explicitly permits AI search/citation crawlers per official crawler docs:
     * Allow `OAI-SearchBot` & `ChatGPT-User` ([OpenAI Crawlers](https://platform.openai.com/docs/bots))
     * Allow `PerplexityBot` ([Perplexity Crawlers](https://docs.perplexity.ai/guides/bots))
     * Decide intentionally on training crawlers (`GPTBot`, `ClaudeBot` — [Anthropic Crawler Docs](https://support.anthropic.com/)): for a public resume meant to maximize discoverability, allowing search bots is essential and allowing training bots is usually benign (unless you want to limit phone number scraping — see privacy note below).
   * Inside this repo (`dist/`), DO generate `dist/sitemap.xml` listing `index.html`, `resume-en.html`, `resume.html`, `resume-en.pdf`, `resume.pdf`, `resume-en.md`, `resume.md`, `resume.json`, `llms.txt`, and `llms-full.txt`, and include `<meta name="robots" content="index, follow">` in HTML pages.
   * **Privacy Hygiene Note:** Your raw personal mobile phone number (`+86 156 5070 9876`) is currently published in public Git/HTML/PDF. Consider whether you want it omitted from public web/JSON/Markdown endpoints (`dist/resume.json`, `llms.txt`, public HTML) while keeping email + GitHub + LinkedIn public, and injecting phone only for private PDF builds if desired.

8. **Personal Resume MCP Server — Honest Trade-Off Assessment** *(Experimental / P3)*
   * The [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) ecosystem includes resume servers like [`jsonresume/mcp`](https://github.com/jsonresume/mcp) and custom FastMCP / TypeScript servers exposing career data as MCP Resources and Tools (`get_resume`, `get_projects`, `search_publications`).
   * **Verdict:** Do **not** build a hosted MCP server expecting recruiters to use it to screen you today—almost no recruiter configures a candidate's custom MCP server. Only build a tiny MCP wrapper (e.g., `npx` / `uvx` CLI or read-only Streamable HTTP endpoint backed by `dist/resume.json` + `llms-full.txt`) if you explicitly want it as a **clickable engineering showcase** on GitHub demonstrating MCP fluency for AI-infrastructure / developer-platform roles.

### A.3 Recommended `dist/` Output Layout & Build Pipeline

```text
dist/
├── index.html          # Enhanced landing page: ProfilePage+Person JSON-LD, OG tags, link rel=alternate
├── resume.pdf          # Chinese Tagged PDF (left-aligned, clean text stream)
├── resume.html         # Chinese HTML (patched <title>, canonical, alternate .md)
├── resume.md           # Clean Chinese Markdown (from build/resume.zh.md, fixed blog link)
├── resume-en.pdf       # English Tagged PDF (left-aligned, clean text stream)
├── resume-en.html      # English HTML (patched <title>, canonical, alternate .md)
├── resume-en.md        # Clean English Markdown (from build/resume.en.md, fixed blog link)
├── resume.json         # Auto-generated JSON Resume v1.0.0 (from resume.en.yaml)
├── llms.txt            # Spec-compliant index (llmstxt.org)
├── llms-full.txt       # Single-request concatenated EN + ZH Markdown resume
└── sitemap.xml         # XML sitemap for search & AI crawlers
```

All generated automatically by adding a single Python post-build step (`uv run python scripts/build_site.py`) to the `site:` target in `Makefile`—requiring zero new GitHub Actions workflow changes.

---

## 4. Section B: Content, Structure & Links Inside the Resume

### B.1 Writing for Dual Audiences: LLM Criteria Evaluators + Skeptical Hiring Managers
In 2025–2026, hiring managers are hyper-sensitized to **"workslop"**—smooth, buzzword-heavy, LLM-generated bullets that sound polished but lack verifiable engineering reality. Greenhouse reports note that ~90% of employers worry they have rejected qualified candidates because generic phrasing made them look AI-fabricated.

The winning formula for **both** Ashby/RAG LLM evaluators and Staff+ hiring managers is **Verifiable Engineering Specificity**:
`[System / Architecture Scope] + [Concrete Mechanism / Stack] + [Quantified Scale or Outcome] + [Primary Proof Link where public]`

* **Weak / Generic ("AI Slop" risk):** *"Spearheaded distributed tracing initiatives to improve system observability and drive cross-functional engineering excellence."*
* **Strong / High-Signal (Grounded in this candidate's actual work):** *"Designed and rolled out end-to-end distributed tracing with **Jaeger** and **OpenTelemetry Collector** across **200+ → 700+ microservices** (Go/gRPC/Thrift, DB, MQ, cache); built automated `context` injection migration scripts and implemented **tail-based sampling** to capture 100% of error/high-latency traces while cutting noisy baseline volume ([writeup on InfoQ](https://www.infoq.cn/article/pkY4SZfhBviFXrcRIQCr))."*

### B.2 Concrete Content Upgrades for `resume.en.yaml` and `resume.zh.yaml`

1. **Fix `resume.en.yaml` Voice, Seniority, and Parity with `resume.zh.yaml`:**
   * Rewrite the English Summary in **implied first-person / crisp executive-summary style** (drop *"He has earned..."* / *"he also has..."*). Lead immediately with seniority, domain, and scope: e.g., *"Senior Backend & Platform Engineer / Tech Lead with 8+ years of experience building observability platforms, microservice infrastructure, and internal developer platforms (Go, Python, JS). Led a 2–10 engineer middle-platform team..."*
   * Align titles accurately: `Staff Software Engineer / Tech Lead` (or `Technical Expert / Tech Lead`) for `技术专家` at PalFish, and `Senior Software Engineer` for `高级软件工程师` at iQIYI.
   * Port the missing **Observability Platform** bullet (Prometheus → VictoriaMetrics federation, unified event timeline for deployments/SQL/alerts/RBAC correlated with traces and logs), the **scale metrics** (`200+ → 700+` microservices, `40+` internal/company tech talks, `100+` technical interviews), and the **2 InfoQ articles** into `resume.en.yaml` (translating titles with `(in Chinese)` notation so English-speaking reviewers understand their scope).

2. **Resolve the Temporal Contradiction (`end_date: present` vs `"在上家公司"`):**
   * Reconcile `resume.zh.yaml` and `resume.en.yaml`: if PalFish is a past employer, set the exact `end_date` (and add any subsequent role/independent work/gap context); if still current, remove `"在上家公司"` from the Chinese summary. Never leave conflicting dates between Summary and Experience.

3. **Make Skills Explicit & Canonically Named (for LLM Decision-Basis Stability):**
   * Based on Cho et al. (Dec 2026) showing LLM score sensitivity to skill naming, explicitly list high-value domain technologies you actually built with in the **Skills** section of both YAMLs:
     * **Observability & Platform:** `OpenTelemetry`, `Jaeger`, `Prometheus`, `VictoriaMetrics`, `Distributed Tracing`, `Tail-Based Sampling`, `Zoekt`, `Microservices`
     * **Backend & Protocols:** `Go`, `Python`, `JavaScript/TypeScript`, `Java`, `gRPC`, `Thrift`, `HTTP/REST`, `BPMN 2.0`, `Clean Architecture`
     * **Data & Messaging:** `MySQL`, `TiDB`, `Redis`, `Kafka`, `Elasticsearch`, `MongoDB`, `BoltDB`

4. **Authentic AI / LLM-Era Engineering Positioning (Without Buzzword Fluff):**
   * Do **not** bolt on fake "Prompt Engineer / AI Guru" claims. Instead, surface genuine, verifiable AI-adjacent and engineering-leverage signals you actually have:
     * At **iQIYI**, you designed and built the **multimedia data labeling platform** that served as the primary supervised-ML training data pipeline for multiple company AI teams—highlight that explicitly as **ML Data Infrastructure**.
     * At **PalFish**, you supported the **AI Voice team** alongside core middle-platform infrastructure, and you hold an M.S. in **Stochastic Optimization & Image Segmentation** with two **IEEE** peer-reviewed papers.
     * If you have built open-source AI/agentic developer tools, evaluation harnesses, MCP servers, or observability for LLM workflows in 2025–2026, feature 1–2 pinned GitHub repos with clean READMEs and link them from a **Selected Projects / Open Source** section.

### B.3 Canonical Proof-of-Work & Identity Graph Links
Outbound AI sourcing agents (SeekOut, Juicebox) and hiring managers verify candidates via external links. Audit and strengthen your link graph:
* **Hyperlink publications directly inside Experience bullets** (e.g., link the InfoQ Jaeger and Zoekt articles right inside the PalFish bullets, not only at the bottom under Publications).
* **Add IEEE DOIs / stable URLs** (your existing `ieeexplore.ieee.org/document/7748321` and `7379506` are solid; optionally pair with an **ORCID** iD in JSON-LD `sameAs` and LinkedIn).
* **Add LinkedIn URL** to `social_networks` in both YAMLs and `sameAs` in `index.html`—LinkedIn remains the primary identity spine for LinkedIn Hiring Assistant, Ashby Talent Rediscovery, and Juicebox entity resolution.
* **Curate GitHub Profile (`github.com/ZhengHe-MD`):** Pin 4–6 representative repos (including `resume` if it cleanly showcases automated RenderCV + AI-ready static endpoints, plus Go/observability/tooling repos), ensure each pinned repo has a clear problem/architecture README, and link `https://zhenghe-md.github.io/resume/` from your GitHub profile bio/README.
* **Audit Company Links for Link Rot:** Verify `https://www.ipalfishclass.com/`, `https://www.iqiyi.com/common/aboutus.html`, and `https://github.com/Madadata` resolve cleanly (or remove links that redirect to parked/404 pages, since broken links hurt both human trust and automated RAG fetchers).

---

## 5. Section C: Anti-Patterns to Avoid (Evidence-Backed)

1. **Hidden Prompt Injection & White-Text Keyword Stuffing (Severe Career Risk)**
   * *Primary Evidence:* **Zhang et al. (USENIX Security / May 2026, [`arXiv:2605.28999`](https://arxiv.org/abs/2605.28999))** analyzed ~200,000 real-world resumes from hireEZ and found ~1% contained hidden prompt injections (>90% hidden keyword/data injection rather than overt *"ignore previous instructions"* commands). Crucially, modern enterprise defense pipelines (**"Securing LLM-Based Resume Parsing Systems from Adversarial Document Threats"**, Dec 2026, arXiv; plus Zhang et al.'s detector) combine **extracted text streams with visual/OCR/VLM rendering** to flag any text invisible to humans (white-on-white, 1pt font, off-canvas text, PDF metadata stuffing, HTML comments).
   * **Baxi et al. (ACL / June 2026, [`arXiv:2606.27287`](https://arxiv.org/abs/2606.27287))** further demonstrated that injection gains collapse as manipulation spreads, while enterprise ATS platforms and hiring managers treat detected injection as immediate disqualification/blacklisting.
   * *Rule:* **Zero hidden text, zero invisible keywords, zero prompt instructions** in PDFs, HTML comments, JSON-LD, or `llms.txt`. Every token exposed to machines must be truthful and consistent with what a human sees.

2. **Generic LLM-Generated "Workslop" Phrasing**
   * *Primary Evidence:* Greenhouse's 2025–2026 AI in Hiring reports document the "AI doom loop": ~74% of U.S. candidates use AI tools in applications, flooding reviewers with near-identical buzzword-heavy prose, and ~90% of employers admit generic-looking resumes trigger false-positive rejections.
   * *Rule:* Never let an LLM replace concrete architectural nouns (`VictoriaMetrics`, `tail-based sampling`, `BPMN 2.0`, `Zoekt`, `ctx injection script`) with inflated filler verbs (*"orchestrated synergistic paradigms"*).

3. **Unchecked PDF Parsing & Layout Traps**
   * Image-only PDFs (Figma/Canva exports without text layers), decorative icon glyphs in text streams (FontAwesome PUA chars observed directly in this repo's `pdftotext`), justified soft hyphens splitting technical terms (`tail-based` → `tailbased`), and multi-column grids that scramble chronological dates (`Dec 2015` landing at EOF in this repo's `pdftotext`).
   * *Rule:* Always validate rendered PDFs with `pdftotext dist/resume-en.pdf -` and `pdftotext dist/resume.pdf -` as part of your build/CI check.

4. **Cross-Artifact Contradictions & Link Rot**
   * Mismatched dates (`end_date: present` vs `"在上家公司"`), downgraded English job titles vs Chinese titles, or dead external URLs degrade both LLM semantic matching and RAG verification.

5. **Over-Engineering Speculative AI Hype at the Expense of Fundamentals**
   * Treating `llms.txt` as an SEO silver bullet (contradicted directly by Google Search Relations) or spending weeks maintaining a brittle hosted MCP server before fixing PDF text extraction, EN/ZH content parity, and Schema.org structured data.

---

## 6. Prioritized Implementation Roadmap for `ZhengHe-MD/resume`

| Phase | Concrete Tasks in This Repo | Effort | Impact |
| :--- | :--- | :--- | :--- |
| **P0 — Fix Real Parsing & Content Bugs** | 1. Fix `resume.zh.yaml` temporal contradiction (`end_date: present` vs `"在上家公司"`).<br>2. Upgrade `resume.en.yaml`: implied first-person summary, align seniority titles (`Staff/Tech Lead`, `Senior SWE`), port Observability Platform bullet, scale metrics (`200+ → 700+` microservices, `2–10` team, `40+` talks, `100+` interviews), and InfoQ links.<br>3. Add missing canonical skills (`OpenTelemetry`, `Jaeger`, `VictoriaMetrics`, `Zoekt`, `Distributed Tracing`, `Observability`) to both YAMLs.<br>4. Fix Typst PDF text stream: set `alignment: left`, evaluate `show_icons: false` + `display_urls_instead_of_usernames: true`, and verify date-stream ordering via `pdftotext`. | 1–2 hrs | **Very High** (Immediate improvement for ATS, LLMs, and humans) |
| **P1 — Auto-Generate Machine-Readable `dist/` Endpoints** | 1. Add `scripts/build_site.py` invoked by `make site` in `Makefile`.<br>2. Copy & clean `build/resume.zh.md` → `dist/resume.md` and `build/resume.en.md` → `dist/resume-en.md` (fixing `zhenghe-md.github.ioblog`).<br>3. Patch empty `<title>` and inject `<link rel="canonical">` + `<link rel="alternate" type="text/markdown">` into `dist/resume.html` and `dist/resume-en.html`.<br>4. Upgrade `index.html` with Schema.org `ProfilePage` + `Person` JSON-LD (`sameAs` graph), OpenGraph/meta tags, and Markdown/JSON links.<br>5. Auto-generate `dist/resume.json` (JSON Resume v1.0.0), `dist/llms.txt`, `dist/llms-full.txt`, and `dist/sitemap.xml` directly from YAML.<br>6. Add a CI verification step in `.github/workflows/deploy.yml` checking JSON validity, non-empty HTML `<title>`, and `pdftotext` integrity. | 1–2 hrs | **High** (Zero-maintenance automation on every push) |
| **P2 — Proof-of-Work & External Discovery** | 1. Verify root `robots.txt` in `ZhengHe-MD/ZhengHe-MD.github.io` (RFC 9309 root requirement) allows `OAI-SearchBot` and `PerplexityBot` for `/resume/`.<br>2. Add LinkedIn & ORCID to YAMLs and JSON-LD `sameAs`.<br>3. Audit company/blog/InfoQ URLs for dead links; hyperlink InfoQ articles directly inside Experience bullets.<br>4. Pin 4–6 strong repos on GitHub and link `https://zhenghe-md.github.io/resume/` in GitHub profile README. | 1 hr | **High** (Directly feeds SeekOut, Juicebox, LinkedIn & RAG grounders) |
| **P3 — Optional Showcase** | Build a lightweight read-only MCP server (e.g., FastMCP or `jsonresume/mcp` backed by `dist/resume.json` + `dist/llms-full.txt`) *only* if targeting AI-platform / agent-tooling roles where an MCP demo adds portfolio differentiation. | Optional | **Niche / Portfolio Signal** |

---

## 7. Primary Sources & References

### Official Specifications & Technical Standards
* **`llms.txt` Official Specification** (Jeremy Howard / Answer.AI): <https://llmstxt.org/>
* **Schema.org — `Person` Type**: <https://schema.org/Person>
* **Schema.org — `ProfilePage` Type**: <https://schema.org/ProfilePage>
* **Google Search Central — `ProfilePage` Structured Data Guidelines**: <https://developers.google.com/search/docs/appearance/structured-data/profile-page>
* **W3C Recommendation — JSON-LD 1.1**: <https://www.w3.org/TR/json-ld11/>
* **JSON Resume Schema Specification (v1.0.0 / Draft-07)**: <https://jsonresume.org/schema> (Schema file: <https://raw.githubusercontent.com/jsonresume/resume-schema/v1.0.0/schema.json>)
* **IETF RFC 9309 — Robots Exclusion Protocol**: <https://www.rfc-editor.org/rfc/rfc9309.html>
* **Model Context Protocol (MCP) Official Specification**: <https://modelcontextprotocol.io/> and [`jsonresume/mcp`](https://github.com/jsonresume/mcp)
* **RenderCV Documentation**: <https://docs.rendercv.com/>
* **Typst Documentation (Tagged PDF / Accessibility / PDF/UA)**: <https://typst.app/docs/>

### AI Crawler & Agent-Web Documentation
* **OpenAI Web Crawlers (`OAI-SearchBot`, `GPTBot`, `ChatGPT-User`)**: <https://platform.openai.com/docs/bots>
* **Anthropic Crawler Documentation (`ClaudeBot`)**: <https://support.anthropic.com/>
* **Perplexity Crawlers (`PerplexityBot`, `Perplexity-User`)**: <https://docs.perplexity.ai/guides/bots>
* **Cloudflare Developers ("Markdown for Agents" / `Accept: text/markdown`)**: <https://developers.cloudflare.com/>
* **Mintlify Documentation (Agent-Ready Docs / `llms.txt` & `llms-full.txt`)**: <https://mintlify.com/>

### Peer-Reviewed & arXiv Academic Studies (2025–2026)
* Mohan Zhang, Yuqi Jia, Zhen Tan, Steven Jiang, Neil Zhenqiang Gong, Tianlong Chen, Dawn Song. *"Measuring Real-World Prompt Injection Attacks in LLM-based Resume Screening."* USENIX Security / arXiv (May 2026): <https://arxiv.org/abs/2605.28999>
* Preet Baxi, Jiannan Xu, Jane Yi Jiang, Stefanus Jasin. *"Prompt Injection in Automated Résumé Screening with Large Language Models: Single and Multi-Injection Settings."* ACL / arXiv (June 2026): <https://arxiv.org/abs/2606.27287>
* Jane Castleman, Zeyu Shen, Blossom Metevier, Max Springer, Aleksandra Korolova. *"Measuring Validity in LLM-based Resume Screening."* arXiv (Feb 2026): <https://arxiv.org/>
* Hoon Cho, Eliza H. Berman, Emily Black. *"Validating the Decision Basis of LLM Resume Screeners."* arXiv (Dec 2026): <https://arxiv.org/>
* *"Securing LLM-Based Resume Parsing Systems from Adversarial Document Threats."* arXiv (Dec 2026): <https://arxiv.org/>

### First-Party ATS & AI Recruiting Platform Documentation
* **Ashby — AI-Assisted Application Review & AI Talent Rediscovery**: <https://www.ashbyhq.com/>
* **Greenhouse — AI in Hiring Reports & Orchestrated Hiring**: <https://www.greenhouse.com/>
* **LinkedIn Talent Solutions — Hiring Assistant**: <https://business.linkedin.com/talent-solutions>
* **SeekOut — Technical Sourcing (GitHub, Patents, Publications)**: <https://www.seekout.com/>
* **Juicebox (PeopleGPT) — Semantic Sourcing Across Web & GitHub**: <https://juicebox.ai/>
