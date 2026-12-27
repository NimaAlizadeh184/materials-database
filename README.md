# Materials Database

A searchable database of engineering materials, with an AI assistant that helps you choose one.

**Live site: https://matbase-ai.vercel.app**

It covers 107 materials: 53 polymers, 32 metals, and 22 ceramics and glasses.

## What you can do

- **Search** by name, trade name or application
- **Filter** by material type, category, density, strength, service temperature and more
- **Compare** up to three materials side by side
- **Ask the AI** questions like "Aluminum 6061 or titanium for a lightweight bracket?" and get an answer based on the materials in the database

## About the data

Property values are typical room-temperature figures, meant for comparing and shortlisting materials. They are not design values. Each metal lists the condition its values apply to (for example, annealed or T6), and ceramics are rated by bending strength rather than tensile strength. For real designs, use the supplier's datasheet.

## How it is built

| Part | Technology | Hosted on |
|---|---|---|
| Website (`frontend/`) | Next.js, React, TypeScript, Tailwind CSS | Vercel |
| API (`backend/`) | Python, FastAPI, SQLAlchemy | Railway |
| Database | PostgreSQL | Railway |
| AI assistant | Claude API (Anthropic) | |

## Run it on your computer

You need Python 3.10–3.12 and Node.js 20.9 or newer.

Start the API. This uses a simple database file, so there is no database to install:

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
DATABASE_URL=sqlite:///matbase.db .venv/bin/uvicorn app.main:app --port 8000
```

In a second terminal, start the website:

```bash
cd frontend
npm install
npm run dev
```

Then open http://localhost:3000. The materials are added to the database automatically.

The AI chat also needs an Anthropic API key, set as `ANTHROPIC_API_KEY` in `backend/.env`. Using it costs money; everything else works without it.

To keep costs down, the chat answers at most 15 questions a day per visitor and 50 a day in total. Change these with `CHAT_DAILY_LIMIT_PER_VISITOR` and `CHAT_DAILY_LIMIT_TOTAL`.

## Adding a material

Add an entry to `seed.py` (polymers), `seed_metals.py` or `seed_ceramics.py` in `backend/app/`, then restart the API. New names are added; existing entries are never changed.
