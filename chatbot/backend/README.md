# EstateIQ Django API

The Django REST API provides property price estimates and Gemini-powered chat grounded in the property dataset sent by the frontend.

## Setup

From `chatbot\backend`, create or edit `.env` and add your Gemini API key:

```powershell
# .env
DJANGO_SECRET_KEY=your-random-django-secret
GEMINI_API_KEY=your-gemini-api-key

python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

Generate the Django secret with `python -c "import secrets; print(secrets.token_urlsafe(50))"` and set it as `DJANGO_SECRET_KEY`. The backend loads values from `.env` at startup. `.env` is ignored by Git; do not commit it or put the API key in frontend code or a `VITE_` variable. `GEMINI_MODEL` optionally selects the Gemini model; it defaults to `gemini-3.8-flash`. If that model returns a temporary 503 unavailable error, the backend makes one attempt with `GEMINI_FALLBACK_MODEL`, which defaults to `gemini-3-flash-preview`. Set `GEMINI_FALLBACK_MODEL` to an empty value to disable fallback. `CORS_ALLOWED_ORIGINS` is a comma-separated list and defaults to the local Vite origins.

## Endpoints

- `POST /api/chat/` accepts `message`, `dataset`, and optional recent `history`. Each dataset row must contain `year`, `area`, `avgPrice`, `demand`, `avgSize`, and `transactions`. Requests are limited to 2,000 rows, 12 history messages, and 4,000 characters per question. Successful responses have the shape `{"reply": "..."}`. Invalid requests return `400`; missing Gemini configuration returns `503`; provider failures return `502`.
- `POST /api/analyze/` estimates a property price from `area`, `bedrooms`, and `location_factor`.

The chat endpoint does not persist the uploaded dataset. It uses the supplied recent turns for follow-up questions and stores only the question and generated reply in `QueryHistory`.

## Tests

```powershell
python manage.py test api
```
