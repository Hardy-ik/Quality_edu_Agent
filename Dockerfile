# syntax=docker/dockerfile:1
FROM python:3.12-slim

# --- System dependencies ---
# ffmpeg: required by yt-dlp (audio extraction) and Whisper (audio decoding)
# curl: needed to install deno
# git: some pip packages fetch from git during install
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# deno: optional JS runtime yt-dlp uses for some YouTube extraction paths.
# Not strictly required, but avoids the "no supported JavaScript runtime"
# warning and improves extraction reliability.
RUN curl -fsSL https://deno.land/install.sh | sh
ENV PATH="/root/.deno/bin:${PATH}"

WORKDIR /app

# Install Python dependencies first for better layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN apt-get update && apt-get install -y ffmpeg
# Copy application code
COPY . .

# Render sets $PORT at runtime and routes external traffic to it.
# Streamlit must bind to 0.0.0.0 on that port, not localhost:8501.
EXPOSE 8501

CMD streamlit run app.py \
    --server.port=${PORT:-8501} \
    --server.address=0.0.0.0 \
    --server.headless=true
