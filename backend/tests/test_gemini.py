"""Gemini answer provider: request shape, precedence, and fallback."""
from __future__ import annotations

import pytest

from app.rag import answerer
from app.retrieval.hybrid import RetrievedChunk


def _chunks() -> list[RetrievedChunk]:
    return [
        RetrievedChunk(
            id="doc::sec",
            doc="doc",
            section="sec",
            text="Delta measures the sensitivity of option price to spot moves.",
            score=1.0,
            bm25_rank=1,
            dense_rank=1,
        )
    ]


class _FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


def _settings_with(monkeypatch, **overrides):
    settings = answerer.get_settings().model_copy(update=overrides)
    monkeypatch.setattr(answerer, "get_settings", lambda: settings)
    return settings


def test_gemini_answer_parses_response(monkeypatch):
    _settings_with(monkeypatch, gemini_api_key="test-key", anthropic_api_key=None)
    captured = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        captured["url"] = url
        captured["headers"] = headers
        captured["json"] = json
        return _FakeResponse(
            {"candidates": [{"content": {"parts": [{"text": "Delta is the slope. [1]"}]}}]}
        )

    monkeypatch.setattr(answerer.httpx, "post", fake_post)
    text, model = answerer._gemini_answer("what is delta?", _chunks())

    assert text == "Delta is the slope. [1]"
    assert model == answerer.get_settings().gemini_model
    assert captured["headers"]["x-goog-api-key"] == "test-key"
    assert "what is delta?" in captured["json"]["contents"][0]["parts"][0]["text"]
    assert "[1]" in captured["json"]["contents"][0]["parts"][0]["text"]


def test_generate_answer_prefers_gemini_when_no_anthropic_key(monkeypatch):
    _settings_with(monkeypatch, gemini_api_key="test-key", anthropic_api_key=None)
    monkeypatch.setattr(
        answerer.httpx,
        "post",
        lambda *a, **k: _FakeResponse(
            {"candidates": [{"content": {"parts": [{"text": "Gemini answer [1]"}]}}]}
        ),
    )
    text, model = answerer.generate_answer("what is delta?", _chunks())
    assert text == "Gemini answer [1]"
    assert model == answerer.get_settings().gemini_model


def test_gemini_failure_falls_back_to_extractive(monkeypatch):
    _settings_with(monkeypatch, gemini_api_key="test-key", anthropic_api_key=None)

    def boom(*a, **k):
        raise RuntimeError("rate limited")

    monkeypatch.setattr(answerer.httpx, "post", boom)
    text, model = answerer.generate_answer("what is delta?", _chunks())
    assert model == "extractive-fallback"
    assert text


def test_no_keys_stays_extractive(monkeypatch):
    _settings_with(monkeypatch, gemini_api_key=None, anthropic_api_key=None)

    def no_network(*a, **k):  # any HTTP call keyless is a bug
        raise AssertionError("no network calls expected without keys")

    monkeypatch.setattr(answerer.httpx, "post", no_network)
    _, model = answerer.generate_answer("what is delta?", _chunks())
    assert model == "extractive-fallback"
