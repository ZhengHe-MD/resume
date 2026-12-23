# Resume

Online version: <https://zhenghe-md.github.io/resume/>

Built with [RenderCV](https://rendercv.com/) (v2.8, Typst-powered), managed with [uv](https://docs.astral.sh/uv/), and deployed automatically to GitHub Pages via GitHub Actions.

## Structure

- [resume.zh.yaml](./resume.zh.yaml) — Chinese resume source → builds `dist/resume.pdf` and `dist/resume.html`
- [resume.en.yaml](./resume.en.yaml) — English resume source → builds `dist/resume-en.pdf` and `dist/resume-en.html`
- [index.html](./index.html) — Landing page copied into `dist/index.html`
- [.github/workflows/deploy.yml](./.github/workflows/deploy.yml) — Builds on push/PR and deploys `dist/` to GitHub Pages

Generated files in `dist/` and `build/` are gitignored—only source YAML and config are tracked in git.

## Quick Start

```bash
# Install dependencies (Python >= 3.12 via uv)
make sync

# Build both Chinese and English PDF + HTML into dist/
make build

# Live-rebuild on save while editing
make watch-zh
make watch-en

# Open generated PDFs in Preview (macOS)
make open
```

## GitHub Pages Setup

In your repository on GitHub, go to **Settings → Pages → Build and deployment → Source** and select **GitHub Actions**. Every push to `master` will automatically render fresh PDFs & HTML and deploy them to <https://zhenghe-md.github.io/resume/>.

## Switching Themes

Change `design.theme` in `resume.zh.yaml` or `resume.en.yaml` to any built-in RenderCV theme:
`classic`, `engineeringresumes`, `engineeringclassic`, `sb2nov`, `moderncv`, `harvard`, `ink`, `opal`, `ember`.
