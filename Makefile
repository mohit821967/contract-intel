.PHONY: up down build run logs shell

up:
	docker compose up --build -d

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f api

shell:
	docker compose exec api /bin/bash

run:
	uvicorn app.main:app --reload
