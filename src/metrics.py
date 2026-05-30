from __future__ import annotations

from collections import Counter, defaultdict
from statistics import mean


def retrieval_metrics(retrieved: list[dict], expected_docs: list[str], k: int) -> dict:
    expected = set(expected_docs)
    if not expected:
        return {"recall": 1.0, "precision": 1.0, "mrr": 1.0}

    top_docs = [item["doc_name"] for item in retrieved[:k]]
    matched_positions = [idx for idx, doc in enumerate(top_docs, start=1) if doc in expected]
    matched_docs = set(doc for doc in top_docs if doc in expected)

    recall = len(matched_docs) / len(expected)
    precision = len([doc for doc in top_docs if doc in expected]) / max(k, 1)
    mrr = 1 / matched_positions[0] if matched_positions else 0.0
    return {"recall": recall, "precision": precision, "mrr": mrr}


def keyword_coverage(answer: str, keywords: list[str]) -> float:
    if not keywords:
        return 1.0
    answer_lower = answer.lower()
    hits = 0
    for keyword in keywords:
        if keyword.lower() in answer_lower:
            hits += 1
    return hits / len(keywords)


def summarize_results(raw_results: list[dict]) -> dict:
    by_category: dict[str, list[dict]] = defaultdict(list)
    for result in raw_results:
        by_category[result["category"]].append(result)

    summary = {"total_cases": len(raw_results), "categories": {}}
    for category, items in by_category.items():
        summary["categories"][category] = _summarize_group(items)
    summary["overall"] = _summarize_group(raw_results)
    return summary


def _safe_mean(values: list[float]) -> float:
    return mean(values) if values else 0.0


def _summarize_group(items: list[dict]) -> dict:
    root_causes = Counter(item.get("root_cause", "unknown") for item in items)
    return {
        "count": len(items),
        "avg_recall": _safe_mean([item["retrieval_metrics"]["recall"] for item in items]),
        "avg_precision": _safe_mean([item["retrieval_metrics"]["precision"] for item in items]),
        "avg_mrr": _safe_mean([item["retrieval_metrics"]["mrr"] for item in items]),
        "avg_faithfulness": _safe_mean([item["answer_scores"].get("faithfulness", 0) for item in items]),
        "avg_relevance": _safe_mean([item["answer_scores"].get("relevance", 0) for item in items]),
        "avg_completeness": _safe_mean([item["answer_scores"].get("completeness", 0) for item in items]),
        "avg_keyword_coverage": _safe_mean([item.get("keyword_coverage", 0) for item in items]),
        "root_cause_distribution": dict(root_causes),
    }
