#!/usr/bin/env python3
"""Local interactive web form editor for resume.zh.yaml and resume.en.yaml."""

from __future__ import annotations

import argparse
import http.server
import json
import pathlib
import re
import socketserver
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser
from typing import Any

from ruamel.yaml import YAML

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD_DIR = ROOT / "build"
DIST_DIR = ROOT / "dist"

FILES = {
    "zh": {
        "yaml": ROOT / "resume.zh.yaml",
        "pdf": DIST_DIR / "resume.pdf",
        "png_prefix": "resume.zh",
        "label": "中文简历 (resume.zh.yaml)",
    },
    "en": {
        "yaml": ROOT / "resume.en.yaml",
        "pdf": DIST_DIR / "resume-en.pdf",
        "png_prefix": "resume.en",
        "label": "English Resume (resume.en.yaml)",
    },
}

MD_LINK_FULL_RE = re.compile(r"^\[([^\]]+)\]\((https?://[^)]+)\)$")
RENDER_LOCK = threading.Lock()


def make_yaml() -> YAML:
    y = YAML()
    y.preserve_quotes = True
    y.indent(mapping=2, sequence=4, offset=2)
    y.width = 4096
    return y


def split_md_link(value: str | None) -> tuple[str, str]:
    if not value:
        return "", ""
    s = str(value).strip()
    m = MD_LINK_FULL_RE.match(s)
    if m:
        return m.group(1), m.group(2)
    return s, ""


def join_md_link(text: str, url: str) -> str:
    t = text.strip()
    u = url.strip()
    if t and u:
        return f"[{t}]({u})"
    return t


def detect_section_type(entries: list[Any]) -> str:
    if not entries:
        return "text"
    first = entries[0]
    if isinstance(first, str):
        return "text"
    if isinstance(first, dict):
        if "company" in first:
            return "experience"
        if "institution" in first:
            return "education"
        if "label" in first and "details" in first:
            return "one_line"
        if "name" in first:
            return "normal"
        if "bullet" in first:
            return "bullet"
    return "text"


def serialize_cv_for_ui(lang: str) -> dict[str, Any]:
    cfg = FILES[lang]
    y = make_yaml()
    data = y.load(cfg["yaml"].read_text(encoding="utf-8"))
    cv = data["cv"]

    sections_out = []
    for title, raw_entries in (cv.get("sections") or {}).items():
        entries = list(raw_entries or [])
        kind = detect_section_type(entries)
        items: list[Any] = []
        if kind == "text":
            items = [str(x) for x in entries]
        elif kind == "experience":
            for e in entries:
                comp_name, comp_url = split_md_link(e.get("company"))
                items.append(
                    {
                        "company": comp_name,
                        "url": comp_url,
                        "position": str(e.get("position") or ""),
                        "location": str(e.get("location") or ""),
                        "start_date": str(e.get("start_date") or ""),
                        "end_date": str(e.get("end_date") or ""),
                        "summary": str(e.get("summary") or ""),
                        "highlights": [str(h) for h in (e.get("highlights") or [])],
                    }
                )
        elif kind == "education":
            for e in entries:
                items.append(
                    {
                        "institution": str(e.get("institution") or ""),
                        "area": str(e.get("area") or ""),
                        "degree": str(e.get("degree") or ""),
                        "location": str(e.get("location") or ""),
                        "start_date": str(e.get("start_date") or ""),
                        "end_date": str(e.get("end_date") or ""),
                        "summary": str(e.get("summary") or ""),
                        "highlights": [str(h) for h in (e.get("highlights") or [])],
                    }
                )
        elif kind == "normal":
            for e in entries:
                name_text, name_url = split_md_link(e.get("name"))
                items.append(
                    {
                        "name": name_text,
                        "url": name_url,
                        "date": str(e.get("date") or ""),
                        "start_date": str(e.get("start_date") or ""),
                        "end_date": str(e.get("end_date") or ""),
                        "location": str(e.get("location") or ""),
                        "summary": str(e.get("summary") or ""),
                        "highlights": [str(h) for h in (e.get("highlights") or [])],
                    }
                )
        elif kind == "one_line":
            for e in entries:
                items.append(
                    {
                        "label": str(e.get("label") or ""),
                        "details": str(e.get("details") or ""),
                    }
                )
        elif kind == "bullet":
            for e in entries:
                items.append({"bullet": str(e.get("bullet") or "")})

        sections_out.append({"title": str(title), "type": kind, "items": items})

    return {
        "lang": lang,
        "label": cfg["label"],
        "basics": {
            "name": str(cv.get("name") or ""),
            "headline": str(cv.get("headline") or ""),
            "location": str(cv.get("location") or ""),
            "email": str(cv.get("email") or ""),
            "phone": str(cv.get("phone") or ""),
            "website": str(cv.get("website") or ""),
            "social_networks": [
                {
                    "network": str(s.get("network") or ""),
                    "username": str(s.get("username") or ""),
                }
                for s in (cv.get("social_networks") or [])
            ],
        },
        "sections": sections_out,
        "pages": list_png_pages(lang),
    }


def list_png_pages(lang: str) -> list[str]:
    prefix = FILES[lang]["png_prefix"]
    if not BUILD_DIR.exists():
        return []
    files = sorted(BUILD_DIR.glob(f"{prefix}_*.png"))
    return [f.name for f in files]


def apply_ui_payload_to_yaml(lang: str, payload: dict[str, Any]) -> tuple[bool, str, int]:
    """Write UI payload into cv: section, validate & render via RenderCV.

    On validation/render error, restores previous YAML so file stays valid.
    """
    cfg = FILES[lang]
    yaml_path = cfg["yaml"]
    backup = yaml_path.read_text(encoding="utf-8")

    with RENDER_LOCK:
        try:
            y = make_yaml()
            data = y.load(backup)

            basics = payload.get("basics") or {}
            new_cv: dict[str, Any] = {}
            for key in ("name", "headline", "location", "email", "phone", "website"):
                val = str(basics.get(key) or "").strip()
                if val:
                    new_cv[key] = val

            socials = []
            for s in basics.get("social_networks") or []:
                net = str(s.get("network") or "").strip()
                user = str(s.get("username") or "").strip()
                if net and user:
                    socials.append({"network": net, "username": user})
            if socials:
                new_cv["social_networks"] = socials

            sections_map: dict[str, Any] = {}
            for sec in payload.get("sections") or []:
                title = str(sec.get("title") or "").strip()
                if not title:
                    continue
                kind = sec.get("type", "text")
                items = sec.get("items") or []
                out_entries: list[Any] = []

                if kind == "text":
                    for txt in items:
                        s = str(txt).strip()
                        if s:
                            out_entries.append(s)
                elif kind == "experience":
                    for e in items:
                        comp = join_md_link(str(e.get("company") or ""), str(e.get("url") or ""))
                        pos = str(e.get("position") or "").strip()
                        if not comp and not pos:
                            continue
                        obj: dict[str, Any] = {"company": comp, "position": pos}
                        for k in ("location", "start_date", "end_date", "summary"):
                            v = str(e.get(k) or "").strip()
                            if v:
                                obj[k] = v
                        hls = [str(h).strip() for h in (e.get("highlights") or []) if str(h).strip()]
                        if hls:
                            obj["highlights"] = hls
                        out_entries.append(obj)
                elif kind == "education":
                    for e in items:
                        inst = str(e.get("institution") or "").strip()
                        area = str(e.get("area") or "").strip()
                        if not inst and not area:
                            continue
                        obj = {"institution": inst, "area": area}
                        for k in ("degree", "location", "start_date", "end_date", "summary"):
                            v = str(e.get(k) or "").strip()
                            if v:
                                obj[k] = v
                        hls = [str(h).strip() for h in (e.get("highlights") or []) if str(h).strip()]
                        if hls:
                            obj["highlights"] = hls
                        out_entries.append(obj)
                elif kind == "normal":
                    for e in items:
                        nm = join_md_link(str(e.get("name") or ""), str(e.get("url") or ""))
                        if not nm:
                            continue
                        obj = {"name": nm}
                        for k in ("date", "start_date", "end_date", "location", "summary"):
                            v = str(e.get(k) or "").strip()
                            if v:
                                obj[k] = v
                        hls = [str(h).strip() for h in (e.get("highlights") or []) if str(h).strip()]
                        if hls:
                            obj["highlights"] = hls
                        out_entries.append(obj)
                elif kind == "one_line":
                    for e in items:
                        lbl = str(e.get("label") or "").strip()
                        det = str(e.get("details") or "").strip()
                        if lbl or det:
                            out_entries.append({"label": lbl, "details": det})
                elif kind == "bullet":
                    for e in items:
                        b = str(e.get("bullet") or "").strip()
                        if b:
                            out_entries.append({"bullet": b})

                if out_entries:
                    sections_map[title] = out_entries

            new_cv["sections"] = sections_map
            data["cv"] = new_cv

            with yaml_path.open("w", encoding="utf-8") as fh:
                y.dump(data, fh)

            t0 = time.monotonic()
            proc = subprocess.run(
                [sys.executable, "-m", "rendercv", "render", str(yaml_path)],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
            )
            elapsed_ms = int((time.monotonic() - t0) * 1000)

            if proc.returncode != 0:
                yaml_path.write_text(backup, encoding="utf-8")
                err = (proc.stderr or proc.stdout or "RenderCV validation failed").strip()
                return False, err, elapsed_ms

            return True, f"Saved & rendered in {elapsed_ms} ms", elapsed_ms
        except Exception as exc:
            yaml_path.write_text(backup, encoding="utf-8")
            return False, str(exc), 0


def run_full_site_build() -> tuple[bool, str]:
    with RENDER_LOCK:
        for lang in ("zh", "en"):
            p = subprocess.run(
                [sys.executable, "-m", "rendercv", "render", str(FILES[lang]["yaml"])],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
            )
            if p.returncode != 0:
                return False, (p.stderr or p.stdout).strip()
        for args in ([], ["--check"]):
            p = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build_site.py"), *args],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
            )
            if p.returncode != 0:
                return False, (p.stderr or p.stdout).strip()
        return True, "Built full site & passed all checks (PDF, HTML, Markdown, JSON Resume, llms.txt)."


EDITOR_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Resume Studio — Local Editor</title>
  <style>
    :root {
      --bg: #f1f5f9;
      --surface: #ffffff;
      --surface-2: #f8fafc;
      --text: #0f172a;
      --muted: #64748b;
      --border: #e2e8f0;
      --accent: #004f90;
      --accent-hover: #003a6b;
      --danger: #dc2626;
      --ok: #16a34a;
      --warn: #d97706;
      --editor-font-size: 16px;
    }
    * { box-sizing: border-box; }
    html, body { height: 100%; margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans CJK SC", "PingFang SC", sans-serif; color: var(--text); background: var(--bg); }
    body { display: flex; flex-direction: column; overflow: hidden; }

    header {
      display: flex; align-items: center; justify-content: space-between; gap: 12px;
      padding: 10px 16px; background: var(--surface); border-bottom: 1px solid var(--border);
      flex-shrink: 0;
    }
    .brand { display: flex; align-items: center; gap: 12px; }
    .brand h1 { margin: 0; font-size: 16px; font-weight: 700; letter-spacing: -0.01em; }
    .tabs { display: flex; gap: 4px; background: var(--bg); padding: 3px; border-radius: 8px; }
    .tab {
      border: 0; background: transparent; padding: 6px 12px; border-radius: 6px;
      font-size: 13px; font-weight: 500; cursor: pointer; color: var(--muted);
    }
    .tab.active { background: var(--surface); color: var(--text); box-shadow: 0 1px 2px rgba(0,0,0,0.08); }

    .toolbar { display: flex; align-items: center; gap: 8px; }
    .font-ctl { display: inline-flex; align-items: center; border: 1px solid var(--border); border-radius: 7px; overflow: hidden; background: var(--surface); }
    .font-ctl button { border: 0; background: transparent; padding: 5px 8px; font-size: 12px; font-weight: 600; color: var(--text); cursor: pointer; }
    .font-ctl button:hover { background: var(--surface-2); color: var(--accent); }
    .font-ctl span { font-size: 12px; color: var(--muted); padding: 0 6px; min-width: 38px; text-align: center; cursor: pointer; user-select: none; border-left: 1px solid var(--border); border-right: 1px solid var(--border); }
    .toggle-label { display: inline-flex; align-items: center; gap: 5px; font-size: 12.5px; color: var(--muted); cursor: pointer; user-select: none; margin-right: 4px; }
    .status { font-size: 12px; color: var(--muted); margin-right: 6px; display: flex; align-items: center; gap: 6px; }
    .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--ok); display: inline-block; }
    .dot.dirty { background: var(--warn); }
    .dot.error { background: var(--danger); }

    button.btn {
      border: 1px solid var(--border); background: var(--surface); color: var(--text);
      padding: 6px 12px; border-radius: 7px; font-size: 13px; font-weight: 500;
      cursor: pointer; display: inline-flex; align-items: center; gap: 6px;
    }
    button.btn:hover { border-color: var(--accent); color: var(--accent); }
    button.btn-primary { background: var(--accent); border-color: var(--accent); color: #fff; }
    button.btn-primary:hover { background: var(--accent-hover); border-color: var(--accent-hover); color: #fff; }
    button.btn-sm { padding: 4px 8px; font-size: 12px; }
    button.btn-icon { padding: 4px 7px; font-size: 12px; line-height: 1; }
    button.btn-danger:hover { border-color: var(--danger); color: var(--danger); }
    button:disabled { opacity: 0.55; cursor: not-allowed; }

    .workspace { display: grid; grid-template-columns: minmax(420px, 1.08fr) minmax(380px, 0.92fr); flex: 1; min-height: 0; }
    .editor-pane { overflow-y: auto; padding: 16px 20px 80px; border-right: 1px solid var(--border); }
    .preview-pane { display: flex; flex-direction: column; min-height: 0; background: #cbd5e1; }
    .preview-bar {
      display: flex; align-items: center; justify-content: space-between; padding: 8px 14px;
      background: var(--surface-2); border-bottom: 1px solid var(--border); font-size: 12px; color: var(--muted);
    }
    .preview-body { flex: 1; overflow-y: auto; padding: 18px; display: flex; flex-direction: column; align-items: center; gap: 16px; }
    .preview-body img.page { width: 100%; max-width: 720px; background: #fff; box-shadow: 0 4px 16px rgba(15,23,42,0.18); border-radius: 3px; }
    .preview-body iframe { width: 100%; height: 100%; border: 0; background: #fff; }

    .panel {
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
      margin-bottom: 14px; overflow: hidden;
    }
    .panel-head {
      display: flex; align-items: center; justify-content: space-between; gap: 8px;
      padding: 10px 14px; background: var(--surface-2); border-bottom: 1px solid var(--border);
    }
    .panel-head-left { display: flex; align-items: center; gap: 8px; flex: 1; min-width: 0; }
    .panel-title-input {
      font-size: calc(var(--editor-font-size) + 1px); font-weight: 700; border: 1px solid transparent; background: transparent;
      color: var(--text); padding: 3px 6px; border-radius: 5px; width: 240px;
    }
    .panel-title-input:hover, .panel-title-input:focus { border-color: var(--border); background: var(--surface); outline: none; }
    .badge { font-size: 11px; padding: 2px 7px; border-radius: 99px; background: #e2e8f0; color: #475569; font-weight: 500; }
    .panel-body { padding: 14px; display: flex; flex-direction: column; gap: 12px; }

    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; }
    .field { display: flex; flex-direction: column; gap: 5px; }
    .field label { font-size: calc(var(--editor-font-size) - 2px); font-weight: 600; color: var(--muted); }
    input[type="text"], input[type="email"], input[type="url"], select, textarea {
      width: 100%; border: 1px solid var(--border); border-radius: 6px; padding: 8px 10px;
      font: inherit; font-size: var(--editor-font-size); color: var(--text); background: var(--surface);
    }
    input:focus, select:focus, textarea:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 2px rgba(0,79,144,0.12); }
    textarea { resize: vertical; min-height: 68px; line-height: 1.6; }

    .entry-card {
      border: 1px solid var(--border); border-radius: 8px; padding: 12px;
      background: var(--surface-2); display: flex; flex-direction: column; gap: 10px;
    }
    .entry-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
    .entry-label { font-size: calc(var(--editor-font-size) - 1px); font-weight: 700; color: var(--accent); }

    .bullet-row, .inline-row { display: flex; align-items: flex-start; gap: 6px; }
    .bullet-row textarea { min-height: 44px; flex: 1; }
    .inline-row input, .inline-row select { flex: 1; }
    .row-actions { display: flex; gap: 4px; flex-shrink: 0; }

    .hint { font-size: 11.5px; color: var(--muted); }
    .error-banner {
      display: none; margin: 10px 16px 0; padding: 10px 14px; border-radius: 8px;
      background: #fef2f2; border: 1px solid #fecaca; color: #991b1b;
      font-size: 12.5px; white-space: pre-wrap; max-height: 140px; overflow-y: auto;
    }
    .error-banner.show { display: block; }
    .add-section-bar {
      display: flex; gap: 8px; align-items: center; padding: 12px 14px;
      border: 1px dashed var(--border); border-radius: 10px; background: var(--surface);
    }
    .add-section-bar input { flex: 1; }
    .add-section-bar select { width: 170px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <h1>Resume Studio</h1>
      <div class="tabs">
        <button class="tab active" data-lang="zh">中文简历</button>
        <button class="tab" data-lang="en">English Resume</button>
      </div>
    </div>
    <div class="toolbar">
      <div class="status"><span class="dot" id="statusDot"></span><span id="statusText">Ready</span></div>
      <div class="font-ctl" title="Adjust editor font size (click number to reset to 16px)">
        <button type="button" id="fontDecBtn" aria-label="Decrease font size">A−</button>
        <span id="fontSizeVal">16px</span>
        <button type="button" id="fontIncBtn" aria-label="Increase font size">A+</button>
      </div>
      <label class="toggle-label" title="Automatically re-render preview shortly after you pause typing">
        <input type="checkbox" id="autoPreviewToggle" checked /> Live preview
      </label>
      <button class="btn" id="buildAllBtn" title="Rebuild both resumes + llms.txt + resume.json + index.html and run checks">Build Full Site</button>
      <button class="btn btn-primary" id="saveBtn">Save &amp; Render (⌘S)</button>
    </div>
  </header>

  <div class="error-banner" id="errorBanner"></div>

  <div class="workspace">
    <div class="editor-pane" id="editorPane"></div>
    <div class="preview-pane">
      <div class="preview-bar">
        <span id="pageCount">Preview</span>
        <div class="row-actions">
          <button class="btn btn-sm" id="toggleViewBtn">Switch to PDF</button>
          <a class="btn btn-sm" id="downloadPdfLink" href="/api/pdf?lang=zh" target="_blank" style="text-decoration:none;border:1px solid var(--border);background:#fff;color:var(--text);padding:4px 8px;border-radius:6px;">Open PDF ↗</a>
        </div>
      </div>
      <div class="preview-body" id="previewBody"></div>
    </div>
  </div>

<script>
const SOCIAL_OPTIONS = ["GitHub", "LinkedIn", "ORCID", "Google Scholar", "X", "GitLab", "StackOverflow", "YouTube", "Telegram"];
const SECTION_LABELS = {
  text: "Paragraph",
  experience: "Experience",
  education: "Education",
  normal: "Entries / Publications / Awards",
  one_line: "Key-Value List (Skills)",
  bullet: "Bullet List",
};

let currentLang = "zh";
let state = null;
let dirty = false;
let viewMode = "png"; // "png" | "pdf"
let autoTimer = null;
let saveInFlight = false;
let pendingResave = false;

const editorPane = document.getElementById("editorPane");
const previewBody = document.getElementById("previewBody");
const statusDot = document.getElementById("statusDot");
const statusText = document.getElementById("statusText");
const errorBanner = document.getElementById("errorBanner");
const saveBtn = document.getElementById("saveBtn");
const buildAllBtn = document.getElementById("buildAllBtn");
const autoPreviewToggle = document.getElementById("autoPreviewToggle");
const toggleViewBtn = document.getElementById("toggleViewBtn");
const downloadPdfLink = document.getElementById("downloadPdfLink");
const pageCount = document.getElementById("pageCount");

function setStatus(kind, msg) {
  statusDot.className = "dot" + (kind === "dirty" ? " dirty" : kind === "error" ? " error" : "");
  statusText.textContent = msg;
}
function showError(msg) {
  if (!msg) { errorBanner.classList.remove("show"); errorBanner.textContent = ""; return; }
  errorBanner.textContent = msg;
  errorBanner.classList.add("show");
}
function scheduleAutoSave() {
  if (!autoPreviewToggle.checked) return;
  if (autoTimer) clearTimeout(autoTimer);
  autoTimer = setTimeout(() => {
    autoTimer = null;
    if (dirty) saveCurrent();
  }, 650);
}
function markDirty() {
  dirty = true;
  setStatus("dirty", autoPreviewToggle.checked ? "Updating preview..." : "Unsaved changes");
  scheduleAutoSave();
}
function autoGrow(ta) {
  ta.style.height = "auto";
  ta.style.height = Math.max(44, ta.scrollHeight + 2) + "px";
}
function bindTextareaEnhancements(ta, onChange) {
  ta.addEventListener("input", e => { autoGrow(ta); onChange(e.target.value); markDirty(); });
  ta.addEventListener("keydown", e => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "b") {
      e.preventDefault();
      const s = ta.selectionStart, end = ta.selectionEnd;
      const sel = ta.value.slice(s, end);
      const wrapped = sel.startsWith("**") && sel.endsWith("**") && sel.length >= 4
        ? sel.slice(2, -2) : `**${sel || "bold"}**`;
      ta.setRangeText(wrapped, s, end, "select");
      autoGrow(ta);
      onChange(ta.value);
      markDirty();
    }
  });
  requestAnimationFrame(() => autoGrow(ta));
}

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "className") node.className = v;
    else if (k.startsWith("on") && typeof v === "function") node.addEventListener(k.slice(2).toLowerCase(), v);
    else if (k === "value") node.value = v ?? "";
    else node.setAttribute(k, v);
  }
  for (const c of children) {
    if (c == null) continue;
    node.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
  }
  return node;
}

function fieldInput(label, value, onChange, { type = "text", placeholder = "" } = {}) {
  const inp = type === "textarea"
    ? el("textarea", { value, placeholder, oninput: e => { onChange(e.target.value); markDirty(); } })
    : el("input", { type, value, placeholder, oninput: e => { onChange(e.target.value); markDirty(); } });
  return el("div", { className: "field" }, el("label", {}, label), inp);
}

function moveItem(arr, idx, delta) {
  const target = idx + delta;
  if (target < 0 || target >= arr.length) return;
  [arr[idx], arr[target]] = [arr[target], arr[idx]];
  markDirty();
  renderForm();
}

function renderHighlights(highlights, onUpdate) {
  const wrap = el("div", { className: "field" },
    el("label", {}, "Highlights (⌘B for **bold**, supports [link](url))")
  );
  highlights.forEach((h, i) => {
    const ta = el("textarea", {
      value: h,
      placeholder: "Describe impact, architecture, and metrics...",
    });
    bindTextareaEnhancements(ta, v => { highlights[i] = v; });
    wrap.appendChild(el("div", { className: "bullet-row" },
      ta,
      el("div", { className: "row-actions" },
        el("button", { className: "btn btn-icon", title: "Move up", onclick: () => { if (i > 0) { [highlights[i-1], highlights[i]] = [highlights[i], highlights[i-1]]; markDirty(); onUpdate(); } } }, "↑"),
        el("button", { className: "btn btn-icon", title: "Move down", onclick: () => { if (i < highlights.length - 1) { [highlights[i+1], highlights[i]] = [highlights[i], highlights[i+1]]; markDirty(); onUpdate(); } } }, "↓"),
        el("button", { className: "btn btn-icon btn-danger", title: "Delete bullet", onclick: () => { highlights.splice(i, 1); markDirty(); onUpdate(); } }, "×")
      )
    ));
  });
  wrap.appendChild(el("div", {},
    el("button", { className: "btn btn-sm", onclick: () => { highlights.push(""); markDirty(); onUpdate(); } }, "+ Add bullet")
  ));
  return wrap;
}

function renderBasicsPanel() {
  const b = state.basics;
  const body = el("div", { className: "panel-body" },
    el("div", { className: "grid-2" },
      fieldInput("Name", b.name, v => b.name = v),
      fieldInput("Headline / Title", b.headline, v => b.headline = v)
    ),
    el("div", { className: "grid-2" },
      fieldInput("Location", b.location, v => b.location = v),
      fieldInput("Email", b.email, v => b.email = v, { type: "email" })
    ),
    el("div", { className: "grid-2" },
      fieldInput("Phone (with country code, e.g. +86 ...)", b.phone, v => b.phone = v),
      fieldInput("Website / Blog URL", b.website, v => b.website = v, { type: "url" })
    )
  );

  const socWrap = el("div", { className: "field" }, el("label", {}, "Social Profiles"));
  b.social_networks.forEach((s, idx) => {
    const sel = el("select", { onchange: e => { s.network = e.target.value; markDirty(); } });
    const opts = SOCIAL_OPTIONS.includes(s.network) ? SOCIAL_OPTIONS : [s.network, ...SOCIAL_OPTIONS];
    opts.forEach(o => {
      const opt = el("option", { value: o }, o);
      if (o === s.network) opt.selected = true;
      sel.appendChild(opt);
    });
    socWrap.appendChild(el("div", { className: "inline-row" },
      sel,
      el("input", { type: "text", value: s.username, placeholder: "Username / Handle", oninput: e => { s.username = e.target.value; markDirty(); } }),
      el("button", { className: "btn btn-icon btn-danger", onclick: () => { b.social_networks.splice(idx, 1); markDirty(); renderForm(); } }, "×")
    ));
  });
  socWrap.appendChild(el("div", {},
    el("button", { className: "btn btn-sm", onclick: () => { b.social_networks.push({ network: "LinkedIn", username: "" }); markDirty(); renderForm(); } }, "+ Add social link")
  ));
  body.appendChild(socWrap);

  return el("section", { className: "panel" },
    el("div", { className: "panel-head" },
      el("div", { className: "panel-head-left" }, el("strong", {}, "Header & Contact"), el("span", { className: "badge" }, state.label))
    ),
    body
  );
}

function renderSectionPanel(sec, secIdx) {
  const body = el("div", { className: "panel-body" });

  if (sec.type === "text") {
    sec.items.forEach((txt, i) => {
      const ta = el("textarea", { style: "min-height:92px", value: txt });
      bindTextareaEnhancements(ta, v => { sec.items[i] = v; });
      body.appendChild(el("div", { className: "bullet-row" },
        ta,
        sec.items.length > 1 ? el("button", { className: "btn btn-icon btn-danger", onclick: () => { sec.items.splice(i, 1); markDirty(); renderForm(); } }, "×") : null
      ));
    });
    body.appendChild(el("div", {}, el("button", { className: "btn btn-sm", onclick: () => { sec.items.push(""); markDirty(); renderForm(); } }, "+ Add paragraph")));
  } else if (sec.type === "experience") {
    sec.items.forEach((item, i) => {
      body.appendChild(el("div", { className: "entry-card" },
        el("div", { className: "entry-head" },
          el("span", { className: "entry-label" }, item.company || `Role #${i + 1}`),
          el("div", { className: "row-actions" },
            el("button", { className: "btn btn-icon", onclick: () => moveItem(sec.items, i, -1) }, "↑"),
            el("button", { className: "btn btn-icon", onclick: () => moveItem(sec.items, i, 1) }, "↓"),
            el("button", { className: "btn btn-icon btn-danger", onclick: () => { sec.items.splice(i, 1); markDirty(); renderForm(); } }, "×")
          )
        ),
        el("div", { className: "grid-2" },
          fieldInput("Company", item.company, v => item.company = v),
          fieldInput("Position / Title", item.position, v => item.position = v)
        ),
        el("div", { className: "grid-3" },
          fieldInput("Start Date (YYYY-MM)", item.start_date, v => item.start_date = v, { placeholder: "2023-05" }),
          fieldInput("End Date (YYYY-MM or present)", item.end_date, v => item.end_date = v, { placeholder: "present" }),
          fieldInput("Company URL (optional)", item.url, v => item.url = v, { type: "url", placeholder: "https://..." })
        ),
        renderHighlights(item.highlights, renderForm)
      ));
    });
    body.appendChild(el("div", {},
      el("button", { className: "btn btn-sm", onclick: () => { sec.items.unshift({ company: "", url: "", position: "", location: "", start_date: "", end_date: "", summary: "", highlights: [""] }); markDirty(); renderForm(); } }, "+ Add role (at top)")
    ));
  } else if (sec.type === "education") {
    sec.items.forEach((item, i) => {
      body.appendChild(el("div", { className: "entry-card" },
        el("div", { className: "entry-head" },
          el("span", { className: "entry-label" }, item.institution || `Education #${i + 1}`),
          el("div", { className: "row-actions" },
            el("button", { className: "btn btn-icon", onclick: () => moveItem(sec.items, i, -1) }, "↑"),
            el("button", { className: "btn btn-icon", onclick: () => moveItem(sec.items, i, 1) }, "↓"),
            el("button", { className: "btn btn-icon btn-danger", onclick: () => { sec.items.splice(i, 1); markDirty(); renderForm(); } }, "×")
          )
        ),
        el("div", { className: "grid-3" },
          fieldInput("Institution", item.institution, v => item.institution = v),
          fieldInput("Area / Major", item.area, v => item.area = v),
          fieldInput("Degree", item.degree, v => item.degree = v)
        ),
        el("div", { className: "grid-2" },
          fieldInput("Start Date (YYYY-MM)", item.start_date, v => item.start_date = v),
          fieldInput("End Date (YYYY-MM)", item.end_date, v => item.end_date = v)
        ),
        renderHighlights(item.highlights, renderForm)
      ));
    });
    body.appendChild(el("div", {},
      el("button", { className: "btn btn-sm", onclick: () => { sec.items.push({ institution: "", area: "", degree: "", location: "", start_date: "", end_date: "", summary: "", highlights: [] }); markDirty(); renderForm(); } }, "+ Add education")
    ));
  } else if (sec.type === "normal") {
    sec.items.forEach((item, i) => {
      body.appendChild(el("div", { className: "entry-card" },
        el("div", { className: "entry-head" },
          el("span", { className: "entry-label" }, item.name || `Entry #${i + 1}`),
          el("div", { className: "row-actions" },
            el("button", { className: "btn btn-icon", onclick: () => moveItem(sec.items, i, -1) }, "↑"),
            el("button", { className: "btn btn-icon", onclick: () => moveItem(sec.items, i, 1) }, "↓"),
            el("button", { className: "btn btn-icon btn-danger", onclick: () => { sec.items.splice(i, 1); markDirty(); renderForm(); } }, "×")
          )
        ),
        el("div", { className: "grid-2" },
          fieldInput("Title / Name", item.name, v => item.name = v),
          fieldInput("Link URL (optional)", item.url, v => item.url = v, { type: "url", placeholder: "https://..." })
        ),
        el("div", { className: "grid-2" },
          fieldInput("Publisher / Venue / Summary", item.summary, v => item.summary = v),
          fieldInput("Date (YYYY-MM)", item.date, v => item.date = v, { placeholder: "2024-06" })
        ),
        item.highlights.length > 0 ? renderHighlights(item.highlights, renderForm) : el("div", {},
          el("button", { className: "btn btn-sm", onclick: () => { item.highlights.push(""); markDirty(); renderForm(); } }, "+ Add highlights")
        )
      ));
    });
    body.appendChild(el("div", {},
      el("button", { className: "btn btn-sm", onclick: () => { sec.items.unshift({ name: "", url: "", date: "", start_date: "", end_date: "", location: "", summary: "", highlights: [] }); markDirty(); renderForm(); } }, "+ Add entry")
    ));
  } else if (sec.type === "one_line") {
    sec.items.forEach((item, i) => {
      body.appendChild(el("div", { className: "inline-row" },
        el("input", { type: "text", style: "max-width:190px;font-weight:600", value: item.label, placeholder: "Category", oninput: e => { item.label = e.target.value; markDirty(); } }),
        el("input", { type: "text", value: item.details, placeholder: "Comma-separated skills or details...", oninput: e => { item.details = e.target.value; markDirty(); } }),
        el("div", { className: "row-actions" },
          el("button", { className: "btn btn-icon", onclick: () => moveItem(sec.items, i, -1) }, "↑"),
          el("button", { className: "btn btn-icon", onclick: () => moveItem(sec.items, i, 1) }, "↓"),
          el("button", { className: "btn btn-icon btn-danger", onclick: () => { sec.items.splice(i, 1); markDirty(); renderForm(); } }, "×")
        )
      ));
    });
    body.appendChild(el("div", {},
      el("button", { className: "btn btn-sm", onclick: () => { sec.items.push({ label: "", details: "" }); markDirty(); renderForm(); } }, "+ Add row")
    ));
  } else if (sec.type === "bullet") {
    sec.items.forEach((item, i) => {
      body.appendChild(el("div", { className: "bullet-row" },
        el("textarea", { value: item.bullet, oninput: e => { item.bullet = e.target.value; markDirty(); } }),
        el("button", { className: "btn btn-icon btn-danger", onclick: () => { sec.items.splice(i, 1); markDirty(); renderForm(); } }, "×")
      ));
    });
    body.appendChild(el("div", {},
      el("button", { className: "btn btn-sm", onclick: () => { sec.items.push({ bullet: "" }); markDirty(); renderForm(); } }, "+ Add bullet")
    ));
  }

  return el("section", { className: "panel" },
    el("div", { className: "panel-head" },
      el("div", { className: "panel-head-left" },
        el("input", { className: "panel-title-input", value: sec.title, oninput: e => { sec.title = e.target.value; markDirty(); } }),
        el("span", { className: "badge" }, SECTION_LABELS[sec.type] || sec.type)
      ),
      el("div", { className: "row-actions" },
        el("button", { className: "btn btn-icon", title: "Move section up", onclick: () => moveItem(state.sections, secIdx, -1) }, "↑"),
        el("button", { className: "btn btn-icon", title: "Move section down", onclick: () => moveItem(state.sections, secIdx, 1) }, "↓"),
        el("button", { className: "btn btn-icon btn-danger", title: "Remove section", onclick: () => { if (confirm(`Remove section "${sec.title}"?`)) { state.sections.splice(secIdx, 1); markDirty(); renderForm(); } } }, "×")
      )
    ),
    body
  );
}

function renderAddSectionBar() {
  const nameInp = el("input", { type: "text", placeholder: "New section title (e.g. Projects / 开源项目)" });
  const typeSel = el("select", {});
  for (const [k, v] of Object.entries(SECTION_LABELS)) {
    typeSel.appendChild(el("option", { value: k }, v));
  }
  typeSel.value = "normal";
  const addBtn = el("button", {
    className: "btn",
    onclick: () => {
      const title = nameInp.value.trim();
      if (!title) return;
      const t = typeSel.value;
      const defaultItems = t === "text" ? [""]
        : t === "one_line" ? [{ label: "", details: "" }]
        : t === "bullet" ? [{ bullet: "" }]
        : t === "experience" ? [{ company: "", url: "", position: "", location: "", start_date: "", end_date: "", summary: "", highlights: [""] }]
        : t === "education" ? [{ institution: "", area: "", degree: "", location: "", start_date: "", end_date: "", summary: "", highlights: [] }]
        : [{ name: "", url: "", date: "", start_date: "", end_date: "", location: "", summary: "", highlights: [""] }];
      state.sections.push({ title, type: t, items: defaultItems });
      markDirty();
      renderForm();
    }
  }, "+ Add Section");

  return el("div", { className: "add-section-bar" }, nameInp, typeSel, addBtn);
}

function renderForm() {
  editorPane.innerHTML = "";
  editorPane.appendChild(renderBasicsPanel());
  state.sections.forEach((sec, i) => editorPane.appendChild(renderSectionPanel(sec, i)));
  editorPane.appendChild(renderAddSectionBar());
}

function renderPreview() {
  const ts = Date.now();
  downloadPdfLink.href = `/api/pdf?lang=${currentLang}&t=${ts}`;
  previewBody.innerHTML = "";
  const pages = state.pages || [];
  if (viewMode === "pdf") {
    pageCount.textContent = `PDF Preview (${pages.length || "?"} page${pages.length === 1 ? "" : "s"})`;
    toggleViewBtn.textContent = "Switch to Pages";
    previewBody.style.padding = "0";
    previewBody.appendChild(el("iframe", { src: `/api/pdf?lang=${currentLang}&t=${ts}#view=FitH` }));
  } else {
    pageCount.textContent = `Rendered Pages (${pages.length} page${pages.length === 1 ? "" : "s"})`;
    toggleViewBtn.textContent = "Switch to PDF";
    previewBody.style.padding = "18px";
    if (!pages.length) {
      previewBody.appendChild(el("div", { className: "hint" }, "No rendered preview yet — click Save & Render."));
      return;
    }
    pages.forEach((name, idx) => {
      previewBody.appendChild(el("img", {
        className: "page",
        src: `/api/png/${encodeURIComponent(name)}?t=${ts}`,
        alt: `Page ${idx + 1}`,
      }));
    });
  }
}

async function loadLang(lang) {
  if (dirty && !confirm("You have unsaved changes. Switch language and discard them?")) return;
  currentLang = lang;
  document.querySelectorAll(".tab").forEach(t => t.classList.toggle("active", t.dataset.lang === lang));
  showError("");
  setStatus("ok", "Loading...");
  const res = await fetch(`/api/resume?lang=${lang}`);
  state = await res.json();
  dirty = false;
  renderForm();
  renderPreview();
  setStatus("ok", "Loaded");
}

async function saveCurrent() {
  if (autoTimer) { clearTimeout(autoTimer); autoTimer = null; }
  if (saveInFlight) { pendingResave = true; return; }
  saveInFlight = true;
  saveBtn.disabled = true;
  showError("");
  setStatus("dirty", "Rendering...");
  const langAtSave = currentLang;
  dirty = false;
  try {
    const res = await fetch(`/api/resume?lang=${langAtSave}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(state),
    });
    const data = await res.json();
    if (!res.ok || !data.ok) {
      dirty = true;
      setStatus("error", "Validation / render failed (previous file preserved)");
      showError(data.message || "Unknown error");
    } else if (langAtSave === currentLang) {
      state.pages = data.pages || [];
      setStatus("ok", data.message);
      renderPreview();
    }
  } catch (err) {
    dirty = true;
    setStatus("error", "Network error");
    showError(String(err));
  } finally {
    saveInFlight = false;
    saveBtn.disabled = false;
    if (pendingResave) {
      pendingResave = false;
      saveCurrent();
    }
  }
}

async function buildFullSite() {
  if (dirty) {
    await saveCurrent();
    if (dirty) return;
  }
  buildAllBtn.disabled = true;
  showError("");
  setStatus("dirty", "Building full site & running checks...");
  try {
    const res = await fetch("/api/build-site", { method: "POST" });
    const data = await res.json();
    if (!res.ok || !data.ok) {
      setStatus("error", "Site build/check failed");
      showError(data.message || "Build failed");
    } else {
      setStatus("ok", data.message);
    }
  } catch (err) {
    setStatus("error", "Network error");
    showError(String(err));
  } finally {
    buildAllBtn.disabled = false;
  }
}

const fontDecBtn = document.getElementById("fontDecBtn");
const fontIncBtn = document.getElementById("fontIncBtn");
const fontSizeVal = document.getElementById("fontSizeVal");
const DEFAULT_FONT_SIZE = 16;
let editorFontSize = Math.min(24, Math.max(12, Number(localStorage.getItem("resumeStudioFontSize")) || DEFAULT_FONT_SIZE));

function applyEditorFontSize(size) {
  editorFontSize = Math.min(24, Math.max(12, size));
  document.documentElement.style.setProperty("--editor-font-size", editorFontSize + "px");
  fontSizeVal.textContent = editorFontSize + "px";
  localStorage.setItem("resumeStudioFontSize", String(editorFontSize));
  requestAnimationFrame(() => editorPane.querySelectorAll("textarea").forEach(autoGrow));
}

fontDecBtn.addEventListener("click", () => applyEditorFontSize(editorFontSize - 1));
fontIncBtn.addEventListener("click", () => applyEditorFontSize(editorFontSize + 1));
fontSizeVal.addEventListener("click", () => applyEditorFontSize(DEFAULT_FONT_SIZE));
applyEditorFontSize(editorFontSize);

document.querySelectorAll(".tab").forEach(btn => {
  btn.addEventListener("click", () => loadLang(btn.dataset.lang));
});
saveBtn.addEventListener("click", saveCurrent);
buildAllBtn.addEventListener("click", buildFullSite);
toggleViewBtn.addEventListener("click", () => {
  viewMode = viewMode === "png" ? "pdf" : "png";
  renderPreview();
});
window.addEventListener("keydown", e => {
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "s") {
    e.preventDefault();
    saveCurrent();
  }
});
window.addEventListener("beforeunload", e => {
  if (dirty) { e.preventDefault(); e.returnValue = ""; }
});

loadLang("zh");
</script>
</body>
</html>
"""


class EditorHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args: Any) -> None:
        pass

    def _send_json(self, code: int, data: Any) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(self, code: int, content_type: str, body: bytes) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        lang = qs.get("lang", ["zh"])[0]
        if lang not in FILES:
            lang = "zh"

        if parsed.path in ("/", "/index.html"):
            self._send_bytes(200, "text/html; charset=utf-8", EDITOR_HTML.encode("utf-8"))
            return

        if parsed.path == "/api/resume":
            try:
                self._send_json(200, serialize_cv_for_ui(lang))
            except Exception as exc:
                self._send_json(500, {"ok": False, "message": str(exc)})
            return

        if parsed.path == "/api/pdf":
            pdf_path = FILES[lang]["pdf"]
            if not pdf_path.exists():
                self._send_json(404, {"ok": False, "message": "PDF not built yet"})
                return
            self._send_bytes(200, "application/pdf", pdf_path.read_bytes())
            return

        if parsed.path.startswith("/api/png/"):
            name = pathlib.Path(urllib.parse.unquote(parsed.path[len("/api/png/"):])).name
            if not re.match(r"^resume\.(zh|en)_\d+\.png$", name):
                self._send_json(400, {"ok": False, "message": "Invalid image name"})
                return
            img_path = BUILD_DIR / name
            if not img_path.exists():
                self._send_json(404, {"ok": False, "message": "Image not found"})
                return
            self._send_bytes(200, "image/png", img_path.read_bytes())
            return

        self._send_json(404, {"ok": False, "message": "Not found"})

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        lang = qs.get("lang", ["zh"])[0]
        if lang not in FILES:
            self._send_json(400, {"ok": False, "message": "Invalid lang"})
            return

        if parsed.path == "/api/resume":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            try:
                payload = json.loads(raw.decode("utf-8"))
            except json.JSONDecodeError as exc:
                self._send_json(400, {"ok": False, "message": f"Invalid JSON: {exc}"})
                return
            ok, msg, elapsed = apply_ui_payload_to_yaml(lang, payload)
            self._send_json(
                200 if ok else 422,
                {"ok": ok, "message": msg, "elapsed_ms": elapsed, "pages": list_png_pages(lang)},
            )
            return

        if parsed.path == "/api/build-site":
            ok, msg = run_full_site_build()
            self._send_json(200 if ok else 500, {"ok": ok, "message": msg})
            return

        self._send_json(404, {"ok": False, "message": "Not found"})


class ReusableTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=4321)
    parser.add_argument("--no-open", action="store_true", help="Do not open browser automatically")
    args = parser.parse_args()

    url = f"http://{args.host}:{args.port}"
    with ReusableTCPServer((args.host, args.port), EditorHandler) as httpd:
        print(f"Resume Studio running at {url}  (Press Ctrl+C to stop)", flush=True)
        if not args.no_open:
            threading.Timer(0.4, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped Resume Studio.")


if __name__ == "__main__":
    main()
