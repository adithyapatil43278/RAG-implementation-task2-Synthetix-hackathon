from typing import List

from pydantic import BaseModel, Field


class TicketRequest(BaseModel):
    subject: str = Field(..., example="Issue with my recent order")
    description: str = Field(
        ...,
        example="I was charged twice for my last purchase and haven't received a confirmation email.",
    )


class Source(BaseModel):
    document: str
    snippet: str
    score: float


class AnalysisResponse(BaseModel):
    category: str
    urgency: str
    summary: str
    draft_reply: str
    sources: List[Source]
    confidence: str


class KBArticle(BaseModel):
    id: str
    title: str
    content: str

