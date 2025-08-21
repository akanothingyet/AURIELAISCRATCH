# Quality Assessment Service

## Purpose
Evaluates technical video quality metrics and visual standards to ensure content meets platform requirements and viral potential standards.

## Features
- Comprehensive quality scoring using multiple metrics
- Resolution and clarity assessment
- Color balance and exposure evaluation
- Noise and artifact detection
- Quality issue identification and recommendations

## API Endpoints
- `POST /assess` - Assess video quality metrics
- `GET /health` - Service health check

## Configuration
- Quality Metrics: SSIM, PSNR, LPIPS, BRISQUE
- Frame Sampling: Every 30th frame for efficiency
- Minimum Quality Score: 0.6 threshold
- Sharpness Threshold: 0.1 sensitivity

## Input/Output
**Input**: Video file path, assessment type, quality threshold
**Output**: Quality scores, technical metrics, issues, recommendations

## Resource Requirements
- CPU: 2 cores
- Memory: 3GB
- GPU Memory: 1GB