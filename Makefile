.PHONY: help install dev docker logs clean test lint format

help:
	@echo "Multimodal AI System - Available Commands:"
	@echo "  make install          - Install dependencies"
	@echo "  make dev              - Run development servers (requires tmux)"
	@echo "  make docker-up        - Start Docker Compose services"
	@echo "  make docker-down      - Stop Docker Compose services"
	@echo "  make docker-logs      - View Docker logs"
	@echo "  make test             - Run tests"
	@echo "  make lint             - Run linters"
	@echo "  make format           - Format code"
	@echo "  make clean            - Clean up temp files"
	@echo "  make db-init          - Initialize database"
	@echo "  make db-migrate       - Run migrations"

install:
	pip install -r backend/requirements.txt

dev:
	@echo "Starting development environment..."
	@echo "Note: This requires tmux. Run services manually if not available."
	tmux new-session -d -s postgres "docker run --name postgres_ai -e POSTGRES_PASSWORD=password -p 5432:5432 postgres:15"
	tmux new-window -t postgres "docker run --name redis_ai -p 6379:6379 redis:7"
	tmux new-window -t postgres "python -m uvicorn app.main:app --reload"
	tmux new-window -t postgres "celery -A app.tasks worker -l info -Q text_to_image"
	tmux new-window -t postgres "celery -A app.tasks worker -l info -Q image_to_image"
	tmux new-window -t postgres "celery -A app.tasks worker -l info -Q text_to_video"
	tmux new-window -t postgres "celery -A app.tasks worker -l info -Q image_to_text"
	tmux new-window -t postgres "celery -A app.tasks beat -l info"
	@echo "Development environment started"

docker-up:
	docker-compose up -d
	@echo "Services started. API: http://localhost:8000"
	@echo "Flower UI: http://localhost:5555"

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-build:
	docker-compose build

test:
	cd backend && pytest tests/ -v --cov=app

lint:
	flake8 backend/app/ --count --select=E9,F63,F7,F82 --show-source --statistics
	pylint backend/app/

format:
	black backend/app/ backend/tests/
	isort backend/app/ backend/tests/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/

db-init:
	cd backend && python -c "from app.config.database import init_db; init_db()"
	@echo "Database initialized"

db-migrate:
	alembic upgrade head

db-downgrade:
	alembic downgrade -1

run-api:
	cd backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

run-worker-text2img:
	cd backend && celery -A app.tasks worker -l info -Q text_to_image

run-worker-img2img:
	cd backend && celery -A app.tasks worker -l info -Q image_to_image

run-worker-text2video:
	cd backend && celery -A app.tasks worker -l info -Q text_to_video

run-worker-img2text:
	cd backend && celery -A app.tasks worker -l info -Q image_to_text

run-beat:
	cd backend && celery -A app.tasks beat -l info

flower:
	cd backend && flower -A app.tasks --port=5555

shell:
	python

docs:
	@echo "Open http://localhost:8000/docs for interactive API docs"
	@echo "Open http://localhost:8000/redoc for ReDoc API docs"
