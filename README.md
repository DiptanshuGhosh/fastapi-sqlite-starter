# RelayMesh starter

Offline emergency reporting API (FastAPI + SQLite). One node, no internet needed once installed.

## Run

Needs Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install fastapi uvicorn
STAFF_PIN=change-me uvicorn main:app --host 0.0.0.0 --port 8000
```

PowerShell: run `$env:STAFF_PIN="change-me"`, then the `uvicorn` command.

API docs are at http://localhost:8000/docs. That page loads its scripts from the internet, so use curl when offline.

## Try it

```bash
curl -X POST localhost:8000/reports -H "Content-Type: application/json" \
  -d '{"id":"7b0c7a52-3f1e-4d5a-9c43-0e6a1b2c3d4e","kind":"sos","severity":3,"people":2,"landmark":"Blue water tank"}'

curl localhost:8000/reports/CODE

curl localhost:8000/staff/reports -H "X-Staff-Pin: change-me"

curl -X PATCH localhost:8000/staff/reports/CODE -H "X-Staff-Pin: change-me" \
  -H "Content-Type: application/json" -d '{"status":"assigned"}'
```

## Not included yet

- Survivor form and staff dashboard pages
- Field-to-Command forwarding
- Rate limiting
