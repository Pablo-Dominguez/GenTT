# GenTT — developer entry points
#
# Recipes use a custom prefix ('>') instead of a tab so the file survives editors that
# expand tabs to spaces.
.RECIPEPREFIX = >

PYTHON ?= python3
INSTANCE ?= ETL/agh-fis-spr17.xml
PIP := $(PYTHON) -m pip

.PHONY: help install test describe notebooks-check clean

help: ## show this help
> @grep -hE '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) \
>   | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

install: ## install the dependencies a clean clone needs (numpy, pytest, custom_schedule)
> $(PIP) install --upgrade pip
> $(PIP) install -r requirements.txt
> $(PIP) install ./custom_schedule

test: ## run the pytest suite (no solver licence required)
> $(PYTHON) -m pytest -q

describe: ## describe an ITC2019 instance, e.g. make describe INSTANCE=ETL/agh-fis-spr17.xml
> $(PYTHON) scripts/describe_instance.py $(INSTANCE)

notebooks-check: ## list notebooks and confirm they are valid JSON documents
> $(PYTHON) -c "import json, pathlib; \
>   nbs = sorted(pathlib.Path('.').rglob('*.ipynb')); \
>   [json.loads(p.read_text()) for p in nbs]; \
>   print(f'{len(nbs)} notebooks parsed OK')"

clean: ## remove caches and build artefacts
> rm -rf .pytest_cache .ruff_cache build dist *.egg-info
> find . -type d -name '__pycache__' -prune -exec rm -rf {} +
> find . -type d -name '.ipynb_checkpoints' -prune -exec rm -rf {} +
