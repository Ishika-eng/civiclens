# CivicLens — single container serving API + frontend (Cloud Run ready)
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend ./backend
COPY frontend ./frontend

# Seed the demo database at build time so first request is fast.
RUN cd backend && python seed_data.py

WORKDIR /app/backend
EXPOSE 8080
ENV PORT=8080
CMD ["python", "main.py"]
