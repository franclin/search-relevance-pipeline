.PHONY: setup up down generate upload evaluate test clean

setup:
	pip install -r requirements.txt

up:
	docker-compose up -d

down:
	docker-compose down

generate:
	python scripts/generate_queries.py

upload:
	python scripts/upload_to_s3.py

evaluate:
	python scripts/run_relevance_eval.py

query:
	python scripts/query_metrics.py

test:
	pytest tests/ -v

run-all: up generate upload evaluate query
	@echo "✅ Pipeline complete"

clean:
	rm -f data/*.jsonl
	docker-compose down -v