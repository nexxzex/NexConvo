FROM python:3.11-slim

# ffmpeg: MP3/M4A conversion and merging video
# curl + unzip: needed to install Deno (a JavaScript runtime that yt-dlp uses)
RUN apt-get update && apt-get install -y ffmpeg curl unzip \
    && rm -rf /var/lib/apt/lists/*

# Install Deno
RUN curl -fsSL https://deno.land/install.sh | sh
ENV DENO_INSTALL=/root/.deno
ENV PATH="/root/.deno/bin:${PATH}"

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

CMD ["python", "server.py"]
