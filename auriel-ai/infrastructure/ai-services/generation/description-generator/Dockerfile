# Description Generator Service
# Generates compelling video descriptions and summaries

FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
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
ENV TRANSFORMERS_CACHE=/app/models

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s \
    CMD curl -f http://localhost:8020/health || exit 1

# Expose port
EXPOSE 8020

# Run service
CMD ["python", "src/main.py"]