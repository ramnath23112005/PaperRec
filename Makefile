.PHONY: help install backend frontend seed train evaluate test docker-up docker-down

help:
	@echo "PaperRec - Research Paper Recommendation System"
	@echo ""
	@echo "Usage:"
	@echo "  make install       Install all dependencies"
	@echo "  make backend       Run backend server"
	@echo "  make frontend      Run frontend dev server"
	@echo "  make seed          Seed database with sample data"
	@echo "  make train         Generate embeddings and train FAISS"
	@echo "  make evaluate      Evaluate recommendation performance"
	@echo "  make test          Run all tests"
	@echo "  make docker-up     Start all services with Docker Compose"
	@echo "  make docker-down   Stop all services"

install:
	cd backend && pip install -r requirements.txt
	cd frontend && npm install

backend:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend:
	cd frontend && npm run dev

seed:
	cd backend && python -m scripts.seed_data

train:
	cd backend && python -m scripts.train_embeddings

evaluate:
	cd backend && python -m scripts.evaluate

test:
	cd backend && python -m pytest tests/ -v --cov=app
	cd frontend && npm run build

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down
