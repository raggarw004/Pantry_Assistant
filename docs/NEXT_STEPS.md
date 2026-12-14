# Roadmap

1. Replace ephemeral SQLite with persistent database and isolate data per user.
2. Add secure authentication and Alexa account linking.
3. Record each consumption event with timestamp, item, quantity and user ID.
4. Create training dataset using only past events to avoid data leakage.
5. Compare naive average-use baseline with a trained model (e.g. regression), using time-based validation and MAE.
6. Add low-stock reminders, configurable lead time and model confidence.
7. Optionally integrate SendGrid inbound receipt parsing after DNS/domain verification and privacy review.
8. Add privacy policy, account deletion flow, security checks, and Alexa certification tests.

Keep cloud service budgets and billing alerts enabled; free tiers have limits.
