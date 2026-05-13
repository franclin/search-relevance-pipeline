#!/usr/bin/env python3
"""Query metrics using Trino (Athena-compatible SQL)."""

import os
import pandas as pd
from trino.dbapi import connect
from trino.auth import BasicAuthentication

# Trino connection (acts like Athena)
conn = connect(
    host='localhost',
    port=8080,
    user='test',
    catalog='memory',
    schema='default'
)

# Load metrics from local JSON (in real setup, this would be in S3)
metrics_file = "data/metrics_search_logs_*.jsonl"
import glob
import json

files = glob.glob("data/metrics_*.jsonl")
if not files:
    print("❌ No metrics files found. Run run_relevance_eval.py first.")
    exit()

# Load into pandas for demo (in production, query via Trino/Athena)
records = []
for f in files:
    with open(f, 'r') as file:
        for line in file:
            records.append(json.loads(line))

df = pd.DataFrame(records)

# Simulate Athena SQL query
print("\n" + "="*60)
print("ATHENA-STYLE QUERY: Avg metrics by date")
print("="*60)

sql_result = df.groupby('date').agg({
    'precision@5': 'mean',
    'recall@10': 'mean',
    'ndcg@10': 'mean'
}).round(3).reset_index()

print(sql_result.to_string(index=False))

print("\n" + "="*60)
print("QUERY: Top 10 worst performing queries (lowest recall@10)")
print("="*60)
print(df.nsmallest(10, 'recall@10')[['query_text', 'recall@10', 'ndcg@10']].to_string(index=False))