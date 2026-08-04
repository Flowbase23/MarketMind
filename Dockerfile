FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend backend
COPY frontend frontend
RUN useradd --create-home --uid 10001 appuser && mkdir -p /data && chown -R appuser:appuser /app /data
USER appuser
ENV AUDIT_DB_PATH=/data/audit.db ALPACA_TRADING_MODE=paper
CMD ["uvicorn","backend.main:app","--host","0.0.0.0","--port","3000"]
