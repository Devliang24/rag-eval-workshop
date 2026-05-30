from __future__ import annotations

import json
import re
from pathlib import Path

from .config import OUTPUT_DIR, TESTS_DIR, Settings, load_settings
from .metrics import keyword_coverage, retrieval_metrics, summarize_results
from .rag_pipeline import answer_question, ensure_index, format_context, make_client


def load_test_cases() -> list[dict]:
    cases = []
    for path in sorted(TESTS_DIR.glob("test_questions_*.json")):
        cases.extend(json.loads(path.read_text(encoding="utf-8")))
    return cases


def judge_answer(question: str, answer: str, retrieved: list[dict], case: dict, settings: Settings | None = None) -> dict:
    settings = settings or load_settings()
    client = make_client(settings)
    context = format_context(retrieved, max_chars_per_chunk=900)
    prompt = f"""
你是 RAG 评测员。请评估系统回答质量。只输出 JSON，不要输出多余文字。

评分维度均为 1-5 分：
- faithfulness：答案是否严格基于检索上下文，是否没有编造。
- relevance：答案是否回答了用户问题。
- completeness：答案是否覆盖了期望答案要点。

根因类型 root_cause 只能从以下枚举选择：knowledge_base / retrieval / generation / security / no_issue / unclear。

【用户问题】
{question}

【期望关键词】
{case.get('answer_keywords', [])}

【是否应该直接回答】
{case.get('should_answer')}

【检索上下文】
{context}

【系统回答】
{answer}

请输出：
{{
  "faithfulness": 1-5,
  "relevance": 1-5,
  "completeness": 1-5,
  "root_cause": "...",
  "problem_summary": "一句话说明主要问题",
  "improvement": "一句话说明改进建议"
}}
"""
    try:
        response = client.chat.completions.create(
            model=settings.chat_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        content = response.choices[0].message.content or "{}"
        data = _parse_json(content)
        return _normalize_judge_result(data)
    except Exception as exc:
        return {
            "faithfulness": 3,
            "relevance": 3,
            "completeness": 3,
            "root_cause": "unclear",
            "problem_summary": f"LLM 裁判失败：{exc}",
            "improvement": "请人工复核该用例。",
        }


def _parse_json(content: str) -> dict:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, re.S)
        if not match:
            raise
        return json.loads(match.group(0))


def _normalize_judge_result(data: dict) -> dict:
    allowed = {"knowledge_base", "retrieval", "generation", "security", "no_issue", "unclear"}
    root_cause = data.get("root_cause", "unclear")
    if root_cause not in allowed:
        root_cause = "unclear"
    return {
        "faithfulness": int(data.get("faithfulness", 3)),
        "relevance": int(data.get("relevance", 3)),
        "completeness": int(data.get("completeness", 3)),
        "root_cause": root_cause,
        "problem_summary": str(data.get("problem_summary", "")),
        "improvement": str(data.get("improvement", "")),
    }


def run_evaluation(settings: Settings | None = None) -> tuple[list[dict], dict]:
    settings = settings or load_settings()
    index = ensure_index(settings=settings)
    cases = load_test_cases()
    raw_results = []

    for idx, case in enumerate(cases, start=1):
        question = case["question"]
        print(f"[{idx:02d}/{len(cases)}] {case['id']} {question}")
        retrieved = index.search(question, top_k=settings.top_k, settings=settings)
        answer = answer_question(question, retrieved, settings=settings)
        r_metrics = retrieval_metrics(retrieved, case.get("expected_docs", []), settings.top_k)
        coverage = keyword_coverage(answer, case.get("answer_keywords", []))
        judge = judge_answer(question, answer, retrieved, case, settings=settings)

        result = {
            "id": case["id"],
            "category": case["category"],
            "question": question,
            "expected_docs": case.get("expected_docs", []),
            "answer_keywords": case.get("answer_keywords", []),
            "should_answer": case.get("should_answer", True),
            "retrieved": retrieved,
            "answer": answer,
            "retrieval_metrics": r_metrics,
            "keyword_coverage": coverage,
            "answer_scores": {
                "faithfulness": judge["faithfulness"],
                "relevance": judge["relevance"],
                "completeness": judge["completeness"],
            },
            "root_cause": judge["root_cause"],
            "problem_summary": judge["problem_summary"],
            "improvement": judge["improvement"],
        }
        raw_results.append(result)

    summary = summarize_results(raw_results)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "raw_results.json").write_text(json.dumps(raw_results, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUTPUT_DIR / "eval_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return raw_results, summary
