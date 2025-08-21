# Supabase Configuration for AurielAI

## Purpose
Environment-specific Supabase configurations for the AurielAI elite video editing service, managing database, storage, authentication, and real-time features across development, staging, and production environments.

## Features
- Environment-specific settings
- Database connection pooling
- Storage bucket configuration
- Authentication providers
- Real-time channels
- Edge function deployment
- Security policies

## Configuration Files

### development.yaml
Local development environment configuration:
- Local Supabase instance
- Debug logging enabled
- Relaxed security for testing
- Seed data support

### staging.yaml
Staging environment configuration:
- Cloud Supabase instance
- Performance testing settings
- Integration testing support
- Limited access

### production.yaml
Production environment configuration:
- High availability setup
- Strict security policies
- Performance optimization
- Compliance settings

## Environment Variables

### Required Variables
```bash
# All Environments
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_KEY=
SUPABASE_JWT_SECRET=

# Environment-Specific
${ENV}_DB_PASSWORD=
${ENV}_JWT_SECRET=
${ENV}_FUNCTIONS_DEPLOY_KEY=
```

### Optional Variables
```bash
# Monitoring
METRICS_ENDPOINT=
TRACING_ENDPOINT=

# Backup
BACKUP_S3_BUCKET=
BACKUP_RETENTION_DAYS=

# Security
WHITELIST_IPS=
API_KEY_ROTATION_DAYS=
```

## Usage

### Loading Configuration
```python
import yaml
import os

def load_config(environment):
    config_path = f"config/supabase/{environment}.yaml"
    with open(config_path, 'r') as file:
        config = yaml.safe_load(file)
    
    # Replace environment variables
    return substitute_env_vars(config)
```

### Switching Environments
```bash
# Development
export ENVIRONMENT=development
make dev

# Staging
export ENVIRONMENT=staging
make deploy-staging

# Production
export ENVIRONMENT=production
make deploy-production
```

## Database Configuration

### Connection Pooling
```yaml
pool:
  min_connections: 10
  max_connections: 50
  idle_timeout: 600
```

### Read Replicas (Production)
```yaml
replicas:
  - host: db-replica-1.aurielai.supabase.co
    role: read
  - host: db-replica-2.aurielai.supabase.co
    role: read
```

## Storage Configuration

### Bucket Settings
```yaml
buckets:
  - name: videos
    public: false
    file_size_limit: 10GB
    allowed_mime_types:
      - video/mp4
      - video/quicktime
```

### Storage Policies
- Public buckets for thumbnails
- Private buckets for videos and models
- Size limits per file type
- MIME type restrictions

## Authentication

### Providers
- **Development**: Email, GitHub, Google
- **Staging**: Email, GitHub
- **Production**: Email only with MFA

### JWT Settings
```yaml
jwt:
  secret: ${JWT_SECRET}
  expiry: 3600
  refresh_token_expiry: 2592000
```

## Real-time Configuration

### Channels
```yaml
channels:
  - processing_updates
  - analysis_complete
  - performance_milestone
  - system_alerts
```

### Connection Limits
- Development: 100 connections
- Staging: 200 connections
- Production: 1000 connections

## Edge Functions

### Function Configuration
```yaml
functions:
  - name: video-metadata
    verify_jwt: true
    timeout: 60
    memory: 256
```

### Deployment
```bash
# Deploy to environment
npx supabase functions deploy --project-ref $PROJECT_ID
```

## Security Settings

### Production Security
```yaml
security:
  ip_whitelist:
    enabled: true
  api_keys:
    rotation_days: 30
  audit_logging:
    retention_days: 2555
  encryption:
    at_rest: aes256
    in_transit: tls_1_3
```

### Compliance
- GDPR data handling
- CCPA compliance
- SOC2 requirements
- ISO27001 standards

## Performance Optimization

### CDN Configuration
```yaml
cdn:
  enabled: true
  provider: cloudfront
  distribution_id: ${CDN_DISTRIBUTION_ID}
```

### Caching Strategies
- Edge caching for static assets
- Browser caching for media
- API response caching

### Rate Limiting
```yaml
rate_limiting:
  requests_per_minute: 1000
  burst_limit: 2000
```

## Monitoring

### Metrics Collection
```yaml
metrics:
  enabled: true
  endpoint: https://metrics.aurielai.com
```

### Logging Levels
- Development: `debug`
- Staging: `info`
- Production: `warning`

### Tracing
```yaml
tracing:
  enabled: true
  sample_rate: 1.0
  endpoint: https://tracing.aurielai.com
```

## Backup Strategy

### Backup Schedule
```yaml
backup:
  schedule: "0 */6 * * *"
  retention_days: 90
  destination: s3://aurielai-backups
```

### Disaster Recovery
```yaml
disaster_recovery:
  cross_region_replication: true
  destination_region: us-east-1
```

## High Availability

### Failover Configuration
```yaml
failover:
  automatic: true
  health_check_interval: 30
```

### Auto-scaling
```yaml
auto_scaling:
  min_instances: 2
  max_instances: 10
  target_cpu: 70
```

## SLA Targets

### Production SLA
```yaml
sla:
  uptime_target: 99.95%
  response_time_p95: 500ms
  error_rate_threshold: 0.1%
```

## Troubleshooting

### Common Issues

1. **Connection Pool Exhausted**
   - Increase `max_connections`
   - Review connection leak
   - Implement connection pooling in app

2. **Storage Quota Exceeded**
   - Review bucket policies
   - Implement lifecycle rules
   - Archive old data

3. **Authentication Failures**
   - Verify JWT secret
   - Check provider configuration
   - Review token expiry

### Debug Commands
```bash
# Test connection
npx supabase db remote status

# Check storage usage
npx supabase storage list

# Verify functions
npx supabase functions list
```

## Migration Between Environments

### Promoting from Staging to Production
```bash
# Export staging config
npx supabase db dump > staging.sql

# Review and apply to production
npx supabase db push --db-url $PROD_DB_URL
```

## Best Practices

1. **Never commit secrets** - Use environment variables
2. **Test in staging first** - Always validate changes
3. **Monitor after deployment** - Watch metrics closely
4. **Document changes** - Update this README
5. **Regular backups** - Verify restore procedures

## Future Enhancements
- Vector database integration
- GraphQL API layer
- Global edge deployment
- Advanced caching strategies
- AI-powered query optimization