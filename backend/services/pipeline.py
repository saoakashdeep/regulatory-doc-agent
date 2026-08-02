from collections.abc import AsyncGenerator, Callable
from pathlib import Path
from typing import Optional

from backend.agents.comparison_agent import ComparisonAgent
from backend.agents.test_case_agent import TestCaseAgent
from backend.agents.user_story_agent import UserStoryAgent
from backend.config import UPLOADS_DIR
from backend.schemas.models import PipelineResult, ProgressEvent
from backend.services.alignment import AlignmentService
from backend.services.pdf_parser import parse_pdf
from backend.services.vector_store import VectorStore


class PipelineService:
    def __init__(self) -> None:
        self.vector_store = VectorStore()
        self.alignment_service = AlignmentService(self.vector_store)
        self.comparison_agent = ComparisonAgent()
        self.user_story_agent = UserStoryAgent()
        self.test_case_agent = TestCaseAgent()

    async def run_pipeline(
        self,
        year: int,
        pdf_path: Path,
        filename: str,
        on_progress: Optional[Callable[[ProgressEvent], None]] = None,
    ) -> PipelineResult:
        def emit(stage: str, message: str, done: bool = False) -> None:
            if on_progress:
                on_progress(ProgressEvent(stage=stage, message=message, done=done))

        emit("parsing", f"Parsing PDF for {year}...")
        chunks = parse_pdf(pdf_path, year, filename)
        if not chunks:
            result = PipelineResult(
                year=year,
                status="error",
                message="Could not extract text from PDF. Ensure the file contains readable text.",
            )
            self.vector_store.save_comparison(result)
            emit("error", result.message or "Parsing failed", done=True)
            return result

        emit("embedding", f"Embedding and storing {len(chunks)} chunks...")
        self.vector_store.store_chunks(chunks)

        previous_year = self.vector_store.get_previous_year(year)
        if previous_year is None:
            result = PipelineResult(
                year=year,
                status="stored_only",
                message="First document stored. Upload next year's document to compare.",
            )
            self.vector_store.save_comparison(result)
            emit("done", result.message or "Stored", done=True)
            return result

        emit("comparing", f"Aligning sections between {previous_year} and {year}...")
        alignment = self.alignment_service.align_years(previous_year, year)

        emit("comparing", "Running comparison agent...")
        changes = await self.comparison_agent.run(alignment, previous_year, year)

        emit("stories", "Generating user stories...")
        user_stories = await self.user_story_agent.run(changes)

        emit("tests", "Generating test cases...")
        test_cases = await self.test_case_agent.run(user_stories)

        result = PipelineResult(
            year=year,
            previous_year=previous_year,
            status="completed",
            changes=changes,
            user_stories=user_stories,
            test_cases=test_cases,
        )
        self.vector_store.save_comparison(result)
        emit("done", "Pipeline completed successfully.", done=True)
        return result

    async def stream_pipeline(
        self,
        year: int,
        pdf_bytes: bytes,
        filename: str,
    ) -> AsyncGenerator[str, None]:
        pdf_path = UPLOADS_DIR / f"{year}.pdf"
        pdf_path.write_bytes(pdf_bytes)

        events: list[ProgressEvent] = []

        def on_progress(event: ProgressEvent) -> None:
            events.append(event)

        result = await self.run_pipeline(year, pdf_path, filename, on_progress=on_progress)

        for event in events:
            yield f"data: {event.model_dump_json()}\n\n"

        yield f"data: {PipelineResult.model_validate(result).model_dump_json()}\n\n"
