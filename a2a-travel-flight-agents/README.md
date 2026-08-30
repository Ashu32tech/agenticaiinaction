# A2A Travel Agent <-> Flight Agent Demo

This project shows two AI agents talking to each other:

- Travel agent creates a flight request
- Flight agent parses the request with an LLM and returns flight options

## Architecture

User -> Travel Agent -> A2A HTTP/JSON -> Flight Agent -> flight data

## Data flow

1. The user asks for a flight, for example: "Find me flights from Delhi to Mumbai on 2026-09-15".
2. The travel client builds a request payload and sends it to the flight agent over HTTP.
3. The flight server receives the A2A message and reads the `query` field.
4. The flight agent's `FlightAgent` class calls the LLM to extract `source`, `destination`, and `date`.
5. If the LLM fails, the code falls back to regex parsing.
6. The server builds a list of mock flight offers and returns them in JSON.
7. The travel client prints the returned flights for the user.

## Sequence diagram

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant TravelAgent as Travel Agent
    participant FlightAgent as Flight Agent
    participant LLM as OpenAI LLM

    User->>TravelAgent: "Find flights from Delhi to Mumbai on 2026-09-15"
    TravelAgent->>FlightAgent: POST /a2a with task=search_flights
    FlightAgent->>LLM: Extract source, destination, date from query
    LLM-->>FlightAgent: { source: "Delhi", destination: "Mumbai", date: "2026-09-15" }
    FlightAgent->>TravelAgent: JSON flight results
    TravelAgent-->>User: Print AI101 / 6E203 flight offers
```

## Project folders

- `flight_agent/` - FastAPI server and flight agent
- `travel_agent/` - Python client that sends the request

## Step-by-step: run it on Windows

### 1) Open a terminal in the project root

```powershell
cd d:\aiInAction\new-agents\agenticaiinaction\a2a-travel-flight-agents
```

### 2) Create and activate the virtual environment for the flight agent

```powershell
cd flight_agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3) Install dependencies and load the .env file manually

```powershell
pip install -r requirements.txt
python -c "from pathlib import Path; from dotenv import load_dotenv; load_dotenv(dotenv_path=r'D:\aiInAction\.env'); print('Loaded .env:', Path(r'D:\aiInAction\.env').exists()); print('API key loaded:', bool(__import__('os').getenv('OPENAI_API_KEY'))); print('Model loaded:', __import__('os').getenv('OPENAI_MODEL'))"
```

Your `.env` file should exist at `D:\aiInAction\.env` and contain:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

### 4) Start the flight agent server

```powershell
cd d:\aiInAction\new-agents\agenticaiinaction\a2a-travel-flight-agents\flight_agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -c "from pathlib import Path; from dotenv import load_dotenv; load_dotenv(dotenv_path=r'D:\aiInAction\.env'); print('Loaded .env:', Path(r'D:\aiInAction\.env').exists()); print('API key loaded:', bool(__import__('os').getenv('OPENAI_API_KEY'))); print('Model loaded:', __import__('os').getenv('OPENAI_MODEL'))"
uvicorn app:app --host 0.0.0.0 --port 8001
```

Keep this terminal open.

### 5) Open a second terminal for the travel agent

```powershell
cd d:\aiInAction\new-agents\agenticaiinaction\a2a-travel-flight-agents\travel_agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 6) Install dependencies and load the .env file there too

```powershell
pip install -r requirements.txt
python -c "from pathlib import Path; from dotenv import load_dotenv; load_dotenv(dotenv_path=r'D:\aiInAction\.env'); print('Loaded .env:', Path(r'D:\aiInAction\.env').exists()); print('API key loaded:', bool(__import__('os').getenv('OPENAI_API_KEY'))); print('Model loaded:', __import__('os').getenv('OPENAI_MODEL'))"
```

### 7) Run the travel client

```powershell
python client.py
```

## Quick copy-paste: server + client

```powershell
# Terminal 1: start the server
cd D:\aiInAction\new-agents\agenticaiinaction\a2a-travel-flight-agents\flight_agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -c "from pathlib import Path; from dotenv import load_dotenv; load_dotenv(dotenv_path=r'D:\aiInAction\.env'); print('Loaded .env:', Path(r'D:\aiInAction\.env').exists()); print('API key loaded:', bool(__import__('os').getenv('OPENAI_API_KEY'))); print('Model loaded:', __import__('os').getenv('OPENAI_MODEL'))"
uvicorn app:app --host 0.0.0.0 --port 8001
```

```powershell
# Terminal 2: run the client
cd D:\aiInAction\new-agents\agenticaiinaction\a2a-travel-flight-agents\travel_agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -c "from pathlib import Path; from dotenv import load_dotenv; load_dotenv(dotenv_path=r'D:\aiInAction\.env'); print('Loaded .env:', Path(r'D:\aiInAction\.env').exists()); print('API key loaded:', bool(__import__('os').getenv('OPENAI_API_KEY'))); print('Model loaded:', __import__('os').getenv('OPENAI_MODEL'))"
python client.py
```

## Expected output

The client should call the flight agent and print something like:

```text
Response from Flight Agent:
AI101 | Air India | Delhi -> Mumbai | ₹8500
6E203 | IndiGo | Delhi -> Mumbai | ₹7200
```

## Optional: test the server directly

You can also call the API manually with a natural-language query:

```powershell
curl -X POST http://localhost:8001/a2a -H "Content-Type: application/json" -d "{\"message_id\":\"1\",\"sender\":\"travel-agent\",\"receiver\":\"flight-agent\",\"task\":\"search_flights\",\"parameters\":{\"query\":\"Find me flights from Delhi to Mumbai on 2026-09-15\"}}"
```

## Important notes

- The OpenAI API key must be set in each terminal session before starting the app.
- If the LLM call fails, the app falls back to a simple text parser so the agent still works.
- This is an educational A2A-style demo, not a full production airline booking system.
