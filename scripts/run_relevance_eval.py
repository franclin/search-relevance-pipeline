#!/usr/bin/env python3
"""Compute relevance metrics (recall, precision, NDCG) from search logs."""

import json
import math
import pandas as pd
from pathlib import Path
from collections import defaultdict

def precision_at_k(results, k, relevance_threshold=1):
    """Precision@k: fraction of top-k results with relevance >= threshold."""
    top_k = results[:k]
    relevant = sum(1 for r in top_k if r.get("relevance_grade", 0) >= relevance_threshold)
    return relevant / k if k > 0 else 0.0

def recall_at_k(results, k, total_relevant_ideal=None, relevance_threshold=1):
    """Recall@k: fraction of all relevant results found in top-k."""
    if total_relevant_ideal is None:
        total_relevant_ideal = sum(1 for r in results if r.get("relevance_grade", 0) >= relevance_threshold)
    if total_relevant_ideal == 0:
        return 1.0
    top_k = results[:k]
    found = sum(1 for r in top_k if r.get("relevance_grade", 0) >= relevance_threshold)
    return found / total_relevant_ideal

def dcg_at_k(results, k):
    """Discounted Cumulative Gain@k."""
    dcg = 0.0
    for i, result in enumerate(results[:k]):
        gain = result.get("relevance_grade", 0)
        if i == 0:
            dcg += gain
        else:
            dcg += gain / math.log2(i + 1)
    return dcg

def ndcg_at_k(results, k):
    """Normalized DCG@k: DCG / IDCG (ideal DCG)."""
    dcg = dcg_at_k(results, k)
    # Ideal ranking: sort by relevance descending
    ideal_results = sorted(results, key=lambda x: x.get("relevance_grade", 0), reverse=True)
    idcg = dcg_at_k(ideal_results, k)
    return dcg / idcg if idcg > 0 else 0.0

def evaluate_search_logs(input_file, output_file):
    """Process JSON lines file and compute metrics per query."""
    metrics_records = []
    
    with open(input_file, 'r') as f:
        for line in f:
            log = json.loads(line)
            results = log.get("results", [])
            
            # Skip queries with no results
            if not results:
                continue
            
            metrics = {
                "query_id": log["query_id"],
                "query_text": log["query_text"],
                "timestamp": log["timestamp"],
                "date": log["timestamp"][:10],
                "precision@3": precision_at_k(results, 3),
                "precision@5": precision_at_k(results, 5),
                "recall@10": recall_at_k(results, 10),
                "ndcg@5": ndcg_at_k(results, 5),
                "ndcg@10": ndcg_at_k(results, 10),
                "num_results": len(results)
            }
            metrics_records.append(metrics)
    
    # Save metrics to JSON lines (ready for Athena)
    with open(output_file, 'w') as f:
        for record in metrics_records:
            f.write(json.dumps(record) + '\n')
    
    # Print summary
    df = pd.DataFrame(metrics_records)
    print("\n" + "="*60)
    print("RELEVANCE METRICS SUMMARY")
    print("="*60)
    print(f"Total queries evaluated: {len(df)}")
    print(f"Avg precision@3: {df['precision@3'].mean():.3f}")
    print(f"Avg precision@5: {df['precision@5'].mean():.3f}")
    print(f"Avg recall@10: {df['recall@10'].mean():.3f}")
    print(f"Avg NDCG@5: {df['ndcg@5'].mean():.3f}")
    print(f"Avg NDCG@10: {df['ndcg@10'].mean():.3f}")
    
    return output_file

if __name__ == "__main__":
    data_dir = Path(__file__).parent.parent / "data"
    input_files = list(data_dir.glob("search_logs_*.jsonl"))
    
    if not input_files:
        print("❌ No search log files found. Run generate_queries.py first.")
    else:
        input_file = input_files[0]
        output_file = data_dir / f"metrics_{input_file.stem.replace('search_logs_', '')}.jsonl"
        evaluate_search_logs(input_file, output_file)