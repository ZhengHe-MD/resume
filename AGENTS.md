# Resume Repository Guidelines

## Sources & Parity

- Edit only `resume.zh.yaml` and `resume.en.yaml` for content; `dist/` and `build/` are generated artifacts derived from those YAMLs via `scripts/build_site.py`.
- Keep work dates, seniority titles, scale metrics, and links consistent across `resume.zh.yaml` and `resume.en.yaml` on every content update.

## Writing & Factual Integrity

- Ground every employer, date, title, metric, and publication in user input or repo history; ask the user when specifics are missing.
- Write `resume.en.yaml` in implied first-person ("Architected…", "Led…") with concrete scale and outcomes.
- Name canonical technologies explicitly in both Experience bullets and Skills so semantic and keyword screeners match identically.
- Keep all PDF text visible and faithful to rendered content; reserve formatting strictly for legibility and layout.

## PDF & Font Invariants

- Keep `design.typography.alignment: left`, `entries.short_second_row: false`, `show_icons: false`, and `display_urls_instead_of_usernames: true` so `pdftotext` extracts clean reading order, full URLs, zero soft-hyphen splits, and zero PUA icon glyphs.
- Use `Noto Sans CJK SC` in `resume.zh.yaml` so local macOS (`font-noto-sans-cjk-sc`) and Ubuntu CI (`fonts-noto-cjk`) render identical typography.

## Verification Gate

Before finishing any edit to YAML, `index.html`, or `scripts/build_site.py`:

1. Run `make build && make check` and confirm all checks pass (PDF text streams, JSON-LD, JSON Resume, `llms.txt`, HTML titles, Markdown links).
2. Visually inspect every rendered page in `build/*.png` for page breaks, wrapping, and CJK glyph weight.

## Reference Pointers

- **AI-era resume & endpoint design** — read [`docs/ai-era-resume-research.md`](docs/ai-era-resume-research.md) when tailoring bullets for AI screeners/ATS, adding external identity links (`sameAs`, LinkedIn, ORCID, GitHub), or modifying machine-readable outputs (`llms.txt`, `resume.json`, Schema.org JSON-LD, `sitemap.xml`, root `robots.txt`).
