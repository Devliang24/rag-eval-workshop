# RAG Eval Workshop

面向测试工程师的 RAG 评测实战 Demo。目标不是跑通一个玩具程序，而是产出一份可给测试负责人、研发负责人、产品经理阅读的 RAG 评测报告。

## 目录结构

```text
smartvision_docs/      本地知识库文档
src/                   评测与 RAG 核心代码
scripts/               可执行脚本
tests/                 分层测试用例
failure_cases/         失败案例库
templates/             评测报告模板
output/                运行后产出的评测结果
output_examples/       兜底示例结果
```

## 快速开始

```bash
python3 -m venv venv  # 如果 python 可用，也可用 python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env，填入 OPENAI_API_KEY / OPENAI_BASE_URL（如需要）
```

## 运行流程

```bash
python scripts/00_check_env.py
python scripts/01_build_rag.py
python scripts/02_run_evaluation.py
python scripts/03_analyze_report.py

# 如果系统提示 python: command not found，请改用 python3
```

运行完成后查看：

```text
output/raw_results.json
output/eval_summary.json
output/eval_report.md
output/eval_report.txt
```

## 如果课上跑不通

直接查看 `output_examples/eval_report.example.md`，继续完成报告解读和根因分析练习。

## 最终交付物

学员最终应提交：

1. `rag_eval_report.md`
2. `test_cases.json` 或 `test_cases.xlsx`
3. `raw_results.json`
4. `failure_analysis.md`
