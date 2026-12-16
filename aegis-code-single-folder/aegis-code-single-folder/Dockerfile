FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY config.py db.py memory.py providers.py main.py index.html ./
RUN useradd --create-home --uid 10001 aegis && mkdir -p /data && chown -R aegis:aegis /app /data
USER aegis
EXPOSE 8000
CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8000"]
