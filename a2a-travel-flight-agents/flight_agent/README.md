# Flight Agent

This is the flight agent server. It receives a travel request, uses an LLM to parse the natural-language query, and returns flight options.

## Run on Windows

```powershell
cd D:\aiInAction\new-agents\agenticaiinaction\a2a-travel-flight-agents\flight_agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -c "from pathlib import Path; from dotenv import load_dotenv; load_dotenv(dotenv_path=r'D:\aiInAction\.env'); print('Loaded .env:', Path(r'D:\aiInAction\.env').exists()); print('API key loaded:', bool(__import__('os').getenv('OPENAI_API_KEY'))); print('Model loaded:', __import__('os').getenv('OPENAI_MODEL'))"
uvicorn app:app --host 0.0.0.0 --port 8001
```

Your `.env` should exist at `D:\aiInAction\.env` and contain:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

Then test the health endpoint:

```powershell
curl http://localhost:8001/health
```

A2A endpoint:
http://localhost:8001/a2a
