# XYJ Group13 AI Console

An independent AI operations console for the XYJ group project.

## Features

- Operations overview dashboard
- Risk alerts center
- AI analysis assistant for platform operations questions

## Run

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8090
```

Then open:

```text
http://127.0.0.1:8090
```

## Notes

- This project is read-only to the business database.
- It does not modify `XYJ-group13-server` or `XYJ-group13-mobile`.
- Default AI provider is a local mock summarizer for demo safety.
