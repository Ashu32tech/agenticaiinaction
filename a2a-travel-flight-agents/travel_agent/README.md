# Travel Agent

This client creates a natural-language flight request and sends it to the flight agent over the A2A HTTP endpoint.

## Run on Windows

First start the flight agent in the other terminal, then run:

```powershell
cd D:\aiInAction\new-agents\agenticaiinaction\a2a-travel-flight-agents\travel_agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -c "from pathlib import Path; from dotenv import load_dotenv; load_dotenv(dotenv_path=r'D:\aiInAction\.env'); print('Loaded .env:', Path(r'D:\aiInAction\.env').exists()); print('API key loaded:', bool(__import__('os').getenv('OPENAI_API_KEY'))); print('Model loaded:', __import__('os').getenv('OPENAI_MODEL'))"
python client.py
```

Make sure your `.env` file exists at `D:\aiInAction\.env` and contains:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

The script sends a request like:

```text
Find me flights from Delhi to Mumbai on 2026-09-15
```

It prints the response returned by the flight agent.
