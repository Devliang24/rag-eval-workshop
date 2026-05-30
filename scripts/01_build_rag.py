from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import DOCS_DIR, INDEX_PATH, load_settings  # noqa: E402
from src.document_loader import load_markdown_chunks  # noqa: E402
from src.rag_pipeline import build_index  # noqa: E402


def main() -> int:
    print("== Step 1: 构建本地 RAG 知识库索引 ==")
    settings = load_settings()
    chunks = load_markdown_chunks(DOCS_DIR)
    print(f"加载文档目录：{DOCS_DIR}")
    print(f"切分得到 chunk 数量：{len(chunks)}")
    print(f"Embedding 模型：{settings.embedding_model}")

    index = build_index(settings=settings)
    print(f"索引已保存：{INDEX_PATH}")

    print("\n快速验证检索：SmartBot 支持哪些渠道？")
    results = index.search("SmartBot 支持哪些渠道？", top_k=3, settings=settings)
    for item in results:
        print(f"  rank={item['rank']} score={item['score']:.4f} doc={item['doc_name']} chunk={item['chunk_id']}")
    print("\n完成。下一步运行：python scripts/02_run_evaluation.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
