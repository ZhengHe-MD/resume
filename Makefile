.PHONY: build zh en site watch-zh watch-en open clean sync

sync:
	uv sync

build: zh en site

zh:
	uv run rendercv render resume.zh.yaml

en:
	uv run rendercv render resume.en.yaml

site:
	mkdir -p dist
	cp index.html dist/index.html

watch-zh:
	uv run rendercv render resume.zh.yaml --watch

watch-en:
	uv run rendercv render resume.en.yaml --watch

open:
	open dist/resume.pdf dist/resume-en.pdf

clean:
	rm -rf build dist
