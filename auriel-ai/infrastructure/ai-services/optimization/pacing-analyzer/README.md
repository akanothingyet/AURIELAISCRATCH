# Pacing Analyzer Service

## Purpose
Analyzes video pacing and rhythm to recommend optimal timing for cuts, transitions, and edit points that maintain viewer engagement.

## Features
- Scene duration pattern analysis
- Action intensity curve generation
- Audio-visual synchronization analysis
- Rhythm and tempo detection
- Optimal cut point recommendations
- Multiple pacing style support

## API Endpoints
- `POST /analyze` - Analyze video pacing and get timing recommendations
- `GET /health` - Service health check

## Configuration
- Model: Custom pacing analysis model
- GPU Memory: 3GB allocated
- Analysis Window: 5 seconds with 50% overlap
- Supported Styles: Dynamic, Steady, Slow, Fast

## Input/Output
**Input**: Video file path, target duration, pacing style preferences
**Output**: Pacing scores, recommended cuts, rhythm analysis, optimal segments

## Resource Requirements
- CPU: 4 cores
- Memory: 6GB
- GPU Memory: 3GB