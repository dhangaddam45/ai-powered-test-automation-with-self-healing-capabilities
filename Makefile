# Makefile for AI Test Automation

.PHONY: help install venv test lint format clean docs serve-docs

help:
	@echo "AI Test Automation - Available Commands"
	@echo "========================================"
	@echo "make install      - Install dependencies"
	@echo "make venv         - Create virtual environment"
	@echo "make test         - Run all tests"
	@echo "make test-unit    - Run unit tests only"
	@echo "make test-cov     - Run tests with coverage"
	@echo "make lint         - Run code linting"
	@echo "make format       - Format code with black"
	@echo "make clean        - Clean build artifacts"
	@echo "make docker-build - Build Docker image"
	@echo "make docker-test  - Run tests in Docker"

venv:
	python -m venv venv
	@echo "Virtual environment created. Activate with: source venv/bin/activate"

install:
	pip install -r requirements.txt

test:
	pytest tests/ -v

test-unit:
	pytest tests/ -v -m unit

test-cov:
	pytest tests/ --cov=src --cov-report=html --cov-report=term
	@echo "Coverage report generated in htmlcov/index.html"

lint:
	flake8 src/ tests/ --max-line-length=100
	pylint src/

format:
	black src/ tests/ --line-length=100

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache .coverage htmlcov dist build *.egg-info

docker-build:
	docker build -t ai-test-automation:latest .

docker-test:
	docker run --rm ai-test-automation:latest pytest tests/ -v

docs:
	@echo "Building documentation..."
	@echo "Documentation is in docs/ directory"

.DEFAULT_GOAL := help
