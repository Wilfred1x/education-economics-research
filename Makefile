.PHONY: all clean v3 v4 verify figures manuscript lint test build ci

PYTHON ?= python3

all: lint test build

v3:
	$(PYTHON) scripts/09_replicate_weights_and_ne.py

v4:
	$(PYTHON) scripts/04_econometric_models.py

verify:
	$(PYTHON) scripts/verify_independent.py

figures:
	$(PYTHON) scripts/06_generate_figures.py

manuscript:
	$(PYTHON) scripts/07_build_full_manuscript.py

lint:
	ruff check scripts tests

test:
	pytest

build:
	cd web-react && npm install && npm run build

ci: lint test build

clean:
	rm -rf data/processed/v3/*.csv paper/figures/v3_*.png
