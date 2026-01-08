.PHONY: dev test lint

dev:
	docker-compose up --build

test:
	pip install -e backend
	cd backend && python -m pytest
	cd frontend && npm install
	cd frontend && npx playwright install --with-deps
	cd frontend && npm test

lint:
	cd backend && ruff check .
	cd backend && black --check .
	cd backend && mypy app
