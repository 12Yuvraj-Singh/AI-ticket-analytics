FROM python:3.11-slim

WORKDIR /app

# Install system dependencies if needed (like curl for healthcheck)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source folders
COPY backend ./backend
COPY frontend ./frontend

EXPOSE 8000

ENV PORT=8000
ENV MONGO_URI=mongodb://mongodb:27017

CMD ["python", "-m", "uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
