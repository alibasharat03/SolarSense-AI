FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt && python -m pip check \
    && useradd -m -u 10001 solar && mkdir -p /state && chown solar:solar /state
COPY api.py dashboard.py config.py streamlit_app.py ./
COPY scripts/wait_webhook.py scripts/
COPY agents/ agents/
COPY llm/ llm/
COPY rag/ rag/
COPY frontend/ frontend/
COPY tools/ tools/
COPY models/ models/
COPY data/processed/ data/processed/
COPY data/example-alerts.jsonl data/
USER solar
CMD ["python","-m","uvicorn","api:app","--host","0.0.0.0","--port","8000"]
