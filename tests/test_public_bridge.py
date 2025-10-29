import os
import sys
import asyncio
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.common.public_bridge import app


client = TestClient(app)


def test_healthz():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_chat_no_signature():
    with patch.dict(os.environ, {}, clear=True):
        response = client.post("/chat", json={"text": "Hello"})
        assert response.status_code == 200


def test_chat_with_signature():
    with patch.dict(os.environ, {"CHAT_PROTOCOL_SECRET": "test_secret"}):
        payload = {"text": "Hello"}
        
        import hmac
        import hashlib
        import json
        
        body = json.dumps(payload).encode()
        sig = hmac.new(
            b"test_secret",
            body,
            hashlib.sha256
        ).hexdigest()
        
        response = client.post(
            "/chat",
            json=payload,
            headers={"X-Chat-Sig": sig}
        )
        assert response.status_code == 200


def test_chat_with_invalid_signature():
    with patch.dict(os.environ, {"CHAT_PROTOCOL_SECRET": "test_secret"}):
        response = client.post(
            "/chat",
            json={"text": "Hello"},
            headers={"X-Chat-Sig": "invalid_sig"}
        )
        assert response.status_code == 401


def test_chat_missing_text():
    response = client.post("/chat", json={})
    assert response.status_code == 400


if __name__ == "__main__":
    pytest.main([__file__])