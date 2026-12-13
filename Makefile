SHELL := /bin/bash
export PYTHONDONTWRITEBYTECODE := 1
export LC_ALL := C.UTF-8
.PHONY: check exact audit pdf sources signatures axioms kernel replay

check: exact audit
	sha256sum --strict --quiet --check SHA256SUMS

exact:
	python3 -W error verify/verify_zero_float.py
	pytest -W error

audit:
	python3 -W error verify/check_package.py

pdf:
	@set -euo pipefail; \
	scratch=$$(mktemp -d); trap 'rm -rf -- "$$scratch"' EXIT; \
	cp paper/main.tex "$$scratch/"; \
	(cd "$$scratch" && for pass in 1 2 3; do \
	pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex > build.txt || { cat build.txt; exit 1; }; done); \
	if grep -E 'Warning|Overfull|Underfull|Missing character|^!|Error:' "$$scratch/main.log"; then exit 1; fi; \
	grep 'Output written on main.pdf (22 pages' "$$scratch/main.log"; \
	cmp "$$scratch/main.pdf" paper/main.pdf; sha256sum paper/main.pdf

sources:
	python3 -W error verify/check_package.py --sources

signatures axioms kernel:
	bash verify/replay_lean.sh $@

replay: sources
	bash verify/replay_lean.sh all
