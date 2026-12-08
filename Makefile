.PHONY: dev dev-api dev-web test build
dev:
	@echo "Run 'make dev-api' and 'make dev-web' in separate terminals"
dev-api:
	cd backend && .venv/Scripts/python -m uvicorn app.main:app --reload --port 8000
dev-web:
	cd frontend && npm run dev
test:
	cd backend && pytest -q
	cd frontend && npm test
build:
	cd frontend && npm run build

