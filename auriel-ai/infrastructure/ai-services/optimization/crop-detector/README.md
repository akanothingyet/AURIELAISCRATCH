# Crop Detector Service

## Purpose
Detects optimal cropping regions for different aspect ratios and platform requirements while maintaining visual impact and composition quality.

## Features
- Subject positioning and importance analysis
- Rule of thirds composition optimization
- Safe area detection for text overlays
- Multi-format optimization support
- Content-aware intelligent cropping
- Face and object priority weighting

## API Endpoints
- `POST /detect` - Detect optimal crop regions for target aspect ratios
- `GET /health` - Service health check

## Configuration
- Model: Custom crop detection model with saliency mapping
- GPU Memory: 2GB allocated
- Supported Ratios: 16:9, 9:16, 1:1, 4:5, 21:9
- Rule of Thirds: Enabled for composition scoring

## Input/Output
**Input**: Video file path, target aspect ratios, composition preferences
**Output**: Crop regions, composition scores, safe areas, subject focus data

## Resource Requirements
- CPU: 2 cores
- Memory: 4GB
- GPU Memory: 2GB