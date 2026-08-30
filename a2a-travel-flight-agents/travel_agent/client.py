import os
import uuid
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(dotenv_path=str(Path(r"D:\aiInAction\.env")))

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover
    OpenAI = None

FLIGHT_AGENT_URL = "http://localhost:8001/a2a"


class TravelAgent:
    def __init__(self):
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def _client(self):
        if OpenAI is None:
            raise RuntimeError("OpenAI SDK is not installed. Install the project requirements.")
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set. Add it before running the travel client.")
        return OpenAI(api_key=api_key)

    def build_flight_query(self, source: str, destination: str, date: str | None = None):
        prompt = (
            f"Create a concise flight search request from {source} to {destination}. "
            "Include the date if provided and return only the final user message text."
        )
        if date:
            prompt = f"Create a concise flight search request from {source} to {destination} on {date}. Return only the final user message text."

        response = self._client().chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a travel planning assistant. Write a short natural-language flight request.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0,
        )
        return response.choices[0].message.content.strip()


travel_agent = TravelAgent()


def search_flights(source: str | None = None, destination: str | None = None, date: str | None = None, query: str | None = None):
    if query is None:
        if source is None or destination is None:
            raise ValueError("Provide either a natural-language query or both source and destination.")
        query = travel_agent.build_flight_query(source, destination, date)

    parameters = {"query": query}
    if source is not None:
        parameters["source"] = source
    if destination is not None:
        parameters["destination"] = destination
    if date is not None:
        parameters["date"] = date

    message = {
        "message_id": str(uuid.uuid4()),
        "sender": "travel-agent",
        "receiver": "flight-agent",
        "task": "search_flights",
        "parameters": parameters,
    }

    response = requests.post(FLIGHT_AGENT_URL, json=message, timeout=30)
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    result = search_flights(source="Delhi", destination="Mumbai", date="2026-09-15")

    print("\nResponse from Flight Agent:")
    for flight in result["result"]:
        print(
            f'{flight["flight"]} | {flight["airline"]} | '
            f'{flight["source"]} -> {flight["destination"]} | '
            f'₹{flight["price"]}'
        )
