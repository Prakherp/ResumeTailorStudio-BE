FROM python:3.11-slim

WORKDIR /app

# libatomic1 + ca-certificates are required by Playwright's bundled Node driver on slim images
# fonts-liberation matches Times New Roman metrics on Linux so 1-page wrapping stays identical
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    fonts-liberation \
    libatomic1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && playwright install --with-deps chromium \
    && rm -rf /var/lib/apt/lists/*

COPY . .

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
