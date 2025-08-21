# Operations Infrastructure

## Overview

This directory contains operational tools and procedures for managing the AurielAI platform with 50+ AI services.

## Structure

```
operations/
├── deployment/          # Deployment scripts and configurations
├── backup/             # Backup procedures and scripts
├── recovery/           # Disaster recovery procedures
└── maintenance/        # Maintenance scripts and schedules
```

## Deployment

### Local Deployment
- Docker Compose orchestration for 50+ services
- Resource allocation and GPU management
- Service dependency management
- Health check configuration

### Production Deployment
- Blue-green deployment strategy
- Rolling updates for zero downtime
- Canary deployments for testing
- Rollback procedures

## Backup Strategy

### Data Backup
- **Videos**: Daily incremental, weekly full
- **Database**: Continuous replication, hourly snapshots
- **Models**: Version-controlled backups
- **Configurations**: Git-based backup

### Backup Schedule
- Hourly: Database snapshots
- Daily: Incremental video backup
- Weekly: Full system backup
- Monthly: Offsite backup rotation

## Recovery Procedures

### Service Recovery
1. Individual service restart
2. Dependency chain recovery
3. Data integrity verification
4. Performance validation

### Disaster Recovery
- RPO (Recovery Point Objective): 1 hour
- RTO (Recovery Time Objective): 4 hours
- Automated failover for critical services
- Manual intervention for complex failures

## Maintenance Windows

### Daily Maintenance (Automated)
- Log rotation
- Temporary file cleanup
- Cache clearing
- Metric collection

### Weekly Maintenance
- Model retraining
- Performance optimization
- Security updates
- Database optimization

### Monthly Maintenance
- Full system health check
- Capacity planning review
- Security audit
- Backup verification

## Service Management

### Starting Services
```bash
# Start all services
./deployment/start-all.sh

# Start specific category
./deployment/start-category.sh analysis

# Start individual service
docker-compose up -d ai-scene-detection
```

### Stopping Services
```bash
# Graceful shutdown
./deployment/stop-graceful.sh

# Emergency stop
./deployment/stop-emergency.sh
```

### Health Monitoring
```bash
# Check all services
./maintenance/health-check.sh

# Check specific service
./maintenance/check-service.sh ai-scene-detection
```

## Resource Management

### GPU Allocation
- Priority: Vision models > Video processing > Audio > Text
- Dynamic allocation based on queue depth
- Automatic rebalancing every hour

### Memory Management
- Service limits: 1-4GB per service
- Swap configuration for overflow
- OOM killer protection for critical services

### CPU Allocation
- Reserved cores for critical services
- Dynamic scaling for batch processing
- Load balancing across available cores

## Monitoring and Alerts

### Key Metrics
- Service availability (target: 99.9%)
- Processing time (target: <10min for 1hr video)
- Queue depth (alert: >100 videos)
- Error rate (alert: >1%)

### Alert Channels
- Email: Critical alerts
- Slack: Warning and info
- Dashboard: Real-time status
- SMS: System-down alerts

## Troubleshooting Guide

### Common Issues

1. **Service Won't Start**
   - Check Docker logs
   - Verify resource availability
   - Check dependency services
   - Validate configuration

2. **Performance Degradation**
   - Check resource utilization
   - Review queue depth
   - Analyze slow queries
   - Check network latency

3. **Data Corruption**
   - Stop affected services
   - Restore from backup
   - Verify data integrity
   - Resume processing

4. **GPU Memory Issues**
   - Clear GPU cache
   - Restart GPU services
   - Rebalance allocations
   - Check for memory leaks

## Automation Scripts

### Daily Tasks
- `daily-maintenance.sh`: Automated daily tasks
- `log-rotation.sh`: Rotate and compress logs
- `cache-cleanup.sh`: Clear temporary files

### Weekly Tasks
- `weekly-backup.sh`: Full backup procedure
- `model-retrain.sh`: Trigger model retraining
- `performance-report.sh`: Generate performance metrics

### Emergency Procedures
- `emergency-stop.sh`: Stop all services immediately
- `data-recovery.sh`: Restore from latest backup
- `rollback-deployment.sh`: Revert to previous version

## Best Practices

1. **Always backup before updates**
2. **Test in staging environment first**
3. **Monitor during deployment**
4. **Keep audit logs**
5. **Document all changes**
6. **Follow change management process**

## Contact Information

### Escalation Path
1. On-call engineer
2. Team lead
3. System architect
4. External support (if needed)

### Documentation
- Runbooks: `/docs/runbooks/`
- Architecture: `/docs/architecture/`
- API docs: `/docs/api/`

## Compliance

- GDPR data handling procedures
- Security audit logs
- Access control documentation
- Incident response procedures