# Claude AI Context for AurielAI

## Project Overview
AurielAI is an AI-powered video editing service that uses 50+ specialized AI systems to convert long-form content into viral short-form content. This is an internal service operated by a 3-person team for elite clients.

## Agent System Available
You have access to a sophisticated agent system in `.claude/agents/`. Key agents to use:

### Primary Agents for Building
- **video-ai-specialist**: For AI system implementation (52 systems)
- **video-processor**: For video pipeline development
- **ai-ml-engineer**: For ML system coordination
- **ml-operations-agent**: For model deployment and monitoring
- **devops-engineer**: For Docker orchestration of 50+ services
- **database-architect**: For PostgreSQL optimization
- **workflow-orchestrator**: For task routing and coordination

## Build Priorities
1. Docker orchestration for 50+ AI services
2. Reinforcement learning for adaptive editing
3. PostgreSQL schema for video/ML data
4. FastAPI service coordination
5. MLflow experiment tracking
6. Platform API integrations

## Technical Stack
- **Orchestration**: Docker Compose (50+ containers)
- **Database**: Supabase/PostgreSQL
- **ML**: PyTorch, MLflow, Reinforcement Learning
- **API**: FastAPI
- **Queue**: Redis
- **Video**: FFmpeg, OpenCV

## AI System Categories
1. Analysis Services (scene, object, face, motion detection)
2. Audio Services (speech-to-text, music detection)
3. Generation Services (thumbnails, titles, captions)
4. Optimization Services (pacing, transitions, color)
5. Compliance Services (copyright, moderation)
6. Learning Services (performance prediction, trend analysis)

## Key Architectural Decisions
- Each AI service runs in isolated Docker container
- Resource limits per service (CPU/GPU/memory)
- Message queue coordination between services
- Reinforcement learning for continuous improvement
- A/B testing framework for validation

## Agent Usage Pattern
1. Use workflow-orchestrator to route complex tasks
2. Invoke specialist agents for implementation
3. video-ai-specialist handles AI system specifics
4. devops-engineer manages Docker orchestration
5. ml-operations-agent handles model lifecycle

## Current Phase
Setting up project structure and documentation (no code implementation yet)

## Resource Management
- GPU priority: Vision models > NLP > Audio analysis
- Memory limits: 2GB per service default
- CPU: Shared pool with priority queuing
- Storage: Separate volumes for models, videos, cache

## Performance Targets
- Process 1 hour video in < 10 minutes
- Support 10 concurrent video processing
- 95% model accuracy threshold
- < 100ms inference latency per service
- Automatic retraining weekly

## Security Considerations
- Isolated service containers
- No direct client access
- Encrypted model storage
- Secure API keys management
- Content moderation built-in

## Remember
- This is a boutique service, not SaaS
- Quality over scale
- 3-person team constraints
- Local deployment initially
- Elite clients only