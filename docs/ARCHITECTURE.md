# Architecture

Alexa voice -> Alexa Custom Skill -> AWS Lambda handler -> HTTPS FastAPI on Cloud Run -> pantry database.

The API provides `/health`, `/items`, `/items/{name}/use`, and `/recommendations`.

Current recommendations are a rule-based baseline: estimated days left = quantity / daily_use, plus expiration date alerts. This is useful for collecting data and validating behavior before adding ML.

**Production design:** Alexa account linking -> authenticated API -> user-specific persistent storage -> logged consumption events -> feature generation -> evaluated forecasting model -> recommendations. Add receipt parsing only after inbound email verification, user consent, and robust parsing tests.
