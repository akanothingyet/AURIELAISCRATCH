# Message Queues - Asynchronous Processing

Redis-based message queue system for coordinating 50+ AI services in AurielAI's video processing pipeline.

## Structure

```
queues/
├── config/               # Queue configuration files
├── schemas/              # Message schemas and validation
├── workers/              # Queue worker configurations
├── monitoring/           # Queue monitoring and metrics
└── policies/             # Queue policies and priorities
```

## Queue Architecture

### Primary Queues

#### Analysis Queue (`analysis_queue`)
- **Purpose**: Video analysis tasks (scene detection, object recognition)
- **Priority**: High (Elite clients), Medium (Premium clients)
- **Workers**: 12 analysis services
- **Retry Policy**: 3 attempts with exponential backoff

#### Audio Queue (`audio_queue`)
- **Purpose**: Audio processing tasks (speech-to-text, enhancement)
- **Priority**: Medium
- **Workers**: 8 audio services
- **Processing**: Parallel processing for multiple audio tracks

#### Generation Queue (`generation_queue`)
- **Purpose**: Content generation (thumbnails, titles, captions)
- **Priority**: Medium
- **Workers**: 10 generation services
- **Dependencies**: Requires completed analysis results

#### Optimization Queue (`optimization_queue`)
- **Purpose**: Video optimization and enhancement
- **Priority**: High for quality, Medium for speed
- **Workers**: 12 optimization services
- **Resource Intensive**: GPU-heavy processing

#### Compliance Queue (`compliance_queue`)
- **Purpose**: Content compliance and safety checks
- **Priority**: Critical (blocking)
- **Workers**: 6 compliance services
- **Blocking**: Must complete before delivery

#### Learning Queue (`learning_queue`)
- **Purpose**: ML training and model updates
- **Priority**: Low (background processing)
- **Workers**: 4 learning services
- **Scheduling**: Off-peak hours preferred

### Dead Letter Queues
- **Failed Jobs**: Jobs that exceed retry limits
- **Manual Review**: Human intervention required
- **Analysis**: Failure pattern analysis
- **Recovery**: Automated recovery procedures

## Message Schemas

### Video Processing Message
```json
{
  "job_id": "uuid",
  "video_id": "uuid",
  "client_id": "uuid",
  "service_name": "string",
  "priority": "integer",
  "input_data": {
    "video_path": "string",
    "parameters": "object"
  },
  "metadata": {
    "client_tier": "enum",
    "quality_target": "enum",
    "deadline": "timestamp"
  },
  "retry_count": "integer",
  "created_at": "timestamp"
}
```

### Quality Check Message
```json
{
  "job_id": "uuid",
  "video_id": "uuid",
  "quality_scores": {
    "technical_quality": "float",
    "content_quality": "float",
    "overall_score": "float"
  },
  "compliance_status": {
    "copyright_clear": "boolean",
    "content_appropriate": "boolean",
    "platform_compliant": "boolean"
  },
  "recommendations": "array",
  "requires_review": "boolean"
}
```

## Priority System

### Client Tier Priorities
1. **Legendary**: Priority 10 (highest)
2. **Elite**: Priority 7
3. **Premium**: Priority 5
4. **Background Tasks**: Priority 1 (lowest)

### Service Priorities
1. **Compliance**: Critical (blocking)
2. **Analysis**: High (required for downstream)
3. **Optimization**: Medium (quality dependent)
4. **Generation**: Medium (parallel processing)
5. **Learning**: Low (background)

## Queue Monitoring

### Key Metrics
- **Queue Depth**: Number of pending jobs per queue
- **Processing Rate**: Jobs processed per minute
- **Average Wait Time**: Time from queue to processing
- **Success Rate**: Percentage of successful completions
- **Error Rate**: Failed jobs requiring retry

### Alerting Thresholds
- **Queue Depth**: >100 jobs (warning), >500 jobs (critical)
- **Wait Time**: >5 minutes (warning), >15 minutes (critical)
- **Error Rate**: >5% (warning), >10% (critical)
- **Worker Health**: <80% healthy workers (warning)

## Worker Configuration

### Analysis Workers
```yaml
workers:
  scene-detector:
    concurrency: 2
    memory_limit: "6GB"
    gpu_required: true
    timeout: 300
  
  object-detector:
    concurrency: 1
    memory_limit: "8GB"
    gpu_required: true
    timeout: 600
```

### Auto-scaling Rules
- **Scale Up**: Queue depth > 50 jobs for 5 minutes
- **Scale Down**: Queue depth < 10 jobs for 15 minutes
- **Max Instances**: Limited by GPU availability
- **Cooldown**: 10 minutes between scaling events

## Error Handling

### Retry Policies
```python
retry_policy = {
    "max_retries": 3,
    "backoff": "exponential",
    "base_delay": 60,  # seconds
    "max_delay": 900,  # 15 minutes
    "jitter": True
}
```

### Error Categories
1. **Transient Errors**: Network issues, temporary resource unavailability
2. **Configuration Errors**: Invalid parameters, missing dependencies
3. **Data Errors**: Corrupted files, unsupported formats
4. **System Errors**: Out of memory, GPU failures

### Recovery Strategies
- **Automatic Retry**: Transient errors with exponential backoff
- **Route to Alternative**: Try different service instance
- **Degrade Quality**: Lower quality settings for resource constraints
- **Manual Intervention**: Complex errors requiring human review

## Performance Optimization

### Batch Processing
- **Similar Jobs**: Group similar processing tasks
- **Resource Efficiency**: Reduce model loading overhead
- **Parallel Processing**: Multiple videos per GPU when possible

### Prefetching
- **Model Preloading**: Keep frequently used models in memory
- **Data Prefetching**: Download video data before processing
- **Cache Warming**: Populate caches during low-traffic periods

### Resource Scheduling
- **GPU Scheduling**: Prioritize GPU-intensive tasks
- **Memory Management**: Monitor and optimize memory usage
- **I/O Optimization**: Minimize disk and network operations

## Queue Policies

### Fair Queuing
- **Round Robin**: Ensure all clients get processing time
- **Weighted Fair**: Adjust based on client tier
- **Starvation Prevention**: Prevent low-priority jobs from being ignored

### Resource Limits
- **Per-Client Limits**: Maximum concurrent jobs per client
- **Per-Service Limits**: Resource allocation per service type
- **System Limits**: Overall system capacity management

### Quality of Service
- **SLA Enforcement**: Meet service level agreements
- **Priority Inheritance**: High-priority jobs boost dependent tasks
- **Deadline Scheduling**: Time-sensitive processing priorities