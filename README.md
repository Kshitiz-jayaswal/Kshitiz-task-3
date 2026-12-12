# Quests FastAPI Backend

Small FastAPI backend implementing `POST /quests` and `GET /quests/{quest_id}` with hearts validation (`1–3`), `404` responses for unknown IDs, an interactive frontend tester, and automated tests.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Run the Server (with Interactive Frontend)

```bash
.venv/bin/uvicorn main:app --reload
```

- **Frontend Tester:** http://127.0.0.1:8000/
- **Swagger Docs:** http://127.0.0.1:8000/docs

## Explicit CLI Test Commands (`curl`)

1. **Create a valid quest (`POST /quests`, hearts = 2 -> `201 Created`):**
   ```bash
   curl -i -X POST http://127.0.0.1:8000/quests \
     -H "Content-Type: application/json" \
     -d '{"title": "Slay the Bug", "description": "Fix the login flow", "hearts": 2}'
   ```

2. **Test invalid hearts (`POST /quests`, hearts = 4 -> `422 Unprocessable Content`):**
   ```bash
   curl -i -X POST http://127.0.0.1:8000/quests \
     -H "Content-Type: application/json" \
     -d '{"title": "Too Hard", "hearts": 4}'
   ```

3. **Fetch the created quest (`GET /quests/1` -> `200 OK`):**
   ```bash
   curl -i http://127.0.0.1:8000/quests/1
   ```

4. **Fetch an unknown quest ID (`GET /quests/999` -> `404 Not Found`):**
   ```bash
   curl -i http://127.0.0.1:8000/quests/999
   ```

## Run Automated Tests

```bash
.venv/bin/pytest -v
```

