FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY manager.py .
EXPOSE 8090
CMD ["uvicorn","manager:app","--host","0.0.0.0","--port","8090"]
