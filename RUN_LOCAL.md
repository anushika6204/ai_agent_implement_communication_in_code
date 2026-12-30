# Run locally (Windows PowerShell)

```powershell
cd ai_agent_implement_communication_in_code
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
python -m implement_communication_in_code
python -m pytest -q
```

No API keys or external services are needed.
