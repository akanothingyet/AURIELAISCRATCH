#!/bin/bash
# AurielAI Setup Script
# Elite Video Content Transformation Platform

set -e

echo "🚀 AurielAI Setup - Elite Video Content Transformation Platform"
echo "============================================================"

# Color definitions
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging function
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING: $1${NC}"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR: $1${NC}"
    exit 1
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   error "This script should not be run as root for security reasons"
fi

# Check system requirements
check_requirements() {
    log "Checking system requirements..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        error "Docker is not installed. Please install Docker first."
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        error "Docker Compose is not installed. Please install Docker Compose first."
    fi
    
    # Check NVIDIA Docker (for GPU support)
    if ! docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi &> /dev/null; then
        warn "NVIDIA Docker runtime not available. GPU services will not work."
    else
        log "✅ NVIDIA Docker runtime detected"
    fi
    
    # Check available disk space (minimum 100GB)
    available_space=$(df / | awk 'NR==2 {print $4}')
    if [ "$available_space" -lt 104857600 ]; then  # 100GB in KB
        warn "Less than 100GB available disk space. Consider freeing up space."
    fi
    
    # Check available RAM (minimum 32GB)
    available_ram=$(free -m | awk 'NR==2 {print $7}')
    if [ "$available_ram" -lt 32768 ]; then  # 32GB in MB
        warn "Less than 32GB available RAM. Performance may be impacted."
    fi
    
    log "✅ System requirements check completed"
}

# Create directory structure
create_directories() {
    log "Creating directory structure..."
    
    mkdir -p data/{videos,models,output,training,backups}
    mkdir -p logs/{services,monitoring,nginx}
    mkdir -p infrastructure/{monitoring,ssl,backups}
    
    # Set proper permissions
    chmod 755 data/
    chmod 755 logs/
    chmod 755 infrastructure/
    
    log "✅ Directory structure created"
}

# Setup environment
setup_environment() {
    log "Setting up environment..."
    
    if [ ! -f .env ]; then
        if [ -f .env.example ]; then
            cp .env.example .env
            log "✅ Environment file created from template"
            warn "Please edit .env file with your specific configuration"
        else
            error ".env.example file not found"
        fi
    else
        log "✅ Environment file already exists"
    fi
}

# Download AI models
download_models() {
    log "Downloading AI models (this may take a while)..."
    
    # Create models directory
    mkdir -p data/models/{analysis,audio,generation,optimization,compliance,learning}
    
    # Download core models (placeholder - actual implementation would download real models)
    echo "Downloading core AI models..."
    
    # Scene detection models
    log "📥 Downloading scene detection models..."
    # wget -O data/models/analysis/scene_detection.pth "https://models.aurielai.com/scene_detection.pth"
    
    # Speech-to-text models
    log "📥 Downloading speech-to-text models..."
    # wget -O data/models/audio/whisper_base.pt "https://models.aurielai.com/whisper_base.pt"
    
    # Generation models
    log "📥 Downloading generation models..."
    # wget -O data/models/generation/thumbnail_generator.pth "https://models.aurielai.com/thumbnail_generator.pth"
    
    log "✅ Model download completed (placeholder)"
}

# Build Docker images
build_images() {
    log "Building Docker images for all services..."
    
    # Build core services
    log "🔨 Building core services..."
    docker-compose build api-gateway processor-orchestrator
    
    # Build analysis services
    log "🔨 Building analysis services..."
    docker-compose build scene-detector object-tracking face-emotion motion-analysis
    
    # Build audio services
    log "🔨 Building audio services..."
    docker-compose build speech-to-text music-detection sound-effects audio-quality
    
    # Build generation services
    log "🔨 Building generation services..."
    docker-compose build thumbnail-creator title-generator caption-writer
    
    # Build dashboard
    log "🔨 Building dashboard..."
    docker-compose build dashboard
    
    log "✅ Docker images built successfully"
}

# Initialize database
init_database() {
    log "Initializing database..."
    
    # Start PostgreSQL
    docker-compose up -d postgres
    
    # Wait for PostgreSQL to be ready
    log "Waiting for PostgreSQL to be ready..."
    until docker-compose exec postgres pg_isready -U auriel -d aurielai; do
        sleep 2
    done
    
    # Run database migrations
    log "Running database migrations..."
    docker-compose exec postgres psql -U auriel -d aurielai -f /docker-entrypoint-initdb.d/01-init.sql
    
    log "✅ Database initialized"
}

# Setup monitoring
setup_monitoring() {
    log "Setting up monitoring stack..."
    
    # Start monitoring services
    docker-compose up -d prometheus grafana mlflow
    
    log "✅ Monitoring stack ready"
    log "📊 Grafana: http://localhost:3001 (admin/admin)"
    log "📈 Prometheus: http://localhost:9090"
    log "🧪 MLflow: http://localhost:5000"
}

# Health check
health_check() {
    log "Performing health check..."
    
    # Wait for services to be ready
    sleep 30
    
    # Check core services
    if curl -f http://localhost:8000/health &> /dev/null; then
        log "✅ API Gateway is healthy"
    else
        warn "❌ API Gateway is not responding"
    fi
    
    # Check a few AI services
    if curl -f http://localhost:8001/health &> /dev/null; then
        log "✅ Scene Detector is healthy"
    else
        warn "❌ Scene Detector is not responding"
    fi
    
    # Check dashboard
    if curl -f http://localhost:3000 &> /dev/null; then
        log "✅ Dashboard is healthy"
    else
        warn "❌ Dashboard is not responding"
    fi
}

# Main setup flow
main() {
    log "Starting AurielAI setup process..."
    
    check_requirements
    create_directories
    setup_environment
    
    read -p "Download AI models? This will take significant time and bandwidth (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        download_models
    else
        log "Skipping model download"
    fi
    
    build_images
    init_database
    setup_monitoring
    
    log "🎉 AurielAI setup completed successfully!"
    log ""
    log "🌐 Access points:"
    log "   Dashboard: http://localhost:3000"
    log "   API Gateway: http://localhost:8000"
    log "   Grafana: http://localhost:3001"
    log "   MLflow: http://localhost:5000"
    log ""
    log "📚 Next steps:"
    log "   1. Edit .env file with your API keys"
    log "   2. Start all services: docker-compose up -d"
    log "   3. Upload your first video through the dashboard"
    log ""
    log "🚀 Welcome to the elite video transformation experience!"
}

# Run main function
main "$@"