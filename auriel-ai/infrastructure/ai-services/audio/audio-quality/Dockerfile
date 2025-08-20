# Audio Quality Assessment Service
# Evaluates technical audio quality and identifies issues

FROM pytorch/pytorch:2.1.0-cuda11.8-cudnn8-runtime

WORKDIR /app

RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY models/ ./models/

ENV PYTHONPATH=/app
ENV MODEL_PATH=/app/models
ENV CUDA_VISIBLE_DEVICES=0

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s \
    CMD curl -f http://localhost:8014/health || exit 1

EXPOSE 8014

CMD ["python", "src/main.py"]