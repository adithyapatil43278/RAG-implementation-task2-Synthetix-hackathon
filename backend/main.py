from __future__ import annotations

import logging
from typing import Any
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import get_all_tickets, init_db
from .models import AnalysisResponse, TicketRequest
from .rag_pipeline import VectorStore, build_response, build_vector_store


logger = logging.getLogger(__name__)


app = FastAPI(
    title="Customer Support AI",
    version="0.1.0",
    description="Prototype customer support AI system with RAG and ticket triage.",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


_vector_store: VectorStore | None = None


def get_vector_store() -> VectorStore:
    global _vector_store
    if _vector_store is None:
        logger.info("Building KB vector store...")
        _vector_store = build_vector_store()
        logger.info("KB vector store ready.")
    return _vector_store


VectorStoreDep = Annotated[VectorStore, Depends(get_vector_store)]


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.post(
    "/analyze_ticket",
    response_model=AnalysisResponse,
    summary="Analyze a support ticket and generate a grounded reply.",
)
def analyze_ticket(
    ticket: TicketRequest,
    store: VectorStoreDep,
) -> AnalysisResponse:
    """
    Full pipeline:
    - Triage ticket (category, urgency, summary)
    - Retrieve & rerank KB documents using embeddings and FAISS
    - Generate grounded reply using ONLY retrieved documents
    - Compute confidence based on similarity scores
    """
    return build_response(ticket, store)


@app.get("/tickets", summary="Get processed ticket history.")
def tickets() -> list[dict[str, Any]]:
    return get_all_tickets()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)

