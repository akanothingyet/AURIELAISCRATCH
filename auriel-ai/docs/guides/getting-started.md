# Getting Started with AurielAI

Welcome to AurielAI, the elite video content transformation platform. This guide will help you set up and start using our 50+ AI services to transform your long-form content into viral short-form videos.

## Prerequisites

### System Requirements

- **Operating System**: Linux (Ubuntu 20.04+), macOS (10.15+), or Windows 10/11
- **Docker**: Version 20.10+ with Docker Compose
- **Hardware**: 
  - CPU: 8+ cores recommended
  - RAM: 32GB+ recommended (64GB+ for full deployment)
  - GPU: NVIDIA GPU with 8GB+ VRAM (RTX 3080 or better)
  - Storage: 1TB+ SSD for optimal performance

### Software Dependencies

- Docker and Docker Compose
- NVIDIA Docker runtime (for GPU support)
- Git
- Node.js 18+ (for dashboard)
- Python 3.9+ (for AI services)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd auriel-ai
```

### 2. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit configuration with your settings
nano .env
```

### 3. Key Configuration Settings

Update these critical settings in your `.env` file:

```bash
# Database credentials
POSTGRES_PASSWORD=your_secure_password_here
SECRET_KEY=your_super_secret_jwt_key_here

# AI service API keys
OPENAI_API_KEY=sk-your_openai_api_key_here

# Monitoring passwords
GRAFANA_PASSWORD=your_grafana_admin_password
```

### 4. Start the Platform

```bash
# Start all services
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

### 5. Verify Installation

- **Dashboard**: https://localhost:3000
- **API**: https://localhost/api/health
- **MLflow**: http://localhost:5000
- **Grafana**: http://localhost:3001 (admin/your_grafana_password)

## Initial Setup

### 1. Create Your First Client

```bash
# Access the database
docker-compose exec postgres psql -U aurielai_user -d aurielai

# Create a client (replace with your details)
INSERT INTO clients (email, name, company, tier) 
VALUES ('your-email@company.com', 'Your Name', 'Your Company', 'elite');
```

### 2. Upload Your First Video

1. Open the dashboard at https://localhost:3000
2. Navigate to "Upload Video"
3. Drag and drop your video file
4. Configure processing preferences
5. Start processing

### 3. Monitor Processing

1. Watch real-time progress in the dashboard
2. Check individual service logs: `docker-compose logs [service-name]`
3. Monitor system metrics in Grafana

## Service Architecture

### Core Services

- **API Gateway**: Main entry point for all requests
- **Processor Orchestrator**: Coordinates AI service workflows
- **Dashboard**: Next.js frontend for client interface

### AI Service Categories

1. **Analysis (12 services)**: Scene detection, object recognition, motion analysis
2. **Audio (8 services)**: Speech-to-text, music detection, audio enhancement
3. **Generation (10 services)**: Thumbnails, titles, captions, metadata
4. **Optimization (12 services)**: Video enhancement, pacing, format conversion
5. **Compliance (6 services)**: Copyright detection, content moderation
6. **Learning (4 services)**: Performance prediction, trend analysis

### Data Flow

```
Video Upload → Security Scan → Analysis → Processing → Optimization → Quality Check → Delivery
```

## Configuration Guide

### Client Tiers

- **Premium**: $5K/month, 100 hours, 24h SLA
- **Elite**: $15K/month, 500 hours, 12h SLA  
- **Legendary**: $50K/month, unlimited, 4h SLA

### Quality Targets

- **Good**: Basic processing, faster delivery
- **Excellent**: Enhanced processing, balanced speed/quality
- **Elite**: Maximum quality, all advanced features

### Platform Optimization

Configure for specific platforms:

- **YouTube**: 16:9, up to 10 minutes, SEO optimization
- **TikTok**: 9:16, up to 60 seconds, trending optimization
- **Instagram**: 9:16 or 1:1, up to 60 seconds, story format
- **LinkedIn**: 16:9, up to 3 minutes, professional tone

## Troubleshooting

### Common Issues

#### Service Won't Start
```bash
# Check logs
docker-compose logs [service-name]

# Restart specific service
docker-compose restart [service-name]

# Check resource usage
docker stats
```

#### GPU Not Detected
```bash
# Install NVIDIA Docker runtime
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update && sudo apt-get install -y nvidia-docker2
sudo systemctl restart docker
```

#### Database Connection Issues
```bash
# Check database status
docker-compose exec postgres pg_isready

# Reset database
docker-compose down -v
docker-compose up -d postgres
```

### Performance Optimization

#### GPU Memory Management
```yaml
# In docker-compose.yml, adjust GPU memory limits
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          capabilities: [gpu]
          device_ids: ['0']
```

#### Scaling Services
```bash
# Scale specific services
docker-compose up -d --scale scene-detector=3 --scale object-detector=2
```

## Next Steps

1. **Explore the Dashboard**: Familiarize yourself with the client interface
2. **Process Sample Videos**: Try different quality targets and platforms
3. **Monitor Performance**: Use Grafana dashboards to track metrics
4. **Configure Clients**: Set up additional client profiles and preferences
5. **Customize Workflows**: Explore AI service configuration options

## Support

- **Documentation**: `/docs` directory
- **API Reference**: https://localhost/api/docs
- **Monitoring**: https://localhost:3001 (Grafana)
- **Logs**: `docker-compose logs -f`

## Security Considerations

- Change all default passwords
- Use strong encryption keys
- Enable HTTPS with proper certificates
- Configure firewall rules
- Regular security updates

## Performance Monitoring

Key metrics to monitor:

- **Processing Time**: Average time per video
- **Success Rate**: Percentage of successful completions
- **Resource Usage**: CPU, GPU, memory utilization
- **Queue Depth**: Number of pending jobs
- **Client Satisfaction**: Quality scores and feedback

Welcome to the future of elite video content transformation!