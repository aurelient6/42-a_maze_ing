SYSTEM_PYTHON ?= python3
CONFIG ?= config.txt

VENV := VENV
PYTHON := $(VENV)/bin/python3
PIP := $(PYTHON) -m pip

.PHONY: install run debug clean lint lint-strict build test

all: install

$(VENV)/bin/python3:
	$(SYSTEM_PYTHON) -m venv $(VENV)

install: $(VENV)/bin/python3
	$(PIP) install --upgrade pip
	$(PIP) install flake8 mypy build

run: $(VENV)/bin/python3
	$(PYTHON) a_maze_ing.py $(CONFIG)

debug: $(VENV)/bin/python3
	$(PYTHON) -m pdb a_maze_ing.py $(CONFIG)

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .mypy_cache .pytest_cache build

lint:
	$(VENV)/bin/flake8 .
	$(VENV)/bin/mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(VENV)/bin/flake8 .
	$(VENV)/bin/mypy . --strict

build:
	$(PYTHON) -m build
