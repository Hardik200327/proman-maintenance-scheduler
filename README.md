# Machine Maintenance Auto Scheduler

A starter FastAPI project with Celery task scheduling and Redis support.

## Project structure

- `app/` - FastAPI route and schema definitions.
- `tasks/` - Celery task definitions.
- `integrations/` - external system integration helpers.
- `utils/` - utility helpers and shared helpers.
- `main.py` - FastAPI application entrypoint.
- `celery_app.py` - Celery configuration.
- `.env.example` - sample environment variables.
- `Dockerfile` and `docker-compose.yml` - Docker-ready setup.

## Setup on Windows

1. Create and activate the virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

3. Copy the sample env file:

```powershell
copy .env.example .env
```

## Run the FastAPI server

```powershell
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

## Run the Celery worker

```powershell
celery -A celery_app worker --loglevel=info
```

## Docker

Build and run with Docker Compose:

```powershell
docker-compose up --build
```

## Notes

- `requirements.txt` is generated from the virtual environment.
- `.env` should never be committed to source control.
- Use `app/routes.py` and `tasks/tasks.py` as starter modules for API and background jobs.
