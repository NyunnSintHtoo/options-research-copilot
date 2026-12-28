"""Answer generation over retrieved context.

Provider precedence: if ``ANTHROPIC_API_KEY`` is set, answers are generated
by Claude; else if ``GEMINI_API_KEY`` is set, by Gemini.  Without either key
the deterministic extractive answerer stitches the most relevant sentences
from the top chunks -- the service never crashes keyless.  All providers
receive the same retrieved chunks and the same citation instructions.
"""
from __future__ import annotations

import logging
import re

import httpx

logger = logging.getLogger(__name__)

from ..config import get_settings
from ..retrieval.embedder import tokenize
from ..retrieval.hybrid import RetrievedChunk

_SYSTEM = (
    "You are Options Research Copilot, a derivatives-education assistant. "
    "Answer using ONLY the provided context passages. Cite passages inline "
    "with [n] markers matching their numbering. If the context does not "
    "contain the answer, say so briefly. Be precise and quantitative. "
    "Write in plain sentences, with no markdown and no LaTeX."
)


def _llm_answer(query: str, chunks: list[RetrievedChunk]) -> tuple[str, str]:
    settings = get_settings()
    import anthropic

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    context = "\n\n".join(
        f"[{i + 1}] ({c.doc} / {c.section})\n{c.text}" for i, c in enumerate(chunks)
    )
    message = client.messages.create(
        model=settings.anthropic_model,
        max_tokens=700,
        system=_SYSTEM,
        messages=[
            {
                "role": "user",
                "content": f"Context passages:\n\n{context}\n\nQuestion: {query}",
            }
        ],
    )
    text = "".join(b.text for b in message.content if b.type == "text").strip()
    return text, settings.anthropic_model


_GEMINI_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def _gemini_answer(query: str, chunks: list[RetrievedChunk]) -> tuple[str, str]:
    settings = get_settings()
    context = "\n\n".join(
        f"[{i + 1}] ({c.doc} / {c.section})\n{c.text}" for i, c in enumerate(chunks)
    )
    response = httpx.post(
        _GEMINI_ENDPOINT.format(model=settings.gemini_model),
        headers={"x-goog-api-key": settings.gemini_api_key},
        json={
            "system_instruction": {"parts": [{"text": _SYSTEM}]},
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": f"Context passages:\n\n{context}\n\nQuestion: {query}"}
                    ],
                }
            ],
            "generationConfig": {
                # Gemini 2.5 models spend from the same cap on internal
                # "thinking"; keep it off so the budget goes to the answer.
                "maxOutputTokens": 1024,
                "thinkingConfig": {"thinkingLevel": "minimal"},
            },
        },
        timeout=45.0,
    )
    if response.status_code != 200:
        raise ValueError(f"gemini http {response.status_code}: {response.text[:300]}")
    data = response.json()
    candidates = data.get("candidates") or []
    if not candidates:
        raise ValueError(f"gemini returned no candidates: {str(data)[:300]}")
    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(part.get("text", "") for part in parts).strip()
    if not text:
        raise ValueError(f"gemini returned no text: {str(candidates[0])[:300]}")
    return text, settings.gemini_model


_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")


def _extractive_answer(query: str, chunks: list[RetrievedChunk]) -> tuple[str, str]:
    """Deterministic fallback: rank sentences from the top chunks by query
    term overlap and stitch the best ones with citations."""
    q_terms = set(tokenize(query))
    scored: list[tuple[float, int, str]] = []
    for i, chunk in enumerate(chunks[:3]):
        for sent in _SENT_SPLIT.split(chunk.text):
            s_terms = set(tokenize(sent))
            if not s_terms:
                continue
            overlap = len(q_terms & s_terms) / (len(q_terms) or 1)
            density = len(q_terms & s_terms) / len(s_terms)
            score = overlap + 0.3 * density
            if score > 0:
                scored.append((score, i, sent.strip()))
    scored.sort(key=lambda x: -x[0])

    picked: list[tuple[int, str]] = []
    seen: set[str] = set()
    for score, idx, sent in scored:
        key = sent[:60].lower()
        if key in seen:
            continue
        seen.add(key)
        picked.append((idx, sent))
        if len(picked) >= 4:
            break

    if not picked:
        return (
            "I could not find a confident answer in the corpus for that question. "
            "Try rephrasing with options/derivatives terminology.",
            "extractive-fallback",
        )

    picked.sort(key=lambda x: x[0])
    body = " ".join(f"{sent} [{idx + 1}]" for idx, sent in picked)
    return body, "extractive-fallback"


def generate_answer(query: str, chunks: list[RetrievedChunk]) -> tuple[str, str]:
    """Returns (answer_text, model_name)."""
    settings = get_settings()
    if settings.anthropic_api_key:
        try:
            return _llm_answer(query, chunks)
        except Exception:
            logger.warning("anthropic answer failed; trying next provider", exc_info=True)
    if settings.gemini_api_key:
        try:
            return _gemini_answer(query, chunks)
        except Exception:
            logger.warning("gemini answer failed; using extractive fallback", exc_info=True)
    return _extractive_answer(query, chunks)
