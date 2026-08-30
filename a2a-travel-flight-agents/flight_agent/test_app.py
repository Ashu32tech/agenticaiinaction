from fastapi.testclient import TestClient

import app as app_module

client = TestClient(app_module.app)


def test_search_flights_parses_natural_language_query(monkeypatch):
    class FakeResponse:
        def __init__(self, content):
            self.content = content

    class FakeCompletions:
        def create(self, **kwargs):
            return FakeResponse('{"source": "Delhi", "destination": "Mumbai", "date": "2026-09-15"}')

    class FakeOpenAI:
        def __init__(self, *args, **kwargs):
            self.chat = type("Chat", (), {"completions": FakeCompletions()})()

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(app_module, "OpenAI", FakeOpenAI)

    response = client.post(
        "/a2a",
        json={
            "message_id": "msg-123",
            "sender": "travel-agent",
            "receiver": "flight-agent",
            "task": "search_flights",
            "parameters": {
                "query": "Find me flights from Delhi to Mumbai on 2026-09-15"
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "completed"
    assert payload["result"][0]["source"] == "Delhi"
    assert payload["result"][0]["destination"] == "Mumbai"
    assert payload["result"][0]["date"] == "2026-09-15"
