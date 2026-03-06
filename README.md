# Customer Support AI (RAG) - FastAPI + React

Customer support assistant that:

- triages incoming tickets (`category`, `urgency`, `summary`)
- retrieves relevant KB chunks with embeddings + FAISS
- drafts grounded replies from retrieved context
- stores every processed ticket in SQLite
- shows ticket history in the web UI

## Tech Stack

- Backend: FastAPI, SQLite, sentence-transformers, FAISS
- LLM adapter: Groq-compatible client (`backend/groq_client.py`)
- Frontend: React + Vite + TailwindCSS

## Project Structure

```text
backend/
   main.py              # FastAPI app + API routes
   rag_pipeline.py      # triage -> retrieve -> reply -> confidence
   database.py          # SQLite init/save/read helpers
   models.py            # Pydantic models
   embeddings.py        # embedding model + FAISS helpers
   kb_loader.py         # KB file loading and chunking
   kb/                  # KB source text files
   kb_metadata.json     # cached KB chunk metadata
   tickets.db           # SQLite ticket history (created/used at runtime)

frontend/
   src/
      App.jsx
      TicketForm.jsx
      AnalysisPanel.jsx
      ReplyPanel.jsx
      SourcesPanel.jsx
      TicketHistoryPanel.jsx
```

## Prerequisites

- Python 3.11+ recommended
- Node.js 18+ and npm
- A Groq API key (`GROQ_API_KEY`)

## Backend Setup

From repository root:

```bash
python -m venv hack_venv
hack_venv\Scripts\activate
pip install -r requirements.txt
```

Set environment variables (PowerShell example):

```powershell
$env:GROQ_API_KEY="your_groq_api_key"
# Optional overrides
$env:GROQ_MODEL="llama-3.1-8b-instant"
$env:GROQ_API_URL="https://api.groq.com/openai/v1/chat/completions"
```

Or use a `.env` file in the project root (loaded by `python-dotenv` via `backend/groq_client.py`):

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.1-8b-instant
```

Run the backend:

```bash
uvicorn backend.main:app --reload
```

What happens on startup:

- `init_db()` ensures `backend/tickets.db` and table `tickets` exist
- KB files are loaded from `backend/kb/` (seeded with defaults if missing)
- vector store is built for retrieval

## Frontend Setup

From repository root:

```bash
cd frontend
npm install
npm run dev
```

Optional frontend env (`frontend/.env`):

```env
VITE_API_BASE_URL=http://localhost:8000
```

Default frontend URL: `http://localhost:5173`

## API Endpoints

### `GET /health`

Simple status check.

### `POST /analyze_ticket`

Request body:

```json
{
   "subject": "Refund not received",
   "description": "I cancelled last week and still don't see the refund."
}
```

Response shape:

```json
{
   "category": "refund",
   "urgency": "medium",
   "summary": "...",
   "draft_reply": "...",
   "sources": [
      {
         "document": "Handling Refund Requests",
         "snippet": "...",
         "score": 0.73
      }
   ],
   "confidence": "medium"
}
```

### `GET /tickets`

Returns processed ticket history from SQLite ordered by newest first (`created_at DESC`).

Example:

```json
[
   {
      "id": 1,
      "subject": "Refund not received",
      "description": "...",
      "category": "refund",
      "urgency": "medium",
      "summary": "...",
      "reply": "...",
      "confidence": "high",
      "created_at": "2026-03-06 12:34:56"
   }
]
```

## How the Pipeline Works

1. Triage
2. Retrieve top KB chunks with FAISS
3. Generate grounded reply from retrieved context only
4. Compute confidence from similarity scores
5. Save ticket + output fields to SQLite (`save_ticket`)
6. Return API response

## Frontend Behavior

- `Analyze Ticket` sends data to `POST /analyze_ticket` and renders analysis/reply/sources.
- `View History` calls `GET /tickets`, auto-scrolls to the history panel, and renders stored tickets in a scrollable list.

## SQLite Schema

`backend/database.py` initializes this table:

```sql
CREATE TABLE IF NOT EXISTS tickets (
   id INTEGER PRIMARY KEY AUTOINCREMENT,
   subject TEXT,
   description TEXT,
   category TEXT,
   urgency TEXT,
   summary TEXT,
   reply TEXT,
   confidence TEXT,
   created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Quick Manual API Checks

```powershell
Invoke-RestMethod -Uri http://localhost:8000/health -Method Get
```

```powershell
Invoke-RestMethod -Uri http://localhost:8000/tickets -Method Get | ConvertTo-Json -Depth 5
```

## Troubleshooting

- `Unable to connect to the remote server` on API calls:
   - ensure backend is running: `uvicorn backend.main:app --reload`
   - verify URL is `http://localhost:8000`
- Empty history list:
   - submit at least one ticket through `POST /analyze_ticket`
   - then call `GET /tickets` or click `View History` in UI

