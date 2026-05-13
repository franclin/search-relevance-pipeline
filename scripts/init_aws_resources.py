#!/usr/bin/env python3
"""Initialize AWS resources (S3 buckets, Glue database) for the pipeline."""

import os
import boto3
import json
from pathlib import Path

# Configuration
BUCKETS = [
    "search-relevance-bucket",
    "search-metrics-bucket"
]

def get_s3_client():
    """Return S3 client (localstack or real AWS)."""
    use_localstack = os.getenv("USE_LOCALSTACK", "true").lower() == "true"
    if use_localstack:
        return boto3.client(
            's3',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )
    else:
        return boto3.client('s3')

def get_glue_client():
    """Return Glue client (localstack or real AWS)."""
    use_localstack = os.getenv("USE_LOCALSTACK", "true").lower() == "true"
    if use_localstack:
        return boto3.client(
            'glue',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )
    else:
        return boto3.client('glue')

def create_buckets():
    """Create S3 buckets if they don't exist."""
    s3 = get_s3_client()
    for bucket in BUCKETS:
        try:
            s3.head_bucket(Bucket=bucket)
            print(f"✅ Bucket {bucket} already exists")
        except:
            if os.getenv("USE_LOCALSTACK", "true").lower() == "true":
                s3.create_bucket(Bucket=bucket)
            else:
                s3.create_bucket(
                    Bucket=bucket,
                    CreateBucketConfiguration={'LocationConstraint': 'us-east-1'}
                )
            print(f"✅ Created bucket {bucket}")

def create_glue_database():
    """Create Glue database for search metrics."""
    glue = get_glue_client()
    db_name = "search_quality_db"
    try:
        glue.get_database(Name=db_name)
        print(f"✅ Glue database {db_name} already exists")
    except:
        glue.create_database(
            DatabaseInput={
                'Name': db_name,
                'Description': 'Search relevance metrics database'
            }
        )
        print(f"✅ Created Glue database {db_name}")

def create_glue_table():
    """Create Glue table for metrics (partitioned by date)."""
    glue = get_glue_client()
    db_name = "search_quality_db"
    table_name = "search_metrics"
    
    try:
        glue.get_table(DatabaseName=db_name, Name=table_name)
        print(f"✅ Glue table {table_name} already exists")
    except:
        glue.create_table(
            DatabaseName=db_name,
            TableInput={
                'Name': table_name,
                'Description': 'Search relevance metrics partitioned by date',
                'StorageDescriptor': {
                    'Columns': [
                        {'Name': 'query_id', 'Type': 'string'},
                        {'Name': 'query_text', 'Type': 'string'},
                        {'Name': 'timestamp', 'Type': 'timestamp'},
                        {'Name': 'precision@3', 'Type': 'double'},
                        {'Name': 'precision@5', 'Type': 'double'},
                        {'Name': 'recall@10', 'Type': 'double'},
                        {'Name': 'ndcg@5', 'Type': 'double'},
                        {'Name': 'ndcg@10', 'Type': 'double'},
                    ],
                    'Location': 's3://search-metrics-bucket/',
                    'InputFormat': 'org.apache.hadoop.mapred.TextInputFormat',
                    'OutputFormat': 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat',
                    'SerdeInfo': {
                        'SerializationLibrary': 'org.openx.data.jsonserde.JsonSerDe'
                    }
                },
                'PartitionKeys': [
                    {'Name': 'date', 'Type': 'string'}
                ],
                'TableType': 'EXTERNAL_TABLE'
            }
        )
        print(f"✅ Created Glue table {table_name}")

if __name__ == "__main__":
    print("="*60)
    print("Initializing AWS resources (S3 + Glue)")
    print("="*60)
    create_buckets()
    create_glue_database()
    create_glue_table()
    print("\n✅ Initialization complete")