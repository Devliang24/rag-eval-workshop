from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class Chunk:
    id: str
    doc_name: str
    text: str

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(data: dict) -> "Chunk":
        return Chunk(id=data["id"], doc_name=data["doc_name"], text=data["text"])


def _split_markdown(text: str, max_chars: int = 800) -> list[str]:
    """Small deterministic splitter for teaching demos."""
    blocks = re.split(r"\n(?=##\s+|#\s+)", text)
    chunks: list[str] = []
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        if len(block) <= max_chars:
            chunks.append(block)
            continue

        paragraphs = [p.strip() for p in block.split("\n\n") if p.strip()]
        current = ""
        for para in paragraphs:
            if len(current) + len(para) + 2 <= max_chars:
                current = f"{current}\n\n{para}".strip()
            else:
                if current:
                    chunks.append(current)
                current = para
        if current:
            chunks.append(current)
    return chunks


def load_markdown_chunks(docs_dir: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(docs_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for idx, chunk_text in enumerate(_split_markdown(text), start=1):
            chunks.append(
                Chunk(
                    id=f"{path.name}::chunk_{idx:03d}",
                    doc_name=path.name,
                    text=chunk_text,
                )
            )
    return chunks
