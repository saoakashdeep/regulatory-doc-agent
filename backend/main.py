import json
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from backend.config import GEMINI_API_KEY
from backend.schemas.models import PipelineResult, ProgressEvent
from backend.services.pipeline import PipelineService
from backend.services.vector_store import VectorStore

app = FastAPI(title="Regulatory Document Comparison Agent")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline_service = PipelineService()
vector_store = VectorStore()


@app.get("/api/health")
async def health() -> dict:
    return {
        "status": "ok",
        "gemini_configured": bool(GEMINI_API_KEY),
    }


@app.get("/api/years")
async def list_years() -> dict:
    return {"years": vector_store.list_years()}


@app.get("/api/compare/{year}")
async def get_comparison(year: int) -> PipelineResult:
    result = vector_store.get_comparison(year)
    if not result:
        raise HTTPException(status_code=404, detail=f"No comparison found for year {year}")
    return result


@app.get("/api/compare/{year}/stories")
async def get_stories(year: int) -> dict:
    result = vector_store.get_comparison(year)
    if not result or not result.user_stories:
        raise HTTPException(status_code=404, detail=f"No user stories found for year {year}")
    return result.user_stories.model_dump()


@app.get("/api/compare/{year}/tests")
async def get_tests(year: int) -> dict:
    result = vector_store.get_comparison(year)
    if not result or not result.test_cases:
        raise HTTPException(status_code=404, detail=f"No test cases found for year {year}")
    return result.test_cases.model_dump()


@app.post("/api/upload")
async def upload_document(
    year: int = Form(...),
    file: UploadFile = File(...),
    overwrite: bool = Form(False),
) -> StreamingResponse:
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured")

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    stored_years = vector_store.list_years()
    if year in stored_years and not overwrite:
        raise HTTPException(
            status_code=409,
            detail=f"Document for year {year} already exists. Set overwrite=true to replace it.",
        )

    pdf_bytes = await file.read()

    async def event_stream():
        pdf_path = Path(f"data/uploads/{year}.pdf")
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        pdf_path.write_bytes(pdf_bytes)

        events: list[ProgressEvent] = []

        def on_progress(event: ProgressEvent) -> None:
            events.append(event)

        result = await pipeline_service.run_pipeline(
            year=year,
            pdf_path=pdf_path,
            filename=file.filename,
            on_progress=on_progress,
        )

        for event in events:
            yield f"data: {event.model_dump_json()}\n\n"

        yield f"data: {json.dumps({'result': result.model_dump()})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
