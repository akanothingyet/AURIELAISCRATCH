# Production Scripts for AurielAI

## Purpose
Production operation scripts for the AurielAI elite video editing service, providing critical deployment, monitoring, and recovery tools for the boutique 50+ AI service infrastructure.

## Features
- Production health monitoring
- Emergency rollback procedures
- Performance monitoring
- Automated recovery
- Incident response automation

## Scripts

### health-check.sh
Comprehensive health check for all production services.

**Usage:**
```bash
./scripts/production/health-check.sh
```

**Checks:**
- All 50+ AI services status
- Database connectivity
- Redis cluster health
- Storage availability
- API endpoints
- GPU utilization
- Memory usage
- Network connectivity

### rollback.sh
Emergency rollback to previous deployment.

**Usage:**
```bash
./scripts/production/rollback.sh [VERSION]
```

**Actions:**
- Validates rollback safety
- Backs up current state
- Restores previous version
- Verifies service health
- Notifies team via Slack

## Configuration

### Environment Variables
Scripts read from `.env.production`:
- `PROD_DEPLOYMENT_KEY`
- `PROD_SLACK_WEBHOOK`
- `PROD_MONITORING_ENDPOINT`
- `PROD_BACKUP_LOCATION`

### Access Requirements
- SSH access to production servers
- AWS credentials for S3
- Supabase service key
- Docker registry access
- Monitoring system API key

## Usage

### Regular Health Checks
```bash
# Manual check
./scripts/production/health-check.sh

# Automated (cron)
*/5 * * * * /opt/aurielai/scripts/production/health-check.sh
```

### Emergency Procedures
```bash
# Immediate rollback
./scripts/production/rollback.sh

# Rollback to specific version
./scripts/production/rollback.sh v2.3.1

# Check before rollback
./scripts/production/health-check.sh && ./scripts/production/rollback.sh
```

## Monitoring Integration

### Metrics Collected
- Service response times
- Error rates
- Resource utilization
- Queue depths
- Model inference times
- Database query performance

### Alert Thresholds
- CPU > 80%: Warning
- Memory > 90%: Critical
- Error rate > 1%: Warning
- Response time > 5s: Critical
- Queue depth > 1000: Warning

## Integration

### With GitHub Actions
- Triggered by deployment workflows
- Post-deployment verification
- Automated rollback on failure

### With Monitoring Systems
- Prometheus metrics export
- Grafana dashboard updates
- PagerDuty incident creation
- Slack notifications

### With Backup Systems
- Pre-rollback state capture
- Database snapshot creation
- Model version tracking
- Configuration backup

## Incident Response

### Severity Levels
1. **Critical**: Complete service outage
2. **High**: Degraded performance affecting clients
3. **Medium**: Single AI service failure
4. **Low**: Non-critical component issue

### Response Procedures
```bash
# Critical incident
1. Run health check
2. Identify failing component
3. Attempt automatic recovery
4. If failed, initiate rollback
5. Notify on-call engineer

# Automated response
./scripts/production/incident-response.sh --severity critical
```

## Troubleshooting

### Common Issues

1. **Service won't start**
   ```bash
   # Check logs
   docker logs aurielai_orchestrator
   
   # Restart service
   docker-compose restart orchestrator
   ```

2. **Database connection issues**
   ```bash
   # Check connection pool
   psql -h localhost -U postgres -c "SELECT count(*) FROM pg_stat_activity;"
   
   # Reset connections
   psql -h localhost -U postgres -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE state = 'idle';"
   ```

3. **High memory usage**
   ```bash
   # Identify memory consumers
   docker stats --no-stream
   
   # Restart memory-intensive services
   docker-compose restart ai_scene_detector
   ```

### Recovery Procedures

#### Partial Outage
1. Identify affected services
2. Isolate problematic component
3. Route traffic to healthy instances
4. Repair or replace failed component
5. Restore full service

#### Complete Outage
1. Activate disaster recovery plan
2. Switch to backup infrastructure
3. Restore from latest backup
4. Validate data integrity
5. Resume normal operations

## Performance Optimization

### Regular Tasks
- Clear Redis cache: `redis-cli FLUSHDB`
- Optimize PostgreSQL: `VACUUM ANALYZE;`
- Clean Docker images: `docker image prune -af`
- Archive old logs: `./scripts/archive-logs.sh`

### Capacity Planning
- Monitor growth trends
- Predict resource needs
- Plan scaling events
- Update resource limits

## Security Considerations
- All scripts require authentication
- Audit logs for all operations
- Encrypted communication
- Secure credential storage
- Regular security scans

## Compliance
- GDPR data handling
- Client data isolation
- Audit trail maintenance
- Incident documentation
- SLA monitoring

## Best Practices

### Deployment Windows
- Tuesday-Thursday preferred
- Avoid Mondays and Fridays
- No deployments during client demos
- Maintenance window: 2-4 AM UTC

### Communication
- Always notify team before operations
- Document all production changes
- Update runbooks after incidents
- Share learnings in retrospectives

## Future Enhancements
- Automated self-healing
- Predictive failure detection
- Chaos engineering integration
- Blue-green deployment automation
- Multi-region failover