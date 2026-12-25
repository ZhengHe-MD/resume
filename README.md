# Resume

Online version: <https://zhenghe-md.github.io/resume/>

Built with [RenderCV](https://rendercv.com/) (v2.8, Typst-powered), managed with [uv](https://docs.astral.sh/uv/), and deployed automatically to GitHub Pages via GitHub Actions.

## Structure

- [resume.zh.yaml](./resume.zh.yaml) — Chinese resume source → `dist/resume.pdf`, `dist/resume.html`, `dist/resume.md`
- [resume.en.yaml](./resume.en.yaml) — English resume source → `dist/resume-en.pdf`, `dist/resume-en.html`, `dist/resume-en.md`
- [index.html](./index.html) — Landing page template (enriched with Schema.org `ProfilePage` + `Person` JSON-LD on build)
- [scripts/build_site.py](./scripts/build_site.py) — Auto-generates `dist/resume.json` (JSON Resume v1.0.0), `dist/about.zh.json` (privacy-safe Chinese timeline for `/about/`), `dist/llms.txt`, `dist/llms-full.txt`, `dist/sitemap.xml`, cleaned Markdown twins, and runs `--check` audits
- [scripts/editor.py](./scripts/editor.py) — Local WYSIWYG form editor (`make edit`) with live Typst preview
- [.github/workflows/deploy.yml](./.github/workflows/deploy.yml) — Builds, verifies, and deploys `dist/` to GitHub Pages on `ubuntu-latest`

Generated files in `dist/` and `build/` are gitignored—only source YAML and config are tracked in git.

## Quick Start

```bash
# Install CJK font on macOS (matches Ubuntu CI's fonts-noto-cjk)
brew install --cask font-noto-sans-cjk-sc

# Install Python dependencies via uv
make sync

# Open local WYSIWYG form editor with live side-by-side preview
make edit

# Build PDFs, HTML, Markdown, JSON Resume, llms.txt & verify outputs
make build && make check

# Live-rebuild on save while editing
make watch-zh
make watch-en

# Open generated PDFs in Preview (macOS)
make open
```

## Switching Themes

Change `design.theme` in `resume.zh.yaml` or `resume.en.yaml` to any built-in RenderCV theme:
`classic`, `engineeringresumes`, `engineeringclassic`, `sb2nov`, `moderncv`, `harvard`, `ink`, `opal`, `ember`.
