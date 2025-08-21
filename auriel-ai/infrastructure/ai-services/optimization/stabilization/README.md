# Stabilization Service

## Purpose
Provides video stabilization and shake reduction capabilities to improve video quality and create professional-looking footage from handheld sources.

## Features
- Camera motion pattern analysis
- Shake intensity and frequency detection
- Optical flow-based stabilization
- Rolling shutter correction
- Smooth motion path generation
- Adaptive crop compensation

## API Endpoints
- `POST /stabilize` - Stabilize video and reduce camera shake
- `GET /health` - Service health check

## Configuration
- Model: Video stabilization with optical flow analysis
- GPU Memory: 4GB allocated
- Smoothness Factor: 30 frames for motion averaging
- Max Crop: 10% for compensation

## Input/Output
**Input**: Video file path, stabilization strength, correction preferences
**Output**: Stabilized video path, shake reduction metrics, motion analysis

## Resource Requirements
- CPU: 6 cores
- Memory: 8GB
- GPU Memory: 4GB