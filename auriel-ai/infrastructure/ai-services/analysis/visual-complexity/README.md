# Visual Complexity Service

## Purpose
Measures visual complexity and information density in video frames to select segments with appropriate complexity levels for audience engagement and attention retention.

## Features
- Edge density analysis for structural complexity
- Color variety and distribution assessment
- Spatial frequency analysis for detail richness
- Information entropy measurement
- Texture complexity evaluation using GLCM
- Object density assessment

## API Endpoints
- `POST /analyze` - Analyze visual complexity in video
- `GET /health` - Service health check

## Configuration
- Complexity Metrics: Edge density, color variety, entropy, texture, spatial frequency
- Edge Detection: Canny algorithm
- Color Bins: 64 for color variety analysis
- Entropy Window: 8x8 pixel blocks

## Input/Output
**Input**: Video file path, complexity metrics list, sampling rate
**Output**: Complexity scores, detailed metrics, timeline analysis

## Resource Requirements
- CPU: 2 cores
- Memory: 2.5GB
- GPU Memory: 1GB