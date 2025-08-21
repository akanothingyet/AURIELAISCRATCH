# Makefile for AurielAI - Elite AI-Powered Video Editing Service
# Boutique MLOps for 50+ AI Services

.PHONY: help setup dev test deploy clean build lint format security backup restore

# Variables
PYTHON := python3
PIP := $(PYTHON) -m pip
DOCKER := docker
DOCKER_COMPOSE := docker-compose
DVC := dvc
PROJECT_NAME := aurielai
ENV_FILE := .env

# Color output
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[1;33m
NC := \033[0m # No Color

# Default target
help: ## Show this help message
	@echo "$(GREEN)AurielAI Development Commands$(NC)"
	@echo "================================"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'

# Setup Commands
setup: ## Initial project setup
	@echo "$(GREEN)Setting up AurielAI development environment...$(NC)"
	# TODO: Implementation
	@echo "Setup complete!"

install-deps: ## Install all dependencies
	@echo "$(GREEN)Installing Python dependencies...$(NC)"
	$(PIP) install -r requirements.txt
	$(PIP) install -r requirements-dev.txt
	@echo "$(GREEN)Installing pre-commit hooks...$(NC)"
	pre-commit install
	@echo "Dependencies installed!"

init-supabase: ## Initialize Supabase
	@echo "$(GREEN)Initializing Supabase...$(NC)"
	npx supabase init
	npx supabase start

init-dvc: ## Initialize DVC
	@echo "$(GREEN)Initializing DVC...$(NC)"
	$(DVC) init
	$(DVC) remote add -d s3-storage s3://aurielai-data/dvc-storage

# Development Commands
dev: ## Start development environment
	@echo "$(GREEN)Starting development environment...$(NC)"
	$(DOCKER_COMPOSE) -f docker-compose.yml -f docker-compose.dev.yml up -d
	@echo "Development environment running at http://localhost:8000"

dev-stop: ## Stop development environment
	@echo "$(YELLOW)Stopping development environment...$(NC)"
	$(DOCKER_COMPOSE) -f docker-compose.yml -f docker-compose.dev.yml down

dev-logs: ## Show development logs
	$(DOCKER_COMPOSE) -f docker-compose.yml -f docker-compose.dev.yml logs -f

dev-shell: ## Open shell in orchestrator container
	$(DOCKER_COMPOSE) -f docker-compose.yml -f docker-compose.dev.yml exec orchestrator bash

# Testing Commands
test: ## Run all tests
	@echo "$(GREEN)Running all tests...$(NC)"
	pytest tests/ -v --cov=services --cov-report=html

test-unit: ## Run unit tests only
	@echo "$(GREEN)Running unit tests...$(NC)"
	pytest tests/unit/ -v

test-integration: ## Run integration tests
	@echo "$(GREEN)Running integration tests...$(NC)"
	pytest tests/integration/ -v

test-ai: ## Test specific AI service (usage: make test-ai SERVICE=scene_detector)
	@echo "$(GREEN)Testing AI service: $(SERVICE)...$(NC)"
	pytest services/ai_$(SERVICE)/tests/ -v

test-smoke: ## Run smoke tests
	@echo "$(GREEN)Running smoke tests...$(NC)"
	pytest tests/smoke/ -v --tb=short

# Code Quality Commands
lint: ## Run linters
	@echo "$(GREEN)Running linters...$(NC)"
	flake8 services/ --max-line-length=120
	mypy services/ --ignore-missing-imports
	pylint services/

format: ## Format code with black
	@echo "$(GREEN)Formatting code...$(NC)"
	black services/
	isort services/

security: ## Run security checks
	@echo "$(GREEN)Running security checks...$(NC)"
	bandit -r services/
	safety check
	trivy fs .

pre-commit: ## Run pre-commit hooks
	pre-commit run --all-files

# Build Commands
build: ## Build all Docker images
	@echo "$(GREEN)Building Docker images...$(NC)"
	$(DOCKER_COMPOSE) build

build-service: ## Build specific service (usage: make build-service SERVICE=orchestrator)
	@echo "$(GREEN)Building $(SERVICE)...$(NC)"
	$(DOCKER) build -t $(PROJECT_NAME)/$(SERVICE):latest services/$(SERVICE)

build-ai: ## Build all AI service images
	@echo "$(GREEN)Building AI service images...$(NC)"
	@for service in services/ai_*; do \
		service_name=$$(basename $$service); \
		echo "Building $$service_name..."; \
		$(DOCKER) build -t $(PROJECT_NAME)/$$service_name:latest $$service; \
	done

# Deployment Commands
deploy-staging: ## Deploy to staging environment
	@echo "$(GREEN)Deploying to staging...$(NC)"
	./scripts/deploy_staging.sh

deploy-production: ## Deploy to production (requires confirmation)
	@echo "$(RED)⚠️  Production deployment - Are you sure? [y/N]$(NC)"
	@read -r REPLY; \
	if [ "$$REPLY" = "y" ]; then \
		echo "$(GREEN)Deploying to production...$(NC)"; \
		./scripts/deploy_production.sh; \
	else \
		echo "$(YELLOW)Deployment cancelled$(NC)"; \
	fi

rollback: ## Rollback last deployment
	@echo "$(YELLOW)Rolling back deployment...$(NC)"
	./scripts/rollback.sh

# Data Management Commands
data-pull: ## Pull data from DVC remote
	@echo "$(GREEN)Pulling data from remote...$(NC)"
	$(DVC) pull

data-push: ## Push data to DVC remote
	@echo "$(GREEN)Pushing data to remote...$(NC)"
	$(DVC) push

data-status: ## Check DVC status
	$(DVC) status

pipeline-run: ## Run DVC pipeline
	@echo "$(GREEN)Running DVC pipeline...$(NC)"
	$(DVC) repro

pipeline-dag: ## Show pipeline DAG
	$(DVC) dag

# Model Management Commands
train-model: ## Train specific model (usage: make train-model MODEL=scene_detector)
	@echo "$(GREEN)Training $(MODEL)...$(NC)"
	$(PYTHON) services/ai_$(MODEL)/train.py

evaluate-models: ## Evaluate all models
	@echo "$(GREEN)Evaluating models...$(NC)"
	$(PYTHON) scripts/evaluate_models.py

export-models: ## Export models for deployment
	@echo "$(GREEN)Exporting models...$(NC)"
	$(PYTHON) scripts/export_models.py

# Database Commands
db-migrate: ## Run database migrations
	@echo "$(GREEN)Running database migrations...$(NC)"
	npx supabase db push

db-reset: ## Reset database (WARNING: destroys data)
	@echo "$(RED)⚠️  This will reset the database. Are you sure? [y/N]$(NC)"
	@read -r REPLY; \
	if [ "$$REPLY" = "y" ]; then \
		npx supabase db reset; \
	fi

db-backup: ## Backup database
	@echo "$(GREEN)Backing up database...$(NC)"
	./scripts/backup.sh database

# Monitoring Commands
logs: ## Show all service logs
	$(DOCKER_COMPOSE) logs -f

logs-service: ## Show specific service logs (usage: make logs-service SERVICE=orchestrator)
	$(DOCKER_COMPOSE) logs -f $(SERVICE)

metrics: ## Show service metrics
	@echo "$(GREEN)Service metrics:$(NC)"
	$(DOCKER) stats --no-stream

health: ## Check service health
	@echo "$(GREEN)Checking service health...$(NC)"
	./scripts/health_check.sh

# Backup & Recovery Commands
backup: ## Backup all data and configurations
	@echo "$(GREEN)Starting backup...$(NC)"
	./infrastructure/backup/backup.sh

restore: ## Restore from backup (usage: make restore BACKUP_ID=20240101_120000)
	@echo "$(YELLOW)Restoring from backup $(BACKUP_ID)...$(NC)"
	./infrastructure/backup/restore.sh $(BACKUP_ID)

backup-list: ## List available backups
	@echo "$(GREEN)Available backups:$(NC)"
	ls -la /backups/

# Cleanup Commands
clean: ## Clean up temporary files and caches
	@echo "$(YELLOW)Cleaning up...$(NC)"
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name ".pytest_cache" -delete
	rm -rf .coverage htmlcov/
	rm -rf .mypy_cache/

clean-docker: ## Clean up Docker resources
	@echo "$(YELLOW)Cleaning Docker resources...$(NC)"
	$(DOCKER) system prune -af --volumes

clean-data: ## Clean up DVC cache
	@echo "$(YELLOW)Cleaning DVC cache...$(NC)"
	$(DVC) gc -w

# Utility Commands
env-check: ## Check environment variables
	@echo "$(GREEN)Checking environment variables...$(NC)"
	@if [ -f $(ENV_FILE) ]; then \
		echo "✓ .env file exists"; \
		grep -E "^[A-Z_]+=" $(ENV_FILE) | cut -d= -f1 | sort; \
	else \
		echo "✗ .env file not found!"; \
		exit 1; \
	fi

version: ## Show version information
	@echo "$(GREEN)AurielAI Version Information$(NC)"
	@echo "Project: $(PROJECT_NAME)"
	@echo "Python: $$($(PYTHON) --version)"
	@echo "Docker: $$($(DOCKER) --version)"
	@echo "Docker Compose: $$($(DOCKER_COMPOSE) --version)"
	@echo "DVC: $$($(DVC) --version)"

docs: ## Generate documentation
	@echo "$(GREEN)Generating documentation...$(NC)"
	$(PYTHON) scripts/generate_docs.py

# Quick Commands (Aliases)
up: dev ## Alias for 'make dev'
down: dev-stop ## Alias for 'make dev-stop'
ps: ## Show running services
	$(DOCKER_COMPOSE) ps

# CI/CD Commands
ci-local: ## Run CI pipeline locally
	@echo "$(GREEN)Running CI pipeline locally...$(NC)"
	act -j test-core-services

release: ## Create a new release
	@echo "$(GREEN)Creating new release...$(NC)"
	./scripts/create_release.sh

# Special Targets
.PHONY: all
all: setup install-deps build test ## Run full setup and test

.PHONY: daily
daily: data-pull test health ## Daily maintenance tasks

.PHONY: validate
validate: lint security test ## Validate code before commit