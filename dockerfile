FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1
ENV OPENAI_API_KEY=""

# Smoke test runs on container start to verify env works
CMD ["python", "baseline/run_baseline.py"]