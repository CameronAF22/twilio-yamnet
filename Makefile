# Twilio-YAMNet Development Makefile

.PHONY: help install dev server test lint format clean docker-build docker-run

# Default target
help:
	@echo "Available commands:"
	@echo "  install     - Install dependencies"
	@echo "  dev         - Start development server with hot reload"
	@echo "  server      - Start production server"
	@echo "  test        - Run tests"
	@echo "  lint        - Run linting"
	@echo "  format      - Format code with black"
	@echo "  clean       - Clean up cache files"
	@echo "  docker-build- Build Docker image"
	@echo "  docker-run  - Run with Docker"

# Install dependencies
install:
	pip install -r requirements.txt

# Start development server
dev:
	python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Start production server
server:
	python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# Run tests
test:
	pytest tests/ -v

# Run tests with coverage
test-cov:
	pytest tests/ -v --cov=app --cov-report=html

# Run linting
lint:
	flake8 app/ tests/
	mypy app/

# Format code
format:
	black app/ tests/

# Clean cache files
clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.pyd" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".coverage" -delete

# Build Docker image
docker-build:
	docker build -t twilio-yamnet .

# Run with Docker
docker-run:
	docker run -p 8000:8000 twilio-yamnet

# Setup pre-commit hooks
setup-hooks:
	pre-commit install

# Run pre-commit on all files
pre-commit-all:
	pre-commit run --all-files

# Create new migration (for future database features)
# migrate-create:
# 	alembic revision --autogenerate -m "$(msg)"

# Run database migrations (for future database features)
# migrate:
# 	alembic upgrade head
