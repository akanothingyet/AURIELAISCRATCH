# Retention Optimizer Service

## Purpose
Optimizes content for viewer retention and watch time maximization through strategic content optimization and attention curve analysis.

## Features
- Drop-off point identification and analysis
- Attention curve optimization strategies
- Hook and engagement timing optimization
- Pacing adjustment recommendations
- Content restructuring suggestions
- Platform-specific retention pattern analysis

## API Endpoints
- `POST /optimize` - Optimize content for viewer retention and watch time
- `GET /health` - Service health check

## Configuration
- Model: Attention curve predictor + pacing optimizer + hook scorer
- GPU Memory: 4GB allocated
- Critical Points: 15s, 30s, 60s, 180s retention markers
- Platform Targets: YouTube 60%, TikTok 80%, Instagram 70%

## Input/Output
**Input**: Video file, platform, content type, retention targets, focus areas
**Output**: Retention curve, drop-off points, suggestions, hook tips, improvements

## Resource Requirements
- CPU: 5 cores
- Memory: 8GB
- GPU Memory: 4GB