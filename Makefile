.PHONY: up down build logs ps config fetch-content clean

up: ## Start the stack
	docker compose up -d

down: ## Stop the stack
	docker compose down

build: ## Build local images
	docker compose build

logs: ## Tail logs
	docker compose logs -f

ps: ## Show service status
	docker compose ps

config: ## Validate/preview the compose config
	docker compose config

fetch-content: ## Download public-domain reference documents
	./scripts/fetch-content.sh

clean: ## Stop the stack and remove containers (data/ volumes are kept)
	docker compose down --remove-orphans