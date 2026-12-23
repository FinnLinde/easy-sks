# Easy SKS

Open-source study app for the German *Sportküstenschifferschein* (SKS) maritime
certificate. It bundles a flashcard system with FSRS spaced repetition,
full exam simulations, navigation-task practice, and optional AI-assisted
answer grading and audio transcription.

The app is designed to run **locally**: clone the repo, start a single
`docker compose` stack, and study in your browser.

## Quick start

Prerequisites: Docker and Docker Compose.

```bash
git clone https://github.com/FinnLinde/easy-sks.git
cd easy-sks
cp .env.example .env
docker compose up --build
```

Then open <http://localhost:3000>. The first run will:

- start a PostgreSQL container,
- run the database migrations,
- seed the bundled SKS card and navigation catalogues,
- start the FastAPI backend on `:8000` and the Next.js frontend on `:3000`.

The app works fully offline — no account, no login, no external services
required.

## Security

Easy SKS has **no authentication** and is meant for a single user on their own
machine. Docker Compose therefore binds all ports to `127.0.0.1`, and the API
only accepts requests for the hosts in `APP_ALLOWED_HOSTS` and writes from the
origins in `APP_CORS_ORIGINS`. Do not expose the app to the internet or an
untrusted network.

## Enabling AI features

By default Easy SKS evaluates answers with a built-in heuristic. If you supply
an OpenAI API key on the in-app **Settings** page, the following features are
upgraded to AI:

- **Answer grading** during study and exam sessions (uses an OpenAI chat
  model, default `gpt-6-luna`).
- **Voice answers** — record an answer with your microphone and have it
  transcribed (default `gpt-transcribe`).

To enable:

1. Get an API key from <https://platform.openai.com>.
2. In the app, open **Settings** in the sidebar.
3. Toggle *KI-Funktionen aktivieren*, paste your key, hit **Speichern**.

The key is stored **in plain text** in your local Postgres `app_settings` table
and is never returned by the API. Use a dedicated key with a spending limit.
Changes take effect immediately, no restart needed. To turn AI off again,
untoggle the switch or click *Key entfernen*.

Custom chat models must support the Responses API with Structured Outputs.
Custom transcription models must accept the `languages` parameter.

### Privacy

Without AI, all data stays in your local database. With AI enabled, the question,
the reference answer, your answer and your voice recordings are sent to OpenAI
using your own key. Requests are sent with `store: false`; see
[OpenAI's data controls](https://developers.openai.com/api/docs/guides/your-data)
for retention. Do not enter personal data into answers.

## Local development (without Docker)

You'll need Python 3.12+, Node.js 24+, and a running Postgres reachable at
`postgresql://easy_sks:easy_sks@localhost:5432/easy_sks` (the easiest way is
`docker compose up db`).

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
alembic upgrade head
python -m scripts.seed --if-empty
uvicorn main:app --reload
```

API now on <http://localhost:8000>. Interactive docs at
<http://localhost:8000/docs>.

Run the test suite:

```bash
pytest
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:3000>.

If you change the backend's OpenAPI surface, regenerate the typed client:

```bash
npm run generate-api
```

## Project layout

```
easy-sks/
├── backend/             FastAPI app (Python 3.12)
│   ├── card/            Card content
│   ├── study/           Spaced-repetition study sessions
│   ├── scheduling/      FSRS scheduling layer
│   ├── exam/            Full exam simulation
│   ├── navigation/      Navigation-task practice
│   ├── transcription/   OpenAI speech-to-text
│   ├── settings/        DB-backed AI settings
│   ├── ai/              Shared OpenAI client
│   ├── common/          Domain errors, limits, HTTP guards
│   ├── alembic/         Migrations
│   ├── scripts/seed.py  Seed script + bundled catalogues
│   └── tests/           Pytest suite
├── frontend/            Next.js 16 app (React 19, Tailwind CSS)
└── docker-compose.yml   Three-service stack: db + backend + frontend
```

## Tech stack

- **Backend**: FastAPI, SQLAlchemy 2 (async + asyncpg), Alembic, FSRS,
  OpenAI SDK, Pydantic v2.
- **Frontend**: Next.js 16 (App Router, standalone build), React 19,
  TailwindCSS 4, Radix UI, openapi-fetch (typed client generated from the
  backend's OpenAPI spec).
- **Database**: PostgreSQL 17.

## Contributing

Issues and pull requests welcome. The OpenAPI spec at `backend/openapi.yaml`
is the source of truth for the API contract — after backend changes,
regenerate it from the running app and run `npm run generate-api` in
`frontend/` to refresh the typed client.

## Disclaimer

Easy SKS is an unofficial study aid and is not affiliated with any authority or
association. The exam content is taken from the official catalogue on
[www.elwis.de](https://www.elwis.de), but may be outdated, and the AI/heuristic
grading may be wrong. Always verify against the current official SKS materials and your training instructor before relying on any
answer for the actual certification exam. The software is provided as-is
under the MIT License — no warranty, no liability.

## License

Source code: [MIT](LICENSE) © Finn Linde

The official exam questions, solutions and images are **not** covered by the MIT
License. See [NOTICE.md](NOTICE.md) for sources and terms of use.
