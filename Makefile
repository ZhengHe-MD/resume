.PHONY: build zh en site check edit watch-zh watch-en open clean sync

sync:
	uv sync

build: zh en site

zh:
	uv run rendercv render resume.zh.yaml

en:
	uv run rendercv render resume.en.yaml

site:
	uv run python scripts/build_site.py

check:
	uv run python scripts/build_site.py --check

edit:
	uv run python scripts/editor.py

watch-zh:
	uv run rendercv render resume.zh.yaml --watch

watch-en:
	uv run rendercv render resume.en.yaml --watch

open:
	open dist/resume.pdf dist/resume-en.pdf

clean:
	rm -rf build dist
