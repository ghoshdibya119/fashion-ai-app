# Fashion AI Garment Classification App

I built this as a production-ready web app for fashion designers who need a smarter way to work with inspiration images. You upload a photo, the app classifies the garment using AI, and then you can browse, filter, and annotate the results — all through a clean interface backed by a solid REST API.

## Why I Built This

The fashion industry runs on visual references, but organizing them is a mess. This app solves that by combining OpenAI's Vision model with a structured metadata layer, so designers get meaningful labels and searchable records — not just a folder of images.

## What It Does

- Accepts fashion image uploads and runs them through OpenAI Vision for garment classification  
- Falls back to a mock classifier if the AI service is unavailable, so the app never just breaks  
- Lets you filter, search, and annotate items — useful for real design workflows  
- Exposes a REST API so it can plug into other tools  
- Processes AI inference in the background, keeping the UI responsive  
- Ships as a Docker container for straightforward deployment  

## Tech Stack

- FastAPI — backend framework  
- Jinja2 — server-side UI templates  
- SQLAlchemy + SQLite — ORM and default database (easily swapped for PostgreSQL)  
- OpenAI Vision API — garment classification  
- PyTest — test suite  
- Docker + Gunicorn — production server  

## Project Structure

fashion-ai-app/
├── app/
├── eval/
├── tests/
├── requirements.txt
├── Dockerfile
├── render.yaml
├── .env.example
└── README.md

## Getting Started (Local)

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload

Open: http://127.0.0.1:8000

## Docker

docker build -t fashion-ai-app .
docker run -p 8000:8000 --env-file .env fashion-ai-app

## Testing

pytest

## Evaluation

python eval/evaluate.py

## Environment Variables

OPENAI_API_KEY=your_key
OPENAI_MODEL=gpt-4o-mini
DATABASE_URL=sqlite:///./fashion_app.db

## Production Decisions

- Background processing for AI
- UUID file handling
- Retry + timeout
- Pagination
- Logging

## Future Enhancements

- PostgreSQL
- S3
- JWT
- Vector search
- Celery/Redis

## Note

Built to demonstrate production-grade AI backend system.
