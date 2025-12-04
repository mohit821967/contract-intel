# Dockerfile
FROM python:3.11-slim

# system deps for building some packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential git ca-certificates libpq-dev && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# copy requirements first for better caching
COPY requirements.txt .

# use pip without cache
RUN pip install --no-cache-dir -r requirements.txt

# copy app sources
COPY . /app

# make entrypoint executable
RUN chmod +x /app/entrypoint.sh

ENV PYTHONUNBUFFERED=1
ENV DATA_DIR=/app/data/raw
EXPOSE 8000

CMD ["/app/entrypoint.sh"]
