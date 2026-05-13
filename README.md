# Search Relevance Evaluation Pipeline

**AWS-style data pipeline for search quality measurement** — simulates search queries, collects LLM-generated results, computes relevance metrics (recall@k, precision@k, NDCG), and stores everything for querying via Athena/Trino.

Built to demonstrate skills required for **Data Backend / Search Quality** roles: S3, Glue/Athena patterns, Python data pipelines, REST APIs, and feedback-loop design.

## Why this project

- Closes the gap between general backend engineering and **search relevance/recall** evaluation
- Shows hands-on familiarity with **AWS data services** (S3, Glue, Athena) using localstack/Trino
- Demonstrates **production-ready patterns**: JSON line logging, partitioning, idempotent processing, metrics computation

## Tech Stack

| Component | Technology |
|-----------|------------|
| Object storage | S3 (via localstack or real AWS) |
| Query engine | Trino (Athena-compatible SQL) |
| Compute | Python + Pandas |
| Orchestration | Shell scripts + Makefile |
| API | FastAPI (REST) |
| Container | Docker Compose |

## Quick Start

```bash
# Clone and enter repo
git clone https://github.com/franclin/search-relevance-pipeline.git
cd search-relevance-pipeline

# Start localstack (S3) + Trino (Athena replacement)
docker-compose up -d

# Install Python dependencies
pip install -r requirements.txt

# Generate mock search data and upload to S3
python scripts/generate_queries.py
python scripts/upload_to_s3.py

# Run relevance evaluation (computes recall/precision/NDCG)
python scripts/run_relevance_eval.py

# Query metrics with Trino (Athena style)
python scripts/query_metrics.py