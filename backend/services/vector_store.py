import json
import sqlite3
from pathlib import Path
from typing import Optional

import chromadb

from backend.config import CHROMA_DIR, COMPARISONS_DB
from backend.schemas.models import (
    ChangeReport,
    DocumentChunk,
    PipelineResult,
    TestCaseReport,
    UserStoryReport,
)
from backend.services.embedder import Embedder


class VectorStore:
    def __init__(self) -> None:
        self.client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        self.collection = self.client.get_or_create_collection(
            name="regulatory_docs",
            metadata={"hnsw:space": "cosine"},
        )
        self.embedder = Embedder()
        self._init_comparisons_db()

    def _init_comparisons_db(self) -> None:
        COMPARISONS_DB.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(COMPARISONS_DB) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS comparisons (
                    year INTEGER PRIMARY KEY,
                    previous_year INTEGER,
                    status TEXT NOT NULL,
                    message TEXT,
                    changes_json TEXT,
                    stories_json TEXT,
                    tests_json TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()

    def delete_year(self, year: int) -> None:
        existing = self.collection.get(where={"year": year})
        if existing["ids"]:
            self.collection.delete(ids=existing["ids"])

    def store_chunks(self, chunks: list[DocumentChunk]) -> None:
        if not chunks:
            return

        year = chunks[0].year
        self.delete_year(year)

        texts = [chunk.text for chunk in chunks]
        embeddings = self.embedder.embed_texts(texts)

        self.collection.add(
            ids=[chunk.id for chunk in chunks],
            documents=texts,
            embeddings=embeddings,
            metadatas=[
                {
                    "year": chunk.year,
                    "page": chunk.page,
                    "section": chunk.section,
                    "filename": chunk.filename,
                }
                for chunk in chunks
            ],
        )

    def get_chunks_for_year(self, year: int) -> list[DocumentChunk]:
        result = self.collection.get(where={"year": year}, include=["documents", "metadatas"])
        chunks: list[DocumentChunk] = []
        for idx, chunk_id in enumerate(result["ids"]):
            metadata = result["metadatas"][idx]
            chunks.append(
                DocumentChunk(
                    id=chunk_id,
                    text=result["documents"][idx],
                    year=int(metadata["year"]),
                    page=int(metadata["page"]),
                    section=str(metadata["section"]),
                    filename=str(metadata["filename"]),
                )
            )
        chunks.sort(key=lambda chunk: (chunk.page, chunk.id))
        return chunks

    def list_years(self) -> list[int]:
        result = self.collection.get(include=["metadatas"])
        years = {int(metadata["year"]) for metadata in result["metadatas"]}
        return sorted(years)

    def get_previous_year(self, year: int) -> Optional[int]:
        years = [stored_year for stored_year in self.list_years() if stored_year < year]
        return max(years) if years else None

    def save_comparison(self, result: PipelineResult) -> None:
        with sqlite3.connect(COMPARISONS_DB) as conn:
            conn.execute(
                """
                INSERT INTO comparisons (
                    year, previous_year, status, message,
                    changes_json, stories_json, tests_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(year) DO UPDATE SET
                    previous_year=excluded.previous_year,
                    status=excluded.status,
                    message=excluded.message,
                    changes_json=excluded.changes_json,
                    stories_json=excluded.stories_json,
                    tests_json=excluded.tests_json,
                    created_at=CURRENT_TIMESTAMP
                """,
                (
                    result.year,
                    result.previous_year,
                    result.status,
                    result.message,
                    result.changes.model_dump_json() if result.changes else None,
                    result.user_stories.model_dump_json() if result.user_stories else None,
                    result.test_cases.model_dump_json() if result.test_cases else None,
                ),
            )
            conn.commit()

    def get_comparison(self, year: int) -> Optional[PipelineResult]:
        with sqlite3.connect(COMPARISONS_DB) as conn:
            row = conn.execute(
                "SELECT previous_year, status, message, changes_json, stories_json, tests_json FROM comparisons WHERE year = ?",
                (year,),
            ).fetchone()

        if not row:
            return None

        previous_year, status, message, changes_json, stories_json, tests_json = row
        return PipelineResult(
            year=year,
            previous_year=previous_year,
            status=status,
            message=message,
            changes=ChangeReport.model_validate(json.loads(changes_json)) if changes_json else None,
            user_stories=UserStoryReport.model_validate(json.loads(stories_json)) if stories_json else None,
            test_cases=TestCaseReport.model_validate(json.loads(tests_json)) if tests_json else None,
        )
