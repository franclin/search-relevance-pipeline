#!/usr/bin/env python3
"""Upload generated search logs to S3 (localstack or real AWS)."""

import os
import boto3
from pathlib import Path

# S3 configuration
BUCKET_NAME = "search-relevance-bucket"
S3_PREFIX = "search_logs/date="

# Use localstack if no real AWS credentials
USE_LOCALSTACK = os.getenv("USE_LOCALSTACK", "true").lower() == "true"

def get_s3_client():
    if USE_LOCALSTACK:
        return boto3.client(
            's3',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )
    else:
        return boto3.client('s3')

def create_bucket_if_not_exists():
    client = get_s3_client()
    try:
        client.head_bucket(Bucket=BUCKET_NAME)
        print(f"✅ Bucket {BUCKET_NAME} already exists")
    except:
        if USE_LOCALSTACK:
            client.create_bucket(Bucket=BUCKET_NAME)
            print(f"✅ Created bucket {BUCKET_NAME} in localstack")
        else:
            client.create_bucket(
                Bucket=BUCKET_NAME,
                CreateBucketConfiguration={'LocationConstraint': 'us-east-1'}
            )
            print(f"✅ Created bucket {BUCKET_NAME} in AWS")

def upload_logs():
    client = get_s3_client()
    create_bucket_if_not_exists()
    
    data_dir = Path(__file__).parent.parent / "data"
    for file_path in data_dir.glob("search_logs_*.jsonl"):
        # Extract date from file or use today
        date_str = file_path.stem.split('_')[-1][:8]
        s3_key = f"{S3_PREFIX}{date_str}/{file_path.name}"
        
        client.upload_file(str(file_path), BUCKET_NAME, s3_key)
        print(f"✅ Uploaded {file_path.name} -> s3://{BUCKET_NAME}/{s3_key}")

if __name__ == "__main__":
    upload_logs()