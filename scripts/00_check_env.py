from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import DOCS_DIR, OUTPUT_DIR, load_settings  # noqa: E402
from src.rag_pipeline import make_client  # noqa: E402


def main() -> int:
    print("== RAG Eval Workshop 环境检查 ==")
    ok = True

    print(f"Python: {sys.version.split()[0]}")
    if sys.version_info < (3, 10):
        print("[FAIL] Python 版本需要 >= 3.10")
        ok = False
    else:
        print("[OK] Python 版本符合要求")

    settings = load_settings()
    if not settings.openai_api_key or settings.openai_api_key == "your_api_key_here":
        print("[FAIL] OPENAI_API_KEY 未配置，请复制 .env.example 为 .env 并填写 Key")
        ok = False
    else:
        print("[OK] OPENAI_API_KEY 已配置")

    docs = list(DOCS_DIR.glob("*.md"))
    if len(docs) < 8:
        print(f"[FAIL] 本地知识库文档不足，当前 {len(docs)} 个")
        ok = False
    else:
        print(f"[OK] 本地知识库文档数量：{len(docs)}")

    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        probe = OUTPUT_DIR / ".write_test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        print("[OK] output 目录可写")
    except Exception as exc:
        print(f"[FAIL] output 目录不可写：{exc}")
        ok = False

    if settings.openai_api_key and settings.openai_api_key != "your_api_key_here":
        try:
            client = make_client(settings)
            client.models.list()
            print("[OK] LLM/Embedding API 可访问")
        except Exception as exc:
            print(f"[WARN] API 连通性检查失败：{exc}")
            print("       课上可使用 output_examples/ 兜底结果继续学习。")

    print("\n结果：", "通过" if ok else "未通过")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
