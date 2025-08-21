# Depth Estimation Service

## Purpose
Estimates depth information and 3D structure from 2D video frames to understand spatial composition and enable depth-aware video processing.

## Features
- Monocular depth estimation using MiDaS deep learning model
- High-quality depth map generation for each frame
- 3D scene understanding and structure analysis
- Foreground/background separation capabilities
- Depth-based focus region analysis
- Temporal consistency for smooth depth transitions

## API Endpoints
- `POST /estimate` - Estimate depth information in video
- `GET /health` - Service health check

## Configuration
- Model: MiDaS v2.1 Small for efficiency
- Input Size: 384x384 for optimal performance
- Depth Range: 0.1-10 meters
- Frame Sampling: Every 30th frame

## Input/Output
**Input**: Video file path, model type, output format, frame sampling
**Output**: Base64 depth maps, depth statistics, scene depth, focus analysis

## Resource Requirements
- CPU: 2 cores
- Memory: 4GB
- GPU Memory: 2GB