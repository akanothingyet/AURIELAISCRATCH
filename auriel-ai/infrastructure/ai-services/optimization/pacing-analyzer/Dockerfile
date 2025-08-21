# Pacing Analyzer Service
# Analyzes video pacing and recommends optimal timing for cuts and transitions

FROM pytorch/pytorch:2.1.0-cuda11.8-cudnn8-runtime

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy service code
COPY src/ ./src/
COPY models/ ./models/

# Environment variables
ENV PYTHONPATH=/app
ENV MODEL_PATH=/app/models
ENV CUDA_VISIBLE_DEVICES=0

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s \
    CMD curl -f http://localhost:8035/health || exit 1

# Expose port
EXPOSE 8035

# Run service
CMD ["python", "src/main.py"]