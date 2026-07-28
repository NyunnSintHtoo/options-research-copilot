# Options Research Copilot -- API image
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt requirements-prod.txt ./
RUN pip install --no-cache-dir -r requirements-prod.txt

COPY app ./app
COPY corpus ./corpus
COPY eval ./eval
COPY ingest.py ./

# Build the local index at image build time so the container is self-contained
# even without Postgres. When DATABASE_URL is provided at runtime, run
# `python ingest.py` once against the database instead (see docker-compose).
RUN python ingest.py

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
