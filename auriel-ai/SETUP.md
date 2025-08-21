# AurielAI Local Environment Setup

## System Requirements

### Minimum Requirements
- **CPU**: 8-core processor (16 threads recommended)
- **RAM**: 32GB (64GB recommended for all services)
- **GPU**: NVIDIA GPU with 8GB VRAM (RTX 3060 or better)
- **Storage**: 500GB SSD (1TB recommended)
- **OS**: Windows 11, macOS 13+, or Ubuntu 22.04

### Software Prerequisites
- Docker Desktop 4.25+
- Python 3.11+
- Node.js 18+ and npm 9+
- PostgreSQL client tools
- Git
- CUDA Toolkit 12.0+ (for GPU acceleration)
- FFmpeg 6.0+

## Step-by-Step Setup

### 1. Install Docker Desktop

#### Windows
```powershell
# Download and install Docker Desktop from:
# https://www.docker.com/products/docker-desktop/

# Enable WSL2 backend
wsl --update
wsl --set-default-version 2

# Verify installation
docker --version
docker-compose --version
```

#### macOS
```bash
# Install with Homebrew
brew install --cask docker

# Start Docker Desktop from Applications
# Verify installation
docker --version
docker-compose --version
```

#### Linux (Ubuntu)
```bash
# Install Docker Engine
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo apt-get update
sudo apt-get install docker-compose-plugin

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

### 2. Configure Docker Resources

Open Docker Desktop settings and configure:
- **CPUs**: Allocate at least 8 CPUs
- **Memory**: Allocate at least 24GB
- **Disk**: Ensure 200GB+ available
- **GPU**: Enable GPU support (Windows/Linux)

### 3. Install Python Environment

```bash
# Install Python 3.11
# macOS
brew install python@3.11

# Ubuntu
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip

# Windows - download from python.org

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install base dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Install Node.js Environment

```bash
# Install Node.js 18
# macOS
brew install node@18

# Ubuntu
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Windows - download from nodejs.org

# Verify installation
node --version  # Should be 18.x
npm --version   # Should be 9.x or higher
```

### 5. Install FFmpeg

```bash
# macOS
brew install ffmpeg

# Ubuntu
sudo apt update
sudo apt install ffmpeg

# Windows
# Download from: https://ffmpeg.org/download.html
# Add to PATH
```

### 6. Setup NVIDIA GPU (Optional but Recommended)

#### Check GPU availability
```bash
nvidia-smi
```

#### Install NVIDIA Container Toolkit
```bash
# Ubuntu/Debian
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker

# Test GPU in Docker
docker run --rm --gpus all nvidia/cuda:12.0-base nvidia-smi
```

### 7. Clone Repository

```bash
# Clone the repository
git clone https://github.com/auriel-ai/auriel-ai.git
cd auriel-ai

# Create data directories
mkdir -p data/{raw_videos,processed,features,training_data,experiments,models}
```

### 8. Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file with your configurations
nano .env  # or use your preferred editor
```

Required environment variables:
```bash
# Database
POSTGRES_DB=auriel_ai
POSTGRES_USER=auriel
POSTGRES_PASSWORD=<secure_password>
DB_PASSWORD=<same_as_above>

# Supabase
SUPABASE_URL=http://localhost:54321
SUPABASE_KEY=<generate_key>
SUPABASE_JWT_SECRET=<generate_secret>

# Platform APIs (obtain from respective platforms)
YOUTUBE_API_KEY=
TIKTOK_API_KEY=
INSTAGRAM_API_KEY=

# ML Configuration
MODEL_PATH=/data/models
MLFLOW_TRACKING_URI=http://localhost:5000
EXPLORATION_RATE=0.1

# Dashboard Auth
DASHBOARD_USER=admin
DASHBOARD_PASS=<secure_password>

# Monitoring
GRAFANA_PASSWORD=<secure_password>
RABBITMQ_PASSWORD=<secure_password>

# OpenAI (for title generation)
OPENAI_API_KEY=<your_api_key>

# Redis
REDIS_URL=redis://localhost:6379

# Video Processing
MAX_VIDEO_SIZE_MB=500
TEMP_DIR=/data/temp
```

### 9. Generate Self-Signed SSL Certificates

```bash
# Create certificates directory
mkdir -p infrastructure/nginx/certs

# Generate self-signed certificate
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout infrastructure/nginx/certs/localhost.key \
  -out infrastructure/nginx/certs/localhost.crt \
  -subj "/C=US/ST=State/L=City/O=AurielAI/CN=localhost"

# Set proper permissions
chmod 600 infrastructure/nginx/certs/*
```

### 10. Initialize Database

```bash
# Start PostgreSQL container
docker-compose up -d postgres

# Wait for PostgreSQL to be ready
sleep 10

# Run migrations
cd infrastructure/supabase
psql -h localhost -p 5432 -U auriel -d auriel_ai -f schema.sql

# Seed initial data (optional)
psql -h localhost -p 5432 -U auriel -d auriel_ai -f seed.sql
```

### 11. Build Docker Images

```bash
# Build all service images (this will take time)
docker-compose build

# Or build specific services for development
docker-compose build api-gateway video-processor dashboard
```

### 12. Start Core Services

```bash
# Start infrastructure services
docker-compose up -d postgres redis mlflow rabbitmq

# Start monitoring stack
docker-compose up -d prometheus grafana

# Start API gateway and dashboard
docker-compose up -d nginx api-gateway dashboard

# Start first batch of AI services (for testing)
docker-compose up -d \
  ai-scene-detection \
  ai-object-tracking \
  ai-speech-to-text \
  ai-thumbnail-generator \
  ai-performance-predictor
```

### 13. Install Dashboard Dependencies

```bash
# Navigate to dashboard directory
cd dashboard

# Install dependencies
npm install

# Build dashboard
npm run build

# For development mode
npm run dev
```

### 14. Verify Installation

```bash
# Check all services are running
docker-compose ps

# Check service health
curl http://localhost:8000/health

# Test GPU availability (if applicable)
docker-compose exec video-processor nvidia-smi

# Check logs for any errors
docker-compose logs --tail=50
```

### 15. Access Services

Open your browser and navigate to:

- **Main Dashboard**: https://localhost (accept self-signed cert)
- **API Documentation**: http://localhost:8000/docs
- **MLflow UI**: http://localhost:5000
- **Grafana**: http://localhost:3001 (admin/configured_password)
- **RabbitMQ Management**: http://localhost:15672 (auriel/configured_password)
- **Prometheus**: http://localhost:9090

## Starting/Stopping Services

### Start all services
```bash
docker-compose up -d
```

### Start specific profile (dev/prod)
```bash
# Development (first 10 AI services)
docker-compose --profile dev up -d

# Production (all 50+ AI services)
docker-compose --profile prod up -d
```

### Stop all services
```bash
docker-compose down

# Stop and remove volumes (careful - deletes data)
docker-compose down -v
```

### View logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f ai-scene-detection
```

## Resource Management

### Monitor resource usage
```bash
# Overall Docker stats
docker stats

# Specific service
docker stats ai-scene-detection

# GPU usage (NVIDIA)
nvidia-smi -l 1
```

### Adjust service resources
Edit `docker-compose.yml` to modify:
```yaml
deploy:
  resources:
    limits:
      memory: 2G
      cpus: '2.0'
    reservations:
      memory: 1G
      cpus: '1.0'
```

## Troubleshooting

### Common Issues

#### 1. Docker daemon not running
```bash
# Windows/Mac: Start Docker Desktop
# Linux:
sudo systemctl start docker
```

#### 2. Port already in use
```bash
# Find process using port
lsof -i :3000  # macOS/Linux
netstat -ano | findstr :3000  # Windows

# Kill process or change port in docker-compose.yml
```

#### 3. GPU not detected
```bash
# Verify NVIDIA drivers
nvidia-smi

# Check Docker GPU support
docker run --rm --gpus all nvidia/cuda:12.0-base nvidia-smi

# Restart Docker daemon
sudo systemctl restart docker
```

#### 4. Database connection failed
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Test connection
psql -h localhost -p 5432 -U auriel -d auriel_ai -c "SELECT 1;"
```

#### 5. Out of memory
```bash
# Increase Docker memory allocation in Docker Desktop settings
# Or reduce number of running AI services
docker-compose stop ai-service-name
```

## Development Workflow

### 1. Start minimal services for development
```bash
# Core only
docker-compose up -d postgres redis api-gateway dashboard

# Add specific AI service as needed
docker-compose up -d ai-scene-detection
```

### 2. Develop locally with hot reload
```bash
# API development
cd core/api
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Dashboard development
cd dashboard
npm run dev
```

### 3. Test with sample video
```bash
# Use provided test script
python tools/scripts/test-model.py --video samples/test_video.mp4
```

## Production Deployment

For production deployment on local hardware:

1. Use production docker-compose file:
```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

2. Enable all AI services:
```bash
docker-compose --profile prod up -d
```

3. Configure backup strategy:
```bash
# Run backup script
./infrastructure/scripts/backup.sh
```

4. Setup monitoring alerts in Grafana

5. Configure log rotation:
```bash
# Add to docker-compose.yml
logging:
  driver: "json-file"
  options:
    max-size: "100m"
    max-file: "10"
```

## Next Steps

1. Review [Architecture Documentation](docs/architecture/overview.md)
2. Configure your first client in `clients/profiles/`
3. Upload test videos to `data/raw_videos/`
4. Monitor system performance in Grafana
5. Check MLflow for experiment tracking

## Support

For internal team support:
- Check logs: `docker-compose logs [service-name]`
- Review monitoring dashboards
- Consult troubleshooting guide
- Team Slack channel: #auriel-ai-dev