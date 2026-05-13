"""Unit tests for relevance metrics."""

import pytest
from src.relevance_metrics import precision_at_k, recall_at_k, ndcg_at_k

@pytest.fixture
def sample_results():
    return [
        {"relevance_grade": 2},
        {"relevance_grade": 1},
        {"relevance_grade": 0},
        {"relevance_grade": 2},
        {"relevance_grade": 0},
    ]

def test_precision_at_k(sample_results):
    assert precision_at_k(sample_results, 3) == 2/3  # 2 relevant out of 3
    assert precision_at_k(sample_results, 1) == 1.0
    assert precision_at_k(sample_results, 5) == 3/5

def test_recall_at_k(sample_results):
    # Total relevant = 3 (grades 2,1,2)
    assert round(recall_at_k(sample_results, 3), 2) == round(2/3, 2)  # found 2 of 3
    assert recall_at_k(sample_results, 5) == 1.0

def test_ndcg_at_k(sample_results):
    # Perfect ranking should have NDCG=1.0
    perfect = [
        {"relevance_grade": 2},
        {"relevance_grade": 2},
        {"relevance_grade": 1},
        {"relevance_grade": 0},
        {"relevance_grade": 0},
    ]
    assert ndcg_at_k(perfect, 5) == 1.0
    assert ndcg_at_k(sample_results, 5) > 0  # non-zero

def test_edge_cases():
    assert precision_at_k([], 3) == 0.0
    assert recall_at_k([], 3) == 1.0  # no relevant docs = perfect recall
    assert ndcg_at_k([], 5) == 0.0