FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN apt-get update && apt-get install -y ffmpeg \
    && pip install --no-cache-dir -r requirements.txt \
    && rm -rf /var/lib/apt/lists/*

COPY . .

ENV PORT=8080
CMD ["gunicorn", "-b", "0.0.0.0:8080", "app:app", "--workers", "2"]
