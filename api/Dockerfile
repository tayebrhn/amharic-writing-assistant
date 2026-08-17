# Build context is the repo root (see docker-compose.yml), so this Dockerfile
# can pull in both api/ and nlp/ - the API imports nlp.preprocessing at
# runtime and reads nlp/dictionaries/amharic_words.txt.
FROM python:3.12-slim

WORKDIR /app

COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api/ ./api/
COPY nlp/ ./nlp/

ENV AMHARIC_DICTIONARY_PATH=/app/nlp/dictionaries/amharic_words.txt

EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
