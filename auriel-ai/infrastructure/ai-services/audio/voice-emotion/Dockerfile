# Voice Emotion Analysis Service
FROM pytorch/pytorch:2.1.0-cuda11.8-cudnn8-runtime
WORKDIR /app
RUN apt-get update && apt-get install -y ffmpeg libsndfile1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
COPY models/ ./models/
ENV PYTHONPATH=/app
ENV MODEL_PATH=/app/models
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s CMD curl -f http://localhost:8015/health || exit 1
EXPOSE 8015
CMD ["python", "src/main.py"]