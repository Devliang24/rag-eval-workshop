from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT_DIR / "smartvision_docs"
TESTS_DIR = ROOT_DIR / "tests"
OUTPUT_DIR = ROOT_DIR / "output"
CACHE_DIR = ROOT_DIR / ".cache"
INDEX_PATH = CACHE_DIR / "vector_index.json"


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    openai_base_url: str | None
    embedding_model: str
    chat_model: str
    top_k: int


def load_settings() -> Settings:
    load_dotenv(ROOT_DIR / ".env")
    base_url = os.getenv("OPENAI_BASE_URL") or None
    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_base_url=base_url,
        embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
        chat_model=os.getenv("CHAT_MODEL", "gpt-4o-mini"),
        top_k=int(os.getenv("TOP_K", "5")),
    )
