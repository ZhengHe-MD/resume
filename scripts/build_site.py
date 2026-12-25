#!/usr/bin/env python3
"""Build and verify machine-readable resume endpoints in dist/ from YAML sources."""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys
from typing import Any
from urllib.parse import urlparse

from ruamel.yaml import YAML

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD_DIR = ROOT / "build"
DIST_DIR = ROOT / "dist"
BASE_URL = "https://zhenghe-md.github.io/resume"

MD_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
ITALIC_RE = re.compile(r"\*([^*]+)\*")
PUA_RE = re.compile(r"[\ue000-\uf8ff]")

SOCIAL_URLS = {
    "GitHub": "https://github.com/",
    "LinkedIn": "https://linkedin.com/in/",
    "ORCID": "https://orcid.org/",
    "Google Scholar": "https://scholar.google.com/citations?user=",
    "X": "https://x.com/",
    "GitLab": "https://gitlab.com/",
}


PUBLIC_COMPANY_NAMES = {
    "北京罗克维尔斯科技有限公司": "理想汽车",
    "北京读我科技有限公司": "伴鱼",
    "北京奇艺世纪科技有限公司": "爱奇艺",
}


def load_yaml(path: pathlib.Path) -> dict[str, Any]:
    yaml = YAML(typ="safe")
    return yaml.load(path.read_text(encoding="utf-8"))


def strip_md(text: str) -> str:
    text = MD_LINK_RE.sub(r"\1", text)
    text = BOLD_RE.sub(r"\1", text)
    text = ITALIC_RE.sub(r"\1", text)
    return text.strip()


def extract_link(text: str) -> tuple[str, str | None]:
    match = MD_LINK_RE.search(text)
    if match:
        return strip_md(text), match.group(2)
    return strip_md(text), None


def display_url(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path.rstrip("/")
    return f"{parsed.netloc}{path}"


def clean_rendercv_markdown(raw: str, name: str, website: str | None) -> str:
    text = raw.replace(f"# {name}'s CV", f"# {name}", 1)
    if website:
        broken = display_url(website).replace("/", "")
        fixed = display_url(website)
        text = text.replace(f"[{broken}]({website})", f"[{fixed}]({website})")
    return text.strip() + "\n"


def patch_rendercv_html(
    path: pathlib.Path,
    *,
    title: str,
    description: str,
    canonical: str,
    md_href: str,
    zh_url: str,
    en_url: str,
    name: str,
    website: str | None,
) -> None:
    content = path.read_text(encoding="utf-8")
    content = re.sub(
        r"<title>.*?</title>",
        f"<title>{html.escape(title)}</title>",
        content,
        count=1,
        flags=re.DOTALL,
    )
    meta_tags = "\n".join(
        [
            f'    <meta name="description" content="{html.escape(description)}">',
            f'    <link rel="canonical" href="{canonical}">',
            f'    <link rel="alternate" type="text/markdown" href="{md_href}">',
            f'    <link rel="alternate" hreflang="zh" href="{zh_url}">',
            f'    <link rel="alternate" hreflang="en" href="{en_url}">',
        ]
    )
    content = content.replace("</title>", f"</title>\n{meta_tags}", 1)
    content = content.replace(f"<h1>{name}'s CV</h1>", f"<h1>{name}</h1>", 1)
    if website:
        broken = display_url(website).replace("/", "")
        fixed = display_url(website)
        content = content.replace(f">{broken}</a>", f">{fixed}</a>")
    path.write_text(content, encoding="utf-8")


def social_profile_urls(cv: dict[str, Any]) -> list[dict[str, str]]:
    profiles: list[dict[str, str]] = []
    for item in cv.get("social_networks") or []:
        network = item["network"]
        username = item["username"]
        base = SOCIAL_URLS.get(network)
        if base:
            profiles.append(
                {
                    "network": network,
                    "username": username,
                    "url": f"{base}{username}",
                }
            )
    if cv.get("website"):
        profiles.append(
            {
                "network": "Blog",
                "username": "",
                "url": str(cv["website"]),
            }
        )
    return profiles


def _normalize_end_date(end: Any) -> str | None:
    if not end or str(end).strip().lower() in ("present", "至今"):
        return None
    return str(end).strip()


def build_about_zh(zh_data: dict[str, Any]) -> dict[str, Any]:
    """Build a privacy-safe Chinese career timeline projection for the main site's /about/ page."""
    cv = zh_data["cv"]
    sections = cv.get("sections", {})

    experience = []
    for entry in sections.get("工作经历") or []:
        raw_company, url = extract_link(entry["company"])
        item: dict[str, Any] = {
            "company": PUBLIC_COMPANY_NAMES.get(raw_company, raw_company),
            "position": str(entry["position"]).strip(),
            "startDate": str(entry["start_date"]).strip(),
            "endDate": _normalize_end_date(entry.get("end_date")),
            "highlights": [str(h).strip() for h in (entry.get("highlights") or [])],
        }
        if url:
            item["url"] = url
        experience.append(item)

    education = []
    for entry in sections.get("教育背景") or []:
        education.append(
            {
                "institution": strip_md(entry["institution"]),
                "area": strip_md(entry["area"]),
                "degree": str(entry.get("degree", "")).strip(),
                "startDate": str(entry["start_date"]).strip(),
                "endDate": _normalize_end_date(entry.get("end_date")),
                "highlights": [str(h).strip() for h in (entry.get("highlights") or [])],
            }
        )

    return {
        "experience": experience,
        "education": education,
        "meta": {
            "source": f"{BASE_URL}/about.zh.json",
            "resumeUrl": f"{BASE_URL}/",
            "pdfZhUrl": f"{BASE_URL}/resume.pdf",
            "pdfEnUrl": f"{BASE_URL}/resume-en.pdf",
        },
    }


def build_json_resume(en_data: dict[str, Any]) -> dict[str, Any]:
    cv = en_data["cv"]
    sections = cv.get("sections", {})
    summary_items = sections.get("Summary") or []
    summary = " ".join(strip_md(str(x)) for x in summary_items)

    location_parts = [p.strip() for p in str(cv.get("location", "")).split(",")]
    location: dict[str, str] = {}
    if len(location_parts) >= 1 and location_parts[0]:
        location["city"] = location_parts[0]
    if len(location_parts) >= 2 and location_parts[1]:
        location["region"] = location_parts[1]
    if len(location_parts) >= 3 and location_parts[2]:
        location["countryCode"] = "CN" if location_parts[2].lower() == "china" else location_parts[2]

    work = []
    for entry in sections.get("Experience") or []:
        company, url = extract_link(entry["company"])
        item: dict[str, Any] = {
            "name": company,
            "position": entry["position"],
            "startDate": str(entry["start_date"]),
            "highlights": [strip_md(h) for h in (entry.get("highlights") or [])],
        }
        if url:
            item["url"] = url
        end = entry.get("end_date")
        if end and str(end).lower() != "present":
            item["endDate"] = str(end)
        work.append(item)

    education = []
    for entry in sections.get("Education") or []:
        item = {
            "institution": strip_md(entry["institution"]),
            "area": strip_md(entry["area"]),
            "studyType": entry.get("degree", ""),
            "startDate": str(entry["start_date"]),
            "endDate": str(entry["end_date"]),
        }
        for hl in entry.get("highlights") or []:
            if "GPA:" in hl:
                item["score"] = hl.split("GPA:", 1)[1].strip()
        education.append(item)

    publications = []
    for entry in sections.get("Publications") or []:
        title, url = extract_link(entry["name"])
        item = {
            "name": title,
            "publisher": strip_md(entry.get("summary", "")),
            "releaseDate": str(entry.get("date", "")),
        }
        if url:
            item["url"] = url
        publications.append(item)

    awards = []
    for entry in sections.get("Awards") or []:
        awards.append(
            {
                "title": strip_md(entry["name"]),
                "date": str(entry.get("date", "")),
                "awarder": strip_md(entry.get("summary", "")),
            }
        )

    skills = []
    for entry in sections.get("Skills") or []:
        keywords = [k.strip() for k in entry["details"].split(",") if k.strip()]
        skills.append({"name": entry["label"], "keywords": keywords})

    languages = []
    interests = []
    for entry in sections.get("Languages & Interests") or []:
        label = entry["label"].lower()
        details = entry["details"]
        if "language" in label:
            for part in details.split(","):
                m = re.match(r"\s*([^(]+?)\s*\(([^)]+)\)\s*$", part)
                if m:
                    languages.append({"language": m.group(1).strip(), "fluency": m.group(2).strip()})
                elif part.strip():
                    languages.append({"language": part.strip(), "fluency": ""})
        elif "interest" in label:
            m = re.match(r"\s*([^(]+?)\s*\(([^)]+)\)\s*$", details)
            if m:
                interests.append(
                    {
                        "name": m.group(1).strip(),
                        "keywords": [k.strip() for k in m.group(2).split(",") if k.strip()],
                    }
                )
            else:
                interests.append({"name": details.strip(), "keywords": []})

    return {
        "$schema": "https://raw.githubusercontent.com/jsonresume/resume-schema/v1.0.0/schema.json",
        "basics": {
            "name": cv["name"],
            "label": cv.get("headline", ""),
            "email": cv.get("email", ""),
            "phone": cv.get("phone", ""),
            "url": str(cv.get("website", "")),
            "summary": summary,
            "location": location,
            "profiles": social_profile_urls(cv),
        },
        "work": work,
        "education": education,
        "publications": publications,
        "awards": awards,
        "skills": skills,
        "languages": languages,
        "interests": interests,
        "meta": {
            "canonical": f"{BASE_URL}/resume.json",
            "version": "v1.0.0",
            "lastModified": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
    }


def build_json_ld(en_data: dict[str, Any], zh_data: dict[str, Any]) -> dict[str, Any]:
    en_cv = en_data["cv"]
    zh_cv = zh_data["cv"]
    en_sections = en_cv.get("sections", {})

    summary = " ".join(strip_md(str(x)) for x in (en_sections.get("Summary") or []))
    same_as = [p["url"] for p in social_profile_urls(en_cv)]
    for pub in en_sections.get("Publications") or []:
        _, url = extract_link(pub["name"])
        if url and url not in same_as:
            same_as.append(url)
    for pub in zh_cv.get("sections", {}).get("文章与论文") or []:
        _, url = extract_link(pub["name"])
        if url and url not in same_as:
            same_as.append(url)

    knows_about: list[str] = []
    for sk in en_sections.get("Skills") or []:
        for kw in sk["details"].split(","):
            val = kw.strip()
            if val and val not in knows_about:
                knows_about.append(val)

    alumni = [
        {"@type": "EducationalOrganization", "name": strip_md(ed["institution"])}
        for ed in (en_sections.get("Education") or [])
    ]

    person: dict[str, Any] = {
        "@type": "Person",
        "@id": f"{BASE_URL}/#person",
        "name": en_cv["name"],
        "alternateName": zh_cv["name"],
        "jobTitle": en_cv.get("headline", "Software Engineer"),
        "description": summary,
        "url": f"{BASE_URL}/",
        "email": f"mailto:{en_cv['email']}",
        "sameAs": same_as,
        "knowsAbout": knows_about,
        "alumniOf": alumni,
    }

    return {
        "@context": "https://schema.org",
        "@type": "ProfilePage",
        "url": f"{BASE_URL}/",
        "dateModified": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
        "mainEntity": person,
    }


def build_llms_txt(en_data: dict[str, Any], zh_data: dict[str, Any]) -> str:
    en_cv = en_data["cv"]
    zh_cv = zh_data["cv"]
    en_sections = en_cv.get("sections", {})
    zh_sections = zh_cv.get("sections", {})

    summary = " ".join(strip_md(str(x)) for x in (en_sections.get("Summary") or []))
    lines = [
        f"# {en_cv['name']} ({zh_cv['name']}) — {en_cv.get('headline', 'Software Engineer')}",
        "",
        f"> {summary}",
        "",
        "This site hosts the bilingual (English and Simplified Chinese) resume of "
        f"{en_cv['name']}, built with RenderCV and Typst.",
        "",
        "## Resumes",
        f"- [English Resume (Markdown)]({BASE_URL}/resume-en.md): Clean plain-text English resume optimized for AI agents and recruiters.",
        f"- [Chinese Resume (Markdown)]({BASE_URL}/resume.md): Clean plain-text Simplified Chinese resume (中文简历).",
        f"- [Structured Resume (JSON Resume v1.0.0)]({BASE_URL}/resume.json): Machine-readable structured resume data.",
        f"- [Full Combined Text]({BASE_URL}/llms-full.txt): Single-file concatenation of both English and Chinese resumes.",
        f"- [English Resume (PDF)]({BASE_URL}/resume-en.pdf): Print-ready PDF generated via Typst.",
        f"- [Chinese Resume (PDF)]({BASE_URL}/resume.pdf): Print-ready Chinese PDF generated via Typst.",
        "",
        "## Profiles & Links",
    ]
    for p in social_profile_urls(en_cv):
        lines.append(f"- [{p['network']}]({p['url']})")
    if en_cv.get("email"):
        lines.append(f"- Email: {en_cv['email']}")

    lines.extend(["", "## Publications & Technical Articles"])
    seen_urls: set[str] = set()
    for entry in (zh_sections.get("文章与论文") or []) + (en_sections.get("Publications") or []):
        title, url = extract_link(entry["name"])
        if url and url not in seen_urls:
            seen_urls.add(url)
            pub = strip_md(entry.get("summary", ""))
            date = entry.get("date", "")
            meta = ", ".join(x for x in [pub, str(date)] if x)
            lines.append(f"- [{title}]({url}): {meta}" if meta else f"- [{title}]({url})")

    return "\n".join(lines) + "\n"


def build_sitemap() -> str:
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    paths = [
        "/",
        "/resume-en.html",
        "/resume.html",
        "/resume-en.pdf",
        "/resume.pdf",
        "/resume-en.md",
        "/resume.md",
        "/resume.json",
        "/llms.txt",
        "/llms-full.txt",
    ]
    entries = "\n".join(
        f"  <url>\n    <loc>{BASE_URL}{p}</loc>\n    <lastmod>{today}</lastmod>\n  </url>"
        for p in paths
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n"
        "</urlset>\n"
    )


def build_site() -> None:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    en_data = load_yaml(ROOT / "resume.en.yaml")
    zh_data = load_yaml(ROOT / "resume.zh.yaml")
    en_cv = en_data["cv"]
    zh_cv = zh_data["cv"]

    # 1. Clean Markdown twins
    en_md = clean_rendercv_markdown(
        (BUILD_DIR / "resume.en.md").read_text(encoding="utf-8"),
        en_cv["name"],
        en_cv.get("website"),
    )
    zh_md = clean_rendercv_markdown(
        (BUILD_DIR / "resume.zh.md").read_text(encoding="utf-8"),
        zh_cv["name"],
        zh_cv.get("website"),
    )
    (DIST_DIR / "resume-en.md").write_text(en_md, encoding="utf-8")
    (DIST_DIR / "resume.md").write_text(zh_md, encoding="utf-8")

    # 2. Patch RenderCV HTML files
    en_summary = " ".join(strip_md(str(x)) for x in (en_cv.get("sections", {}).get("Summary") or []))
    zh_summary = " ".join(strip_md(str(x)) for x in (zh_cv.get("sections", {}).get("个人简介") or []))
    patch_rendercv_html(
        DIST_DIR / "resume-en.html",
        title=f"{en_cv['name']} — Resume",
        description=en_summary[:160],
        canonical=f"{BASE_URL}/resume-en.html",
        md_href="./resume-en.md",
        zh_url=f"{BASE_URL}/resume.html",
        en_url=f"{BASE_URL}/resume-en.html",
        name=en_cv["name"],
        website=en_cv.get("website"),
    )
    patch_rendercv_html(
        DIST_DIR / "resume.html",
        title=f"{zh_cv['name']} — 简历",
        description=zh_summary[:160],
        canonical=f"{BASE_URL}/resume.html",
        md_href="./resume.md",
        zh_url=f"{BASE_URL}/resume.html",
        en_url=f"{BASE_URL}/resume-en.html",
        name=zh_cv["name"],
        website=zh_cv.get("website"),
    )

    # 3. JSON Resume v1.0.0 & privacy-safe Chinese /about/ projection
    json_resume = build_json_resume(en_data)
    (DIST_DIR / "resume.json").write_text(
        json.dumps(json_resume, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    about_zh = build_about_zh(zh_data)
    (DIST_DIR / "about.zh.json").write_text(
        json.dumps(about_zh, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # 4. llms.txt & llms-full.txt
    llms_txt = build_llms_txt(en_data, zh_data)
    (DIST_DIR / "llms.txt").write_text(llms_txt, encoding="utf-8")
    llms_full = (
        f"{llms_txt}\n---\n\n## English Resume (Full Text)\n\n{en_md}\n"
        f"---\n\n## Chinese Resume (Full Text)\n\n{zh_md}"
    )
    (DIST_DIR / "llms-full.txt").write_text(llms_full, encoding="utf-8")

    # 5. Landing page index.html with Schema.org JSON-LD + OpenGraph + alternates
    json_ld = json.dumps(build_json_ld(en_data, zh_data), ensure_ascii=False, indent=2)
    head_meta = "\n".join(
        [
            f'    <meta name="description" content="{html.escape(en_summary[:160])}" />',
            f'    <link rel="canonical" href="{BASE_URL}/" />',
            '    <link rel="alternate" type="text/markdown" title="English Resume (Markdown)" href="./resume-en.md" />',
            '    <link rel="alternate" type="text/markdown" title="Chinese Resume (Markdown)" href="./resume.md" />',
            '    <link rel="alternate" type="application/json" title="JSON Resume" href="./resume.json" />',
            '    <link rel="alternate" type="text/plain" title="LLMs Index" href="./llms.txt" />',
            f'    <meta property="og:title" content="{html.escape(en_cv["name"])} / {html.escape(zh_cv["name"])} — Resume" />',
            f'    <meta property="og:description" content="{html.escape(en_summary[:200])}" />',
            '    <meta property="og:type" content="profile" />',
            f'    <meta property="og:url" content="{BASE_URL}/" />',
            '    <script type="application/ld+json">',
            json_ld,
            "    </script>",
        ]
    )
    index_tpl = (ROOT / "index.html").read_text(encoding="utf-8")
    if "<!-- SITE_HEAD_META -->" not in index_tpl:
        raise RuntimeError("index.html is missing <!-- SITE_HEAD_META --> placeholder")
    (DIST_DIR / "index.html").write_text(
        index_tpl.replace("<!-- SITE_HEAD_META -->", head_meta, 1),
        encoding="utf-8",
    )

    # 6. sitemap.xml
    (DIST_DIR / "sitemap.xml").write_text(build_sitemap(), encoding="utf-8")
    print("Built AI-ready static site endpoints in dist/")


def check_site() -> None:
    errors: list[str] = []
    expected = [
        "index.html",
        "resume.pdf",
        "resume.html",
        "resume.md",
        "resume-en.pdf",
        "resume-en.html",
        "resume-en.md",
        "resume.json",
        "about.zh.json",
        "llms.txt",
        "llms-full.txt",
        "sitemap.xml",
    ]
    for name in expected:
        p = DIST_DIR / name
        if not p.exists() or p.stat().st_size == 0:
            errors.append(f"Missing or empty dist/{name}")

    # Validate resume.json
    rj = json.loads((DIST_DIR / "resume.json").read_text(encoding="utf-8"))
    for key in ("$schema", "basics", "work", "education", "skills"):
        if key not in rj:
            errors.append(f"dist/resume.json missing required key: {key}")

    # Validate about.zh.json (and ensure no phone field leaks)
    about_raw = (DIST_DIR / "about.zh.json").read_text(encoding="utf-8")
    about = json.loads(about_raw)
    if not isinstance(about.get("experience"), list) or not about["experience"]:
        errors.append("dist/about.zh.json missing non-empty experience list")
    if not isinstance(about.get("education"), list) or not about["education"]:
        errors.append("dist/about.zh.json missing non-empty education list")
    if '"phone"' in about_raw:
        errors.append("dist/about.zh.json must not expose phone field")
    zh_phone = load_yaml(ROOT / "resume.zh.yaml")["cv"].get("phone")
    if zh_phone and re.sub(r"\D", "", str(zh_phone)) in re.sub(r"\D", "", about_raw):
        errors.append("dist/about.zh.json leaked phone number")

    # Validate index.html JSON-LD
    idx = (DIST_DIR / "index.html").read_text(encoding="utf-8")
    m = re.search(
        r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',
        idx,
        flags=re.DOTALL,
    )
    if not m:
        errors.append("dist/index.html missing JSON-LD script block")
    else:
        ld = json.loads(m.group(1))
        if ld.get("@type") != "ProfilePage" or ld.get("mainEntity", {}).get("@type") != "Person":
            errors.append("dist/index.html JSON-LD must be ProfilePage -> mainEntity Person")

    # Validate HTML titles & markdown alternates
    for html_name in ("resume.html", "resume-en.html"):
        text = (DIST_DIR / html_name).read_text(encoding="utf-8")
        tm = re.search(r"<title>(.*?)</title>", text, flags=re.DOTALL)
        if not tm or not tm.group(1).strip():
            errors.append(f"dist/{html_name} has empty <title>")
        if 'type="text/markdown"' not in text:
            errors.append(f"dist/{html_name} missing markdown alternate link")
        if "github.ioblog" in text:
            errors.append(f"dist/{html_name} still has broken github.ioblog text")

    # Validate Markdown clean links
    for md_name in ("resume.md", "resume-en.md"):
        text = (DIST_DIR / md_name).read_text(encoding="utf-8")
        if "github.ioblog" in text:
            errors.append(f"dist/{md_name} still has broken github.ioblog text")

    # Validate llms.txt structure
    llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
    if not llms.startswith("# ") or "\n> " not in llms:
        errors.append("dist/llms.txt does not follow llmstxt.org H1 + blockquote format")

    # Validate PDF text streams when pdftotext is available
    if shutil.which("pdftotext"):
        for pdf_name in ("resume.pdf", "resume-en.pdf"):
            out = subprocess.check_output(
                ["pdftotext", str(DIST_DIR / pdf_name), "-"],
                text=True,
            )
            if PUA_RE.search(out):
                errors.append(f"dist/{pdf_name} contains PUA icon glyphs in text stream")
            if "\u00ad" in out:
                errors.append(f"dist/{pdf_name} contains soft-hyphen breaks in text stream")
            if "github.com/" not in out:
                errors.append(f"dist/{pdf_name} missing full github.com/ URL in text stream")
    else:
        print("Warning: pdftotext not found; skipping PDF text-stream checks", file=sys.stderr)

    if errors:
        for e in errors:
            print(f"CHECK FAILED: {e}", file=sys.stderr)
        sys.exit(1)
    print("All dist/ site & PDF checks passed.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify generated dist/ outputs")
    args = parser.parse_args()
    if args.check:
        check_site()
    else:
        build_site()


if __name__ == "__main__":
    main()
