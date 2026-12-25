.PHONY: all clean v3 verify figures test manuscript

PYTHON ?= python3

all: v3 verify figures test manuscript

v3:
	$(PYTHON) scripts/09_replicate_weights_and_ne.py

verify:
	$(PYTHON) scripts/verify_independent.py

figures:
	$(PYTHON) scripts/10_generate_v3_figures.py

test:
	$(PYTHON) scripts/test_pipeline.py

manuscript:
	$(PYTHON) scripts/11_build_v3_manuscript.py

clean:
	rm -rf data/processed/v3/*.csv paper/figures/v3_*.png
