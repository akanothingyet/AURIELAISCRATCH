# Core - Business Logic and APIs

The core module contains the essential business logic, APIs, and processing pipelines for AurielAI.

## Structure

```
core/
├── api/                    # FastAPI application and routes
├── processor/              # Video processing orchestration
├── ml/                     # Machine learning coordination
├── learning/               # Reinforcement learning system
├── analysis/               # Video analysis coordination
└── platform_adapters/     # External platform integrations
```

## Components

### API Layer (`api/`)
FastAPI application serving as the main entry point for all operations.

### Processor (`processor/`)
Orchestrates the video processing pipeline across 50+ AI services.

### ML Coordination (`ml/`)
Coordinates machine learning operations and model management.

### Learning System (`learning/`)
Reinforcement learning for adaptive editing and continuous improvement.

### Analysis (`analysis/`)
Coordinates video analysis across multiple AI services.

### Platform Adapters (`platform_adapters/`)
Integrations with external platforms (YouTube, TikTok, Instagram, etc.)

## Key Responsibilities

1. **Request Orchestration**: Route requests to appropriate AI services
2. **Pipeline Management**: Coordinate complex processing workflows
3. **Quality Control**: Ensure output meets elite standards
4. **Learning Integration**: Apply reinforcement learning insights
5. **Client Interface**: Provide APIs for dashboard and external access