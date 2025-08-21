# Frame Interpolator Service

## Purpose
Provides AI-powered frame interpolation for smooth motion and higher framerates, enabling high-quality slow-motion effects and fluid video playback.

## Features
- Motion vector estimation and tracking
- Optical flow-based frame synthesis
- Temporal frame interpolation
- Motion blur compensation
- Occlusion detection and handling
- Smooth slow-motion generation

## API Endpoints
- `POST /interpolate` - Generate interpolated frames for smooth motion
- `GET /health` - Service health check

## Configuration
- Model: RIFE-based frame interpolator
- GPU Memory: 6GB allocated
- Interpolation Factors: 2x, 4x, 8x
- Max FPS: 120 frames per second

## Input/Output
**Input**: Video file path, target FPS, interpolation preferences
**Output**: Interpolated video, FPS info, frame counts, quality metrics

## Resource Requirements
- CPU: 6 cores
- Memory: 12GB
- GPU Memory: 6GB