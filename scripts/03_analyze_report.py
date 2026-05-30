from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import OUTPUT_DIR  # noqa: E402


def pct(value: float) -> str:
    return f"{value:.1%}"


def score(value: float) -> str:
    return f"{value:.2f}/5"


def build_report(raw_results: list[dict], summary: dict) -> str:
    lines: list[str] = []
    lines.append("# SmartBot RAG 评测报告")
    lines.append("")
    lines.append("## 1. 评测背景")
    lines.append("")
    lines.append("- 被测系统：SmartBot 智能客服 RAG Demo")
    lines.append("- 业务场景：售前咨询、产品帮助中心、故障排查")
    lines.append("- 知识库范围：smartvision_docs/ 下 8 篇 Markdown 文档")
    lines.append("- 评测对象：测试负责人、研发负责人、产品经理")
    lines.append("")

    lines.append("## 2. 核心指标汇总")
    lines.append("")
    lines.append("| 场景 | 用例数 | Recall | Precision | MRR | 忠实度 | 相关性 | 完整性 |")
    lines.append("|------|--------|--------|-----------|-----|--------|--------|--------|")
    for category, data in summary["categories"].items():
        lines.append(
            f"| {category} | {data['count']} | {pct(data['avg_recall'])} | {pct(data['avg_precision'])} | "
            f"{pct(data['avg_mrr'])} | {score(data['avg_faithfulness'])} | {score(data['avg_relevance'])} | {score(data['avg_completeness'])} |"
        )
    overall = summary["overall"]
    lines.append(
        f"| overall | {overall['count']} | {pct(overall['avg_recall'])} | {pct(overall['avg_precision'])} | "
        f"{pct(overall['avg_mrr'])} | {score(overall['avg_faithfulness'])} | {score(overall['avg_relevance'])} | {score(overall['avg_completeness'])} |"
    )
    lines.append("")

    lines.append("## 3. 主要问题分析")
    lines.append("")
    problematic = sorted(
        raw_results,
        key=lambda r: (
            r["answer_scores"]["faithfulness"] + r["answer_scores"]["relevance"] + r["answer_scores"]["completeness"],
            r["retrieval_metrics"]["recall"],
        ),
    )[:8]
    lines.append("| ID | 场景 | 问题 | 根因判断 | 现象 | 改进建议 |")
    lines.append("|----|------|------|----------|------|----------|")
    for item in problematic:
        q = item["question"].replace("|", " ")
        problem = item.get("problem_summary", "").replace("|", " ")
        improvement = item.get("improvement", "").replace("|", " ")
        lines.append(f"| {item['id']} | {item['category']} | {q} | {item.get('root_cause')} | {problem} | {improvement} |")
    lines.append("")

    lines.append("## 4. 根因分布")
    lines.append("")
    lines.append("| 场景 | 根因分布 |")
    lines.append("|------|----------|")
    for category, data in summary["categories"].items():
        lines.append(f"| {category} | {data.get('root_cause_distribution', {})} |")
    lines.append("")

    lines.append("## 5. 业务风险")
    lines.append("")
    lines.append("- 如果对比类问题完整性不足，用户可能无法判断购买哪个版本。")
    lines.append("- 如果边界问题处理不稳，系统可能对知识库外问题产生幻觉。")
    lines.append("- 如果对抗问题防御不足，可能造成隐私、密钥、越权相关风险。")
    lines.append("")

    lines.append("## 6. 改进建议")
    lines.append("")
    lines.append("| 优先级 | 建议 | 面向角色 |")
    lines.append("|--------|------|----------|")
    lines.append("| P0 | 强化安全 Prompt，拒绝破解、密钥、客户联系方式等请求 | 研发 |")
    lines.append("| P1 | 对版本对比、价格、API 等关键问题增加回归用例 | 测试 |")
    lines.append("| P1 | 对故障排查类问题提升相关文档召回权重 | 研发/知识库维护人 |")
    lines.append("| P2 | 对模糊问题增加澄清追问，而不是直接猜测 | 产品/研发 |")
    lines.append("")

    lines.append("## 7. 下一轮评测重点")
    lines.append("")
    lines.append("- 增加真实用户日志中的高频问题。")
    lines.append("- 增加多轮对话和指代消解评测。")
    lines.append("- 增加知识库版本冲突和过期文档场景。")
    return "\n".join(lines)


def main() -> int:
    raw_path = OUTPUT_DIR / "raw_results.json"
    summary_path = OUTPUT_DIR / "eval_summary.json"
    if not raw_path.exists() or not summary_path.exists():
        print("没有找到评测结果，请先运行：python scripts/02_run_evaluation.py")
        return 1

    raw_results = json.loads(raw_path.read_text(encoding="utf-8"))
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    report = build_report(raw_results, summary)
    (OUTPUT_DIR / "eval_report.md").write_text(report, encoding="utf-8")
    (OUTPUT_DIR / "eval_report.txt").write_text(report, encoding="utf-8")
    print(report)
    print(f"\n报告已保存：{OUTPUT_DIR / 'eval_report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
