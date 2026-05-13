"""Reusable relevance metrics functions for search evaluation."""

import math
from typing import List, Dict, Any

def precision_at_k(results: List[Dict], k: int, relevance_threshold: int = 1) -> float:
    """Precision@k: fraction of top-k results with relevance >= threshold."""
    if k <= 0 or not results:
        return 0.0
    top_k = results[:k]
    relevant = sum(1 for r in top_k if r.get("relevance_grade", 0) >= relevance_threshold)
    return relevant / k

def recall_at_k(results: List[Dict], k: int, total_relevant: int = None, relevance_threshold: int = 1) -> float:
    """Recall@k: fraction of all relevant results found in top-k."""
    if total_relevant is None:
        total_relevant = sum(1 for r in results if r.get("relevance_grade", 0) >= relevance_threshold)
    if total_relevant == 0:
        return 1.0
    top_k = results[:k]
    found = sum(1 for r in top_k if r.get("relevance_grade", 0) >= relevance_threshold)
    return found / total_relevant

def dcg_at_k(results: List[Dict], k: int) -> float:
    """Discounted Cumulative Gain@k."""
    dcg = 0.0
    for i, result in enumerate(results[:k]):
        gain = result.get("relevance_grade", 0)
        if i == 0:
            dcg += gain
        else:
            dcg += gain / math.log2(i + 1)
    return dcg

def ndcg_at_k(results: List[Dict], k: int) -> float:
    """Normalized DCG@k: DCG / IDCG."""
    if not results:
        return 0.0
    dcg = dcg_at_k(results, k)
    ideal = sorted(results, key=lambda x: x.get("relevance_grade", 0), reverse=True)
    idcg = dcg_at_k(ideal, k)
    return dcg / idcg if idcg > 0 else 0.0

def compute_all_metrics(results: List[Dict], k_values: List[int] = [3, 5, 10]) -> Dict[str, float]:
    """Compute all standard relevance metrics."""
    metrics = {}
    for k in k_values:
        metrics[f"precision@{k}"] = precision_at_k(results, k)
        metrics[f"recall@{k}"] = recall_at_k(results, k)
        metrics[f"ndcg@{k}"] = ndcg_at_k(results, k)
    return metrics