# AurielAI - Elite Video Content Transformation Platform

AurielAI is an AI-powered video editing service that transforms long-form content into viral short-form content using 50+ specialized AI systems. This is an internal service operated by a 3-person team for elite clients.

## Architecture Overview

- **50+ Specialized AI Services**: Each running in isolated Docker containers
- **Reinforcement Learning**: Adaptive editing with continuous improvement
- **Local Deployment**: Complete Docker Compose orchestration
- **Elite Client Focus**: Quality over scale approach

## Quick Start

```bash
# Clone and setup
git clone <repository>
cd auriel-ai

# Environment setup
cp .env.example .env
# Edit .env with your configuration

# Start all services
docker-compose up -d

# Access dashboard
open https://localhost:3000
```

## Performance Targets

- Process 1 hour video in < 10 minutes
- Support 10 concurrent video processing jobs
- 95% model accuracy threshold
- < 100ms inference latency per service
- Automatic model retraining weekly

## Project Structure

```
auriel-ai/
├── core/                   # Core business logic and APIs
├── infrastructure/         # Docker services and orchestration
├── dashboard/             # Next.js frontend with shadcn/ui
├── clients/               # Client management and profiles
├── data/                  # Video data, models, and experiments
├── experiments/           # ML experiments and research
├── docs/                  # Documentation and guides
├── tests/                 # Testing infrastructure
├── tools/                 # Utilities and scripts
├── service-mesh/          # Inter-service communication
├── queues/                # Message queue configuration
└── docker-compose.yml     # Main orchestration file
```

## Key Technologies

- **Orchestration**: Docker Compose (50+ containers)
- **Database**: Supabase/PostgreSQL
- **ML Framework**: PyTorch, MLflow
- **API**: FastAPI
- **Queue**: Redis
- **Video Processing**: FFmpeg, OpenCV
- **Frontend**: Next.js with shadcn/ui

## Team

3-person elite team:
- Lead Architect & ML Engineer
- Full-Stack Developer
- DevOps & Infrastructure Engineer

## Getting Started

See [docs/guides/getting-started.md](docs/guides/getting-started.md) for detailed setup instructions.

## License

Proprietary - Internal use only