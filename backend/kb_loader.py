from __future__ import annotations

import json
from pathlib import Path
from typing import List, Tuple

from .models import KBArticle


# Backend directory
ROOT_DIR = Path(__file__).resolve().parent

# KB folder inside backend
KB_DIR = ROOT_DIR / "kb"

# Metadata file
KB_METADATA_PATH = ROOT_DIR / "kb_metadata.json"


def chunk_text(text: str, chunk_size: int = 250, overlap: int = 50) -> List[str]:
    """
    Split text into overlapping word-based chunks.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")
    if overlap < 0:
        raise ValueError("overlap must be >= 0")
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    words = text.split()
    if not words:
        return []

    step = chunk_size - overlap
    chunks: List[str] = []

    for start in range(0, len(words), step):
        end = start + chunk_size
        chunk_words = words[start:end]
        if not chunk_words:
            break

        chunks.append(" ".join(chunk_words))

        # Stop once we have produced the chunk that reaches the end.
        if end >= len(words):
            break

    return chunks


def kb_files_exist() -> bool:
    return KB_DIR.exists() and len(list(KB_DIR.glob("*.txt"))) >= 5


def generate_kb_if_needed() -> None:
    """
    Create the knowledge base if it does not exist.
    """

    if kb_files_exist():
        return

    KB_DIR.mkdir(parents=True, exist_ok=True)

    articles = [

        KBArticle(
            id="login",
            title="Resolving Login Issues",
            content=(
                "If a customer cannot log into their account, first verify that the email "
                "address and password are correct. Ask the customer to try the 'Forgot "
                "Password' option to reset their password. Ensure caps lock is not enabled "
                "and suggest clearing browser cache or trying an incognito window. If login "
                "attempts fail repeatedly, the account may be temporarily locked for security "
                "reasons. In that case, guide the user through identity verification and "
                "restore account access."
            ),
        ),

        KBArticle(
            id="refund",
            title="Handling Refund Requests",
            content=(
                "Customers may request refunds within 30 days of purchase depending on "
                "company policy. Verify the purchase date and payment method before "
                "processing the request. If the refund is eligible, initiate it through the "
                "billing system and inform the customer of the processing time. If the "
                "purchase is not refundable, clearly explain the refund policy and provide "
                "alternative solutions such as store credit if applicable."
            ),
        ),

        KBArticle(
            id="delivery",
            title="Handling Delivery Delays",
            content=(
                "If a customer reports that their order has not arrived, first check the "
                "tracking information. If the package is still in transit, provide the "
                "updated estimated delivery date. If the shipment has not moved for several "
                "days, contact the shipping carrier to investigate the issue. If the package "
                "is confirmed lost, offer either a replacement shipment or a refund."
            ),
        ),

        KBArticle(
            id="billing",
            title="Resolving Billing Issues",
            content=(
                "Billing issues may include duplicate charges, unexpected subscription "
                "renewals, or incorrect invoices. Review the customer's billing history to "
                "identify the problem. If a duplicate charge occurred, initiate a refund "
                "immediately. If the charge is valid, explain the billing cycle and "
                "subscription details clearly to the customer."
            ),
        ),

        KBArticle(
            id="account",
            title="Account Management and Suspension",
            content=(
                "Customers may contact support regarding account suspension or profile "
                "changes. Verify the customer's identity before making any account "
                "modifications. If the account was suspended due to suspicious activity, "
                "guide the user through the verification process required to restore "
                "access. Encourage users to update their passwords and enable additional "
                "security features if available."
            ),
        ),
    ]

    for article in articles:

        file_path = KB_DIR / f"{article.id}.txt"

        with file_path.open("w", encoding="utf-8") as f:
            f.write(f"{article.title}\n\n{article.content}")


def load_kb_articles() -> List[KBArticle]:
    """
    Load KB articles from text files and split each file into chunks.
    """

    generate_kb_if_needed()

    articles: List[KBArticle] = []

    for path in KB_DIR.glob("*.txt"):

        with path.open("r", encoding="utf-8") as f:
            text = f.read().strip()

        if not text:
            continue

        lines = text.splitlines()

        title = lines[0].strip()
        content = "\n".join(lines[1:]).strip()

        if not content:
            continue

        chunks = chunk_text(content)

        for idx, chunk in enumerate(chunks):
            articles.append(
                KBArticle(
                    id=f"{path.stem}_{idx}",
                    title=title,
                    content=chunk,
                )
            )

    return articles


def save_kb_metadata(articles: List[KBArticle]) -> None:

    data = [
        {"id": a.id, "title": a.title, "content": a.content}
        for a in articles
    ]

    with KB_METADATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_kb_metadata() -> Tuple[List[KBArticle], bool]:

    if not KB_METADATA_PATH.exists():
        return [], False

    with KB_METADATA_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)

    articles = [
        KBArticle(
            id=item["id"],
            title=item["title"],
            content=item["content"],
        )
        for item in data
    ]

    return articles, True