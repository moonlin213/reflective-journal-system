FROM python:3.11-slim

# set workdir
WORKDIR /app

# install system deps (psycopg2)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    libpq-dev \
 && rm -rf /var/lib/apt/lists/*

# copy requirements
COPY backend/requirements.txt /app/requirements.txt

# install python deps
RUN pip install --no-cache-dir -r /app/requirements.txt

# copy backend source
COPY backend /app/backend

# runtime env
ENV PYTHONUNBUFFERED=1

# expose port
EXPOSE 18000

# start command
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "18000"]

