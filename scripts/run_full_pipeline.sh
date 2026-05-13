#!/bin/bash
# Complete pipeline orchestration script

set -e  # exit on error

echo "=========================================="
echo "Search Relevance Pipeline - Full Run"
echo "=========================================="

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Step 1: Start services
echo "1. Starting Docker services..."
docker-compose up -d
sleep 5

# Step 2: Initialize AWS resources
echo "2. Initializing S3 buckets and Glue..."
python scripts/init_aws_resources.py

# Step 3: Generate mock data
echo "3. Generating search logs..."
python scripts/generate_queries.py

# Step 4: Upload to S3
echo "4. Uploading to S3..."
python scripts/upload_to_s3.py

# Step 5: Run relevance evaluation
echo "5. Computing relevance metrics..."
python scripts/run_relevance_eval.py

# Step 6: Upload metrics to S3
echo "6. Uploading metrics to S3..."
python scripts/upload_metrics_to_s3.py

# Step 7: Run analytics queries
echo "7. Running Athena-style queries..."
python scripts/query_metrics.py

echo ""
echo "=========================================="
echo "✅ Pipeline complete!"
echo "Metrics available in: data/metrics_*.jsonl"
echo "=========================================="