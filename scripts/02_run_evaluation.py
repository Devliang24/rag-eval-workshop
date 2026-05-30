from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.evaluator import run_evaluation  # noqa: E402
from src.config import OUTPUT_DIR  # noqa: E402


def main() -> int:
    print("== Step 2: 运行 RAG 评测 ==")
    raw_results, summary = run_evaluation()
    print("\n评测完成。")
    print(f"用例数量：{len(raw_results)}")
    print(f"原始结果：{OUTPUT_DIR / 'raw_results.json'}")
    print(f"汇总结果：{OUTPUT_DIR / 'eval_summary.json'}")
    print("\n总体指标：")
    overall = summary["overall"]
    print(f"  Recall:      {overall['avg_recall']:.2%}")
    print(f"  Precision:   {overall['avg_precision']:.2%}")
    print(f"  MRR:         {overall['avg_mrr']:.2%}")
    print(f"  忠实度:      {overall['avg_faithfulness']:.2f}/5")
    print(f"  相关性:      {overall['avg_relevance']:.2f}/5")
    print(f"  完整性:      {overall['avg_completeness']:.2f}/5")
    print("\n下一步运行：python scripts/03_analyze_report.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
