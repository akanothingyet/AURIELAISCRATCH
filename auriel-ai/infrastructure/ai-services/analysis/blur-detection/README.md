# Blur Detection Service

## Purpose
Detects and measures blur levels in video frames for quality assessment and filtering out low-quality segments that may negatively impact viewer engagement.

## Features
- Multi-method blur detection (Laplacian, Sobel, Canny)
- Motion blur detection from camera/object movement
- Defocus blur identification from out-of-focus areas
- Gaussian blur detection from compression artifacts
- Region-based blur analysis for spatial understanding
- Sharpness timeline tracking across video duration

## API Endpoints
- `POST /detect` - Detect blur levels in video
- `GET /health` - Service health check

## Configuration
- Detection Method: Laplacian variance (default)
- Blur Threshold: 100.0 for binary classification
- Region Analysis: Enabled for spatial blur mapping
- Blur Types: Motion, defocus, gaussian detection

## Input/Output
**Input**: Video file path, detection method, blur threshold, region analysis flag
**Output**: Blur scores, binary classification, blur regions, sharpness timeline

## Resource Requirements
- CPU: 2 cores
- Memory: 2GB
- GPU Memory: 0.5GB