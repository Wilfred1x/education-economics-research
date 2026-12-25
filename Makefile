.PHONY: all clean v3 v4 verify figures manuscript publications test lint build ci reproduce

PYTHON ?= python3

# Default target: validates committed saved outputs (lint + 16/16 pytest + Vite build).
# Does NOT regenerate models from raw Census PUMS microdata (omitted from git due to size).
all: ci

# Validate committed outputs, run ruff lint, run pytest suite, and build React site.
ci: lint test build

# Print exact raw-data prerequisites omitted from git (size limits) for full microdata reproduction.
acquire:
	@echo "Raw Census ACS 1-Year PUMS files required for full regeneration (omitted from git due to size):"
	@echo "  data/raw/pums_v3/psam_p25_2024_with_reps.csv.gz   (MA 2024, incl. PWGTP1-PWGTP80)"
	@echo "  data/raw/pums_v3/psam_p09_2024_ne_core.csv.gz     (CT 2024)"
	@echo "  data/raw/pums_v3/psam_p23_2024_ne_core.csv.gz     (ME 2024)"
	@echo "  data/raw/pums_v3/psam_p33_2024_ne_core.csv.gz     (NH 2024)"
	@echo "  data/raw/pums_v3/psam_p44_2024_ne_core.csv.gz     (RI 2024)"
	@echo "  data/raw/pums_v3/psam_p50_2024_ne_core.csv.gz     (VT 2024)"
	@echo "  data/processed/ma_pums_clean_all_years.csv.gz     (MA 2019, 2021-2024 pooled clean file)"
	@echo "Note: FRED/BEA state series (fred_51_states_econ_2024.csv, fred_bea_rpp_51_states.csv)"
	@echo "and College Scorecard snapshot (ma_college_scorecard_debt_v4.json) are committed in data/raw/v4/."
	@echo "Source for PUMS CSVs: https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/"
	@echo "Download and preparation steps: docs/reproducibility.md"
	@echo "MA waves also required for scripts 02-04:"
	@echo "  data/raw/pums_ma/psam_p25_{2019,2021,2022,2023,2024}_selected.csv.gz"

# Full end-to-end regeneration from raw local microdata (requires files listed in 'make acquire').
reproduce: v3 v4 verify figures test

v3:
	$(PYTHON) scripts/09_replicate_weights_and_ne.py

v4:
	$(PYTHON) scripts/12_build_v4_pipeline.py

verify:
	$(PYTHON) scripts/verify_independent.py

figures:
	$(PYTHON) scripts/10_generate_v3_figures.py
	$(PYTHON) scripts/13_generate_v4_figures_and_pdfs.py

manuscript:
	$(PYTHON) scripts/11_build_v3_manuscript.py

publications:
	$(PYTHON) scripts/14_build_academic_publications.py

lint:
	ruff check scripts tests

test:
	pytest

build:
	cd web-react && npm install && npm run build

clean:
	rm -rf web-react/dist
