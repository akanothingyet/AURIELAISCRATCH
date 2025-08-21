# Development Scripts for AurielAI

## Purpose
Development utility scripts for the AurielAI elite video editing service, providing automated setup, testing, and maintenance tools for the 3-person engineering team.

## Features
- Local environment setup automation
- Service reset and cleanup utilities
- Development database management
- Test data generation
- Local model deployment

## Scripts

### setup-local.sh
Initializes complete local development environment.

**Usage:**
```bash
./scripts/dev/setup-local.sh
```

**Actions:**
- Checks system prerequisites
- Installs required dependencies
- Initializes Docker services
- Sets up Supabase locally
- Configures DVC
- Runs initial tests

### reset-services.sh
Resets all Docker services to clean state.

**Usage:**
```bash
./scripts/dev/reset-services.sh
```

**Actions:**
- Stops all running containers
- Cleans Docker volumes
- Resets database to initial state
- Restarts services with fresh data

## Configuration

### Environment Variables
Scripts read from `.env.development`:
- `DEV_POSTGRES_PASSWORD`
- `DEV_REDIS_PASSWORD`
- `DEV_SUPABASE_URL`
- `DEV_DOCKER_NETWORK`

### Prerequisites
- Docker Desktop 24.0+
- Docker Compose 2.20+
- Python 3.11+
- Node.js 18+
- Make
- Git

## Usage

### Initial Setup
```bash
# First time setup
make setup

# Or run directly
./scripts/dev/setup-local.sh
```

### Daily Development
```bash
# Start services
make dev

# Reset if issues occur
./scripts/dev/reset-services.sh

# Check service health
make health
```

### Testing
```bash
# Run all tests
make test

# Test specific AI service
make test-ai SERVICE=scene_detector
```

## Integration

### With Docker
- Scripts manage Docker Compose lifecycle
- Automatic volume mounting for hot reload
- Network isolation for services

### With Supabase
- Local Supabase instance setup
- Migration execution
- Test data seeding

### With DVC
- Local cache configuration
- MinIO setup for S3-compatible storage
- Test dataset management

## Troubleshooting

### Common Issues

1. **Port conflicts**
   ```bash
   # Check ports
   lsof -i :8000
   lsof -i :5432
   
   # Kill processes
   kill -9 <PID>
   ```

2. **Docker issues**
   ```bash
   # Clean everything
   docker system prune -af --volumes
   
   # Restart Docker
   systemctl restart docker
   ```

3. **Permission errors**
   ```bash
   # Fix script permissions
   chmod +x scripts/dev/*.sh
   ```

### Debug Mode
```bash
# Run with debug output
DEBUG=1 ./scripts/dev/setup-local.sh

# Verbose Docker Compose
docker-compose --verbose up
```

## Best Practices

### Development Workflow
1. Pull latest changes
2. Run setup script if dependencies changed
3. Start development environment
4. Make changes with hot reload
5. Run tests before committing
6. Reset services if needed

### Data Management
- Keep test data in `data/test/`
- Use DVC for large files
- Regular cleanup of Docker volumes
- Backup important test scenarios

### Service Isolation
- Each AI service in separate container
- Shared Redis for communication
- PostgreSQL for persistence
- MinIO for object storage

## Maintenance

### Daily Tasks
```bash
# Update dependencies
pip install -r requirements-dev.txt --upgrade

# Clean Docker cache
docker system df
docker image prune -f

# Check disk space
df -h
```

### Weekly Tasks
```bash
# Full reset
./scripts/dev/reset-services.sh

# Update base images
docker-compose pull

# Clean DVC cache
dvc gc -w
```

## Security Notes
- Never commit `.env` files
- Use separate credentials for development
- Rotate development secrets regularly
- Keep Docker images updated

## Future Enhancements
- Automated test data generation
- Performance profiling integration
- GPU support for local AI testing
- Distributed development setup
- Cloud development environments