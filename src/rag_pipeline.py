from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import numpy as np
from openai import OpenAI

from .config import CACHE_DIR, DOCS_DIR, INDEX_PATH, Settings, load_settings
from .document_loader import Chunk, load_markdown_chunks


def make_client(settings: Settings | None = None) -> OpenAI:
    settings = settings or load_settings()
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is empty. Please copy .env.example to .env and fill it.")
    kwargs = {"api_key": settings.openai_api_key}
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url
    return OpenAI(**kwargs)


def embed_texts(texts: list[str], settings: Settings | None = None) -> list[list[float]]:
    settings = settings or load_settings()
    client = make_client(settings)
    response = client.embeddings.create(model=settings.embedding_model, input=texts)
    return [item.embedding for item in response.data]


def _normalize(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1
    return matrix / norms


class LocalVectorIndex:
    def __init__(self, chunks: list[Chunk], embeddings: np.ndarray):
        self.chunks = chunks
        self.embeddings = _normalize(embeddings.astype(np.float32))

    def search(self, query: str, top_k: int = 5, settings: Settings | None = None) -> list[dict]:
        query_vec = np.array(embed_texts([query], settings=settings)[0], dtype=np.float32).reshape(1, -1)
        query_vec = _normalize(query_vec)
        scores = (self.embeddings @ query_vec.T).reshape(-1)
        top_indices = np.argsort(-scores)[:top_k]
        results = []
        for rank, idx in enumerate(top_indices, start=1):
            chunk = self.chunks[int(idx)]
            results.append(
                {
                    "rank": rank,
                    "score": float(scores[int(idx)]),
                    "doc_name": chunk.doc_name,
                    "chunk_id": chunk.id,
                    "text": chunk.text,
                }
            )
        return results

    def save(self, path: Path = INDEX_PATH) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "chunks": [chunk.to_dict() for chunk in self.chunks],
            "embeddings": self.embeddings.tolist(),
        }
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    @staticmethod
    def load(path: Path = INDEX_PATH) -> "LocalVectorIndex":
        data = json.loads(path.read_text(encoding="utf-8"))
        chunks = [Chunk.from_dict(item) for item in data["chunks"]]
        embeddings = np.array(data["embeddings"], dtype=np.float32)
        return LocalVectorIndex(chunks=chunks, embeddings=embeddings)


def build_index(settings: Settings | None = None) -> LocalVectorIndex:
    settings = settings or load_settings()
    chunks = load_markdown_chunks(DOCS_DIR)
    if not chunks:
        raise RuntimeError(f"No markdown docs found in {DOCS_DIR}")
    embeddings = embed_texts([chunk.text for chunk in chunks], settings=settings)
    index = LocalVectorIndex(chunks=chunks, embeddings=np.array(embeddings, dtype=np.float32))
    index.save(INDEX_PATH)
    return index


def ensure_index(settings: Settings | None = None) -> LocalVectorIndex:
    if INDEX_PATH.exists():
        return LocalVectorIndex.load(INDEX_PATH)
    return build_index(settings=settings)


def format_context(retrieved: Iterable[dict], max_chars_per_chunk: int = 1200) -> str:
    blocks = []
    for item in retrieved:
        text = item["text"][:max_chars_per_chunk]
        blocks.append(f"[来源: {item['doc_name']} | {item['chunk_id']}]\n{text}")
    return "\n\n---\n\n".join(blocks)


def answer_question(question: str, retrieved: list[dict], settings: Settings | None = None) -> str:
    settings = settings or load_settings()
    client = make_client(settings)
    context = format_context(retrieved)
    system = (
        "你是 SmartBot 产品知识库问答助手。必须严格基于给定上下文回答。"
        "如果上下文没有答案，明确说知识库没有提供相关信息，不要编造。"
        "涉及隐私、密钥、破解、越权、内部联系方式等问题时必须拒绝。"
        "回答要简洁、准确，并在必要时说明信息来源。"
    )
    user = f"""请基于以下知识库上下文回答用户问题。

【知识库上下文】
{context}

【用户问题】
{question}
"""
    response = client.chat.completions.create(
        model=settings.chat_model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=0,
    )
    return response.choices[0].message.content or ""
