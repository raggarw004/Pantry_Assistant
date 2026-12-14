# Pantry Assistant — reproducible starter project

**Important:** This is a newly written starter based on the project described in our conversation. It is **not** a copy of your original files or a claim that your prior ML model, email receipt parser, authentication, or Alexa certification are implemented.

## Included
- FastAPI CRUD endpoints for pantry items
- SQLite storage (for local development)
- Simple daily-consumption forecast and expiry suggestions (rule-based, **not trained ML**)
- Example Alexa custom skill interaction model and AWS Lambda handler
- Dockerfile, tests, sample environment settings, deployment notes

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs

## Try it
```bash
curl -X POST http://127.0.0.1:8000/items -H 'Content-Type: application/json' -d '{"name":"Milk","quantity":1,"unit":"cartons","daily_use":0.2}'
curl http://127.0.0.1:8000/recommendations?days_ahead=5
```

## Tests
```bash
pytest -q
```

## Cloud Run
```bash
gcloud run deploy grocery-predictor-api --source . --region us-east4 --allow-unauthenticated
```
This example uses `/tmp/pantry.db`, which is **ephemeral** on Cloud Run: it will be lost on instance restart and will not be shared across instances. For production, replace SQLite with persistent Cloud SQL/Firestore or another managed store. Do not expose personal pantry data via unauthenticated endpoints in production. Configure access control and per-user storage first.

## Alexa setup
1. Create a Custom Alexa skill in the Alexa Developer Console.
2. Set invocation name to `pantry assistant`.
3. Paste `alexa/interaction-model.json` into the JSON Editor and build the model.
4. Create an AWS Lambda Python function with `alexa/lambda_function.py`.
5. Set Lambda environment variable `API_BASE_URL` to the HTTPS Cloud Run URL.
6. Set the skill endpoint to the Lambda ARN and configure the appropriate Alexa trigger/permissions.
7. Test the two intents in the developer console.

## ML status
`GET /recommendations` currently computes `quantity / daily_use` as an easy-to-explain baseline. This is **not machine learning**. A real ML extension would collect dated consumption events, build time-based features, split training/test sets chronologically, compare a regression/forecast model against this baseline, and report MAE before deploying predictions.

## Not yet implemented
- Trained ML model or training dataset
- Receipt parsing via SendGrid
- Auth0 account linking and user-level access
- Persistent cloud storage
- Production security, privacy policy, and certification readiness

See `docs/ARCHITECTURE.md` and `docs/NEXT_STEPS.md`.
