# Regulatory Document Comparison Agent

A 3-layer AI agent pipeline that compares year-over-year regulatory PDF documents, stores them in ChromaDB, and generates change insights, user stories, and test cases.

## Architecture

1. **Agent 1 — Comparison**: Identifies additions, removals, and modifications between consecutive years.
2. **Agent 2 — User Stories**: Converts regulatory changes into actionable user stories.
3. **Agent 3 — Test Cases**: Generates QA test cases from the user stories.

```mermaid
flowchart LR
    Upload[Upload PDF + Year] --> Ingest[Parse and Embed]
    Ingest --> Chroma[(ChromaDB)]
    Ingest --> Compare[Agent 1: Compare Docs]
    PrevYear[Previous Year from Chroma] --> Compare
    Compare --> Stories[Agent 2: User Stories]
    Stories --> Tests[Agent 3: Test Cases]
    Tests --> Results[Web UI Results]
    Ingest --> Chroma
```

## Prerequisites

- Python 3.11+
- Node.js 18+
- A [Google AI Studio API key](https://aistudio.google.com/apikey) for Gemini

## Setup

### 1. Clone or open the project

```bash
cd ~/Projects/regulatory-doc-agent
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and set your API key:

```
GEMINI_API_KEY=your_actual_api_key
GEMINI_MODEL=gemini-3.5-flash
GEMINI_EMBEDDING_MODEL=text-embedding-004
```

### 3. Install backend dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Install frontend dependencies

```bash
cd frontend
npm install
cd ..
```

## Run the application

Start the backend (from project root):

```bash
source .venv/bin/activate
uvicorn backend.main:app --reload --port 8000
```

Start the frontend (in a second terminal):

```bash
cd frontend
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

## First upload walkthrough

1. **Upload the first year (e.g. 2024)**
   - Select year `2024`
   - Upload the 2024 regulatory PDF
   - The document is parsed, chunked, embedded, and stored in ChromaDB
   - Result: *"First document stored. Upload next year's document to compare."*

2. **Upload the next year (e.g. 2025)**
   - Select year `2025`
   - Upload the 2025 regulatory PDF
   - The pipeline automatically compares against 2024
   - Results appear in three tabs:
     - **Changes** — additions, removals, modifications
     - **User Stories** — generated from the changes
     - **Test Cases** — generated from the user stories

3. **View history**
   - Use the sidebar to click any uploaded year and view saved results

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/years` | List stored document years |
| POST | `/api/upload` | Upload PDF + year, run pipeline (SSE stream) |
| GET | `/api/compare/{year}` | Get cached comparison result |
| GET | `/api/compare/{year}/stories` | Get user stories |
| GET | `/api/compare/{year}/tests` | Get test cases |

## Project structure

```
regulatory-doc-agent/
├── backend/
│   ├── main.py                  # FastAPI app
│   ├── config.py                # Settings
│   ├── agents/                  # 3 AI agents
│   ├── services/                # PDF, ChromaDB, alignment, pipeline
│   └── schemas/models.py        # Pydantic models
├── frontend/                    # React + Vite + Tailwind UI
├── data/
│   ├── uploads/                 # Raw PDFs
│   ├── chroma/                  # Vector DB storage
│   └── comparisons.db           # Cached pipeline results
├── requirements.txt
└── .env.example
```

## Notes

- Re-uploading the same year requires confirmation (overwrite).
- Large PDFs are processed in batches to stay within context limits.
- Comparison results are cached in SQLite so you can revisit them without re-running agents.
- Typical run time: 1–3 minutes per comparison depending on PDF size.

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `GEMINI_API_KEY is not configured` | Set the key in `.env` and restart the backend |
| `Could not extract text from PDF` | Ensure the PDF has a text layer (not a scanned image-only PDF) |
| Backend not reachable in UI | Confirm `uvicorn` is running on port 8000 |
| Upload fails with 409 | A document for that year already exists; confirm overwrite in the UI |
