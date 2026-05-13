#!/usr/bin/env python3
"""Upload computed metrics to S3 for Athena querying."""

import os
import boto3
from pathlib import Path
from datetime import datetime

BUCKET_NAME = "search-metrics-bucket"

def get_s3_client():
    use_localstack = os.getenv("USE_LOCALSTACK", "true").lower() == "true"
    if use_localstack:
        return boto3.client(
            's3',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )
    return boto3.client('s3')

def upload_metrics():
    client = get_s3_client()
    data_dir = Path(__file__).parent.parent / "data"
    
    for metrics_file in data_dir.glob("metrics_*.jsonl"):
        # Extract date from file or use today
        date_str = datetime.now().strftime("%Y-%m-%d")
        s3_key = f"date={date_str}/{metrics_file.name}"
        
        client.upload_file(str(metrics_file), BUCKET_NAME, s3_key)
        print(f"✅ Uploaded {metrics_file.name} -> s3://{BUCKET_NAME}/{s3_key}")

if __name__ == "__main__":
    upload_metrics()