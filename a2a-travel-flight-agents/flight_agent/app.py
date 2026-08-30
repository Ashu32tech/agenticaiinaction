import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

load_dotenv(dotenv_path=str(Path(r"D:\aiInAction\.env")))

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - dependency may not be installed yet
    OpenAI = None

app = FastAPI(title="Flight Agent - A2A Server")


class FlightAgent:
    def __init__(self):
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def _client(self):
        if OpenAI is None:
            raise RuntimeError("OpenAI SDK is not installed. Install the project requirements.")
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set. Add it before starting the server.")
        return OpenAI(api_key=api_key)

    def parse_search_request(self, query: str):
        response = self._client().chat.completions.create(
            model=self.model,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a flight search assistant. Extract source, destination, and date from the user request. "
                        "Reply with valid JSON only and keep keys exactly: source, destination, date."
                    ),
                },
                {"role": "user", "content": query},
            ],
            temperature=0,
        )
        content = response.choices[0].message.content or "{}"
        return self._extract_json_object(content)

    def _extract_json_object(self, text: str):
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group(0))
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                pass

        return {}


class A2AMessage(BaseModel):
    message_id: str
    sender: str
    receiver: str
    task: str
    parameters: dict


flight_agent = FlightAgent()


def _extract_json_object(text: str):
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group(0))
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

    return {}


def _parse_flight_query_with_llm(query: str):
    if OpenAI is None:
        raise RuntimeError("OpenAI SDK is not installed. Install the requirements first.")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set.")

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract flight search parameters from a natural language request. "
                    "Return a JSON object with exactly these keys: source, destination, date. "
                    "Use city names without extra text and ISO date format YYYY-MM-DD when possible."
                ),
            },
            {
                "role": "user",
                "content": query,
            },
        ],
        temperature=0,
    )

    message_content = response.choices[0].message.content
    extracted = _extract_json_object(message_content or "{}")
    return extracted


def _fallback_extract_from_text(query: str):
    normalized = query.strip()

    source_match = re.search(r"from\s+([A-Za-z][A-Za-z\s]+?)(?:\s+to\s+|\s+on\s+|$)", normalized, re.IGNORECASE)
    destination_match = re.search(r"to\s+([A-Za-z][A-Za-z\s]+?)(?:\s+on\s+|\s+for\s+|$)", normalized, re.IGNORECASE)
    date_match = re.search(r"(\d{4}-\d{2}-\d{2}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", normalized)

    source = source_match.group(1).strip() if source_match else None
    destination = destination_match.group(1).strip() if destination_match else None
    date = date_match.group(1).strip() if date_match else None

    return {
        "source": source,
        "destination": destination,
        "date": date,
    }


def _resolve_flight_search_parameters(parameters: dict):
    if parameters.get("source") and parameters.get("destination"):
        return {
            "source": str(parameters["source"]).strip(),
            "destination": str(parameters["destination"]).strip(),
            "date": str(parameters.get("date") or "").strip() or None,
        }

    query = parameters.get("query") or parameters.get("text") or parameters.get("request")
    if query:
        try:
            extracted = flight_agent.parse_search_request(str(query))
        except Exception:
            extracted = {}

        fallback = _fallback_extract_from_text(str(query))
        source = extracted.get("source") or fallback.get("source")
        destination = extracted.get("destination") or fallback.get("destination")
        date = extracted.get("date") or fallback.get("date")

        if source and destination:
            return {
                "source": str(source).strip(),
                "destination": str(destination).strip(),
                "date": str(date).strip() if date else None,
            }

    raise ValueError("Flight search requires a source, destination, and date or a natural-language query.")


@app.get("/health")
def health():
    return {"status": "ok", "agent": "flight-agent"}


@app.post("/a2a")
async def a2a_endpoint(message: A2AMessage):
    if message.task != "search_flights":
        return {
            "message_id": message.message_id,
            "sender": "flight-agent",
            "receiver": message.sender,
            "status": "failed",
            "error": "Unknown task",
        }

    try:
        params = _resolve_flight_search_parameters(message.parameters)
    except ValueError as exc:
        return {
            "message_id": message.message_id,
            "sender": "flight-agent",
            "receiver": message.sender,
            "status": "failed",
            "error": str(exc),
        }

    source = params["source"]
    destination = params["destination"]
    date = params.get("date") or "2026-09-15"

    flights = [
        {
            "flight": "AI101",
            "airline": "Air India",
            "source": source,
            "destination": destination,
            "date": date,
            "price": 8500,
        },
        {
            "flight": "6E203",
            "airline": "IndiGo",
            "source": source,
            "destination": destination,
            "date": date,
            "price": 7200,
        },
    ]

    return {
        "message_id": message.message_id,
        "sender": "flight-agent",
        "receiver": message.sender,
        "status": "completed",
        "result": flights,
    }
