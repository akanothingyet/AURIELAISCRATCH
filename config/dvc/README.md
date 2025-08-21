# DVC Configuration for AurielAI

## Purpose
Data Version Control (DVC) configuration for managing video datasets, ML models, and feature versioning in the AurielAI elite video editing service.

## Features
- Version control for large video files and ML models
- Reproducible ML pipelines for 50+ AI services
- Efficient storage with deduplication
- S3-compatible remote storage
- Team collaboration with shared cache
- Automated model deployment tracking

## Configuration

### Remote Storage
- **Production**: S3 bucket with intelligent tiering
- **Staging**: Temporary S3 storage with 30-day retention
- **Development**: Local cache or MinIO
- **Backup**: Cross-region S3 with immutable backups

### Storage Classes
- **Videos**: INTELLIGENT_TIERING for cost optimization
- **Models**: STANDARD_IA for infrequent access
- **Features**: STANDARD for active use
- **Metrics**: STANDARD for quick access

## Usage

### Initialize DVC
```bash
# Initialize DVC in project
dvc init

# Add remote storage
dvc remote add -d s3-storage s3://aurielai-data/dvc-storage

# Configure AWS credentials
dvc remote modify s3-storage profile aurielai
```

### Track Data
```bash
# Add video dataset
dvc add data/raw_videos/

# Add trained model
dvc add models/scene_detector/

# Commit DVC files
git add data/raw_videos.dvc models/scene_detector.dvc .gitignore
git commit -m "Add video dataset and scene detector model"
```

### Run Pipeline
```bash
# Run entire pipeline
dvc repro

# Run specific stage
dvc repro train_scene_detector

# Run with specific parameters
dvc repro -p train.epochs=50
```

### Push/Pull Data
```bash
# Push data to remote
dvc push

# Pull data from remote
dvc pull

# Pull specific files
dvc pull data/raw_videos.dvc
```

### Manage Experiments
```bash
# Run experiment
dvc exp run -n experiment_001

# Compare experiments
dvc exp diff

# Apply best experiment
dvc exp apply experiment_001
```

## Pipeline Stages

### 1. prepare_videos
- Standardizes video formats
- Normalizes resolution and FPS
- Extracts audio tracks

### 2. extract_features
- Extracts visual features
- Processes audio features
- Generates embeddings

### 3. train_[service]
- Trains individual AI service models
- Tracks hyperparameters and metrics
- Saves model artifacts

### 4. evaluate_models
- Runs test set evaluation
- Generates performance metrics
- Creates visualization plots

### 5. package_models
- Packages models for deployment
- Creates metadata files
- Generates versioned artifacts

### 6. deploy_to_staging
- Deploys models to staging environment
- Updates service configurations
- Validates deployment

## Storage Organization

```
s3://aurielai-data/
├── videos/
│   ├── raw/           # Original client videos
│   ├── processed/     # Processed videos
│   └── clips/         # Generated clips
├── models/
│   ├── scene_detector/
│   ├── object_detector/
│   └── [other_services]/
├── features/
│   ├── extracted/     # Raw features
│   └── preprocessed/  # Processed features
└── datasets/
    ├── training/
    ├── validation/
    └── test/
```

## Best Practices

### Video Management
- Use `.dvcignore` to exclude test videos
- Implement lifecycle policies for cost optimization
- Use chunked uploads for large files

### Model Versioning
- Tag production models
- Keep last 10 versions
- Archive old experiments

### Pipeline Optimization
- Use cache for intermediate results
- Parallelize independent stages
- Monitor storage costs

## Troubleshooting

### Common Issues

1. **Slow uploads/downloads**
   - Adjust `performance.jobs` in remote.yaml
   - Check bandwidth limits
   - Use closer AWS region

2. **Storage costs high**
   - Review lifecycle policies
   - Clean up old experiments
   - Use intelligent tiering

3. **Pipeline failures**
   - Check `dvc dag` for dependencies
   - Verify data availability with `dvc status`
   - Review logs in `.dvc/tmp`

### Debug Commands
```bash
# Check pipeline status
dvc status

# Visualize pipeline
dvc dag

# Check remote storage
dvc remote list

# Verify cache
dvc cache dir

# Clean cache
dvc gc -w
```

## Integration

### With MLflow
- DVC tracks data versions
- MLflow tracks experiments
- Models linked between systems

### With CI/CD
- GitHub Actions run DVC pipelines
- Automated model training on data changes
- Deployment triggered by model updates

### With Docker
- DVC cache mounted as volume
- Models pulled during container build
- Shared cache for team collaboration

## Security

### Access Control
- IAM roles for different team members
- Encrypted storage with SSE-S3
- VPC endpoints for private access

### Audit Trail
- All DVC operations logged
- Git commits track DVC file changes
- S3 access logs for compliance

## Future Enhancements
- GPU-accelerated feature extraction
- Distributed training support
- Real-time data streaming
- Automated data quality checks
- Model registry integration