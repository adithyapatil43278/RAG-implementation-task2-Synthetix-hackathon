from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import os
import faiss
import numpy as np
from .groq_client import client

from .database import save_ticket
from .embeddings import build_faiss_index, embed_texts, search_index
from .kb_loader import load_kb_articles, load_kb_metadata, save_kb_metadata
from .models import AnalysisResponse, KBArticle, Source, TicketRequest


 

@dataclass
class VectorStore:
    index: faiss.IndexFlatIP
    articles: List[KBArticle]
    embeddings: np.ndarray


def triage_ticket(ticket: TicketRequest) -> Tuple[str, str, str]:
    """
    Use GPT to classify category, urgency, and a short summary.
    """
    system_prompt = (
        "You are a customer support triage assistant. "
        "Given a ticket subject and description, you must classify it into:\n"
        "- category: must be one of: login, refund, delivery, billing, account, or other.\n"
        "'account suspension', or another concise category.\n"
        "- urgency: one of 'low', 'medium', or 'high'. Consider safety, money, "
        "and time sensitivity.\n"
        "- summary: one-sentence summary of the user problem.\n"
        "Return a JSON object with keys: category, urgency, summary."
    )

    user_content = (
        f"Subject: {ticket.subject}\n\n"
        f"Description:\n{ticket.description}\n"
    )

    completion = client.chat.completions.create(
        # model=os.getenv("GROQ_MODEL", "llama-3-70b"),
        model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
    )
    content = completion.choices[0].message.content or "{}"
    import json

    data = json.loads(content)
    category = str(data.get("category", "other"))
    urgency = str(data.get("urgency", "medium")).lower()
    if urgency not in {"low", "medium", "high"}:
        urgency = "medium"
    summary = str(data.get("summary", ticket.subject)).strip()
    return category, urgency, summary


def build_vector_store() -> VectorStore:
    """
    Build or reload the KB vector store.
    """
    # Try to load previously saved metadata to keep IDs/titles stable
    articles, has_metadata = load_kb_metadata()
    if not has_metadata or not articles:
        articles = load_kb_articles()
        save_kb_metadata(articles)

    texts = [f"{a.title}\n\n{a.content}" for a in articles]
    embeddings = embed_texts(texts)
    index, _ = build_faiss_index(embeddings)
    return VectorStore(index=index, articles=articles, embeddings=embeddings)


def retrieve_documents(
    store: VectorStore, query: str, top_k: int = 5
) -> List[Tuple[KBArticle, float]]:
    """
    Retrieve and rerank KB documents for a query.
    Returns list of (article, score) sorted by score descending.
    """
    query_emb = embed_texts([query])
    scores, indices = search_index(store.index, query_emb, top_k=top_k)
    scores = scores[0]
    indices = indices[0]

    results: List[Tuple[KBArticle, float]] = []
    for score, idx in zip(scores, indices):
        if idx < 0:
            continue
        article = store.articles[int(idx)]
        results.append((article, float(score)))

    # Reranking step (already sorted by FAISS, but sort again to be explicit)
    results.sort(key=lambda x: x[1], reverse=True)
    return results


def generate_reply(
    ticket: TicketRequest,
    category: str,
    urgency: str,
    summary: str,
    retrieved: List[Tuple[KBArticle, float]],
) -> str:
    """
    Generate a grounded reply using ONLY retrieved documents.
    """
    if not retrieved:
        return (
            "I’m unable to answer this question from the current knowledge base. "
            "Please escalate this ticket to a human support agent."
        )

    context_parts = []
    for article, score in retrieved:
        context_parts.append(
            f"[{article.id}] {article.title}\n{article.content}\n"
            f"(similarity: {score:.3f})"
        )
    context_text = "\n\n---\n\n".join(context_parts)

    system_prompt = (
        "You are a helpful customer support AI assistant.\n"
        "You MUST answer using ONLY the provided context documents.\n"
        "If the context does not contain the necessary information, you MUST say "
        "that you cannot answer and ask to escalate to a human agent.\n"
        "Do not invent policies, features, or guarantees that are not clearly "
        "supported by the context.\n"
        "Use a friendly, professional tone."
    )

    user_prompt = (
        "Customer support ticket:\n"
        f"Subject: {ticket.subject}\n"
        f"Description: {ticket.description}\n\n"
        f"Triage:\n- Category: {category}\n- Urgency: {urgency}\n"
        f"- Summary: {summary}\n\n"
        "Context documents:\n"
        f"{context_text}\n\n"
        "Answer using ONLY the provided context."
    )

    completion = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.35,
    )
    return completion.choices[0].message.content or ""


def similarity_to_confidence(similarities: List[float]) -> str:
    if not similarities:
        return "low"
    avg = float(sum(similarities) / len(similarities))
    if avg >= 0.75:
        return "high"
    if avg >= 0.45:
        return "medium"
    return "low"


def build_response(
    ticket: TicketRequest, store: VectorStore
) -> AnalysisResponse:
    category, urgency, summary = triage_ticket(ticket)

    # Use both subject and description as query
    query = f"{ticket.subject}\n\n{ticket.description}\n\nCategory: {category}"
    # retrieved = retrieve_documents(store, query=query, top_k=5)

    # similarities = [score for _, score in retrieved]
    # confidence = similarity_to_confidence(similarities)

    # draft_reply = generate_reply(ticket, category, urgency, summary, retrieved)
    retrieved = retrieve_documents(store, query=query, top_k=5)
    similarities = [score for _, score in retrieved]
    confidence = similarity_to_confidence(similarities)

    # RELEVANCE GATE
    if not similarities or max(similarities) < 0.45:
        draft_reply = (
            "I’m unable to confidently answer this question using the available "
            "knowledge base. Please escalate this ticket to a human support agent."
        )
    else:
        draft_reply = generate_reply(ticket, category, urgency, summary, retrieved)

    sources: List[Source] = []
    for article, score in retrieved:
        # Use the first 350 characters of content as snippet
        snippet = article.content[:350]
        sources.append(
            Source(
                document=article.title,
                snippet=snippet,
                score=float(score),
            )
        )

    response = AnalysisResponse(
        category=category,
        urgency=urgency,
        summary=summary,
        draft_reply=draft_reply,
        sources=sources,
        confidence=confidence,
    )

    save_ticket(
        subject=ticket.subject,
        description=ticket.description,
        category=response.category,
        urgency=response.urgency,
        summary=response.summary,
        reply=response.draft_reply,
        confidence=response.confidence,
    )

    return response
VECTOR_STORE = build_vector_store() ##
