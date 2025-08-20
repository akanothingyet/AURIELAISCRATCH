# Background Noise Detection Service
FROM pytorch/pytorch:2.1.0-cuda11.8-cudnn8-runtime
WORKDIR /app
RUN apt-get update && apt-get install -y ffmpeg libsndfile1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
ENV PYTHONPATH=/app
HEALTHCHECK CMD curl -f http://localhost:8016/health || exit 1
EXPOSE 8016
CMD ["python", "src/main.py"]