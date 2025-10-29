# Makefile for Ethos Agent

# Variables
PYTHON := python3
PIP := pip3
VENV := venv
VENV_BIN := $(VENV)/bin
PYTHON_VENV := $(VENV_BIN)/python
PIP_VENV := $(VENV_BIN)/pip

# Default target
.PHONY: help
help:
	@echo "Ethos Agent Makefile"
	@echo "Usage:"
	@echo "  make setup     - Set up the virtual environment and install dependencies"
	@echo "  make run-all   - Run all agents"
	@echo "  make run-public - Run the public bridge"
	@echo "  make test      - Run smoke test"
	@echo "  make format    - Format code with black"
	@echo "  make lint      - Lint code with ruff"
	@echo "  make clean     - Clean up generated files"
	@echo "  make docker    - Build Docker image"
	@echo "  make docker-run - Run with Docker Compose"

# Set up virtual environment and install dependencies
.PHONY: setup
setup:
	$(PYTHON) -m venv $(VENV)
	$(PIP_VENV) install --upgrade pip
	$(PIP_VENV) install -r requirements.txt
	@echo "Virtual environment created and dependencies installed."

# Run all agents
.PHONY: run-all
run-all:
	$(PYTHON_VENV) src/run_all.py

# Run public bridge
.PHONY: run-public
run-public:
	$(PYTHON_VENV) src/run_public.py --mode standalone

# Run smoke test
.PHONY: test
test:
	$(PYTHON_VENV) src/smoke_test.py

# Format code with black
.PHONY: format
format:
	$(PYTHON_VENV) -m black src tests

# Lint code with ruff
.PHONY: lint
lint:
	$(PYTHON_VENV) -m ruff check src tests

# Clean up generated files
.PHONY: clean
clean:
	rm -rf $(VENV)
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .pytest_cache
	rm -rf .ruff_cache

# Build Docker image
.PHONY: docker
docker:
	docker build -t ethos-agent .

# Run with Docker Compose
.PHONY: docker-run
docker-run:
	docker-compose up

# Run Docker Compose in detached mode
.PHONY: docker-run-detached
docker-run-detached:
	docker-compose up -d

# Stop Docker Compose
.PHONY: docker-stop
docker-stop:
	docker-compose down