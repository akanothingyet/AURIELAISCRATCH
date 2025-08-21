# Motion Analysis Service

## Purpose
Analyzes camera movement and object motion patterns in video content to understand video dynamics and select appropriate motion characteristics for short-form content.

## Features
- Camera movement detection (pan, tilt, zoom, dolly, roll)
- Object motion vector analysis and speed calculation
- Motion intensity scoring for engagement assessment
- Stabilization quality evaluation
- Optical flow analysis for smooth motion detection

## API Endpoints
- `POST /analyze` - Analyze motion patterns in video
- `GET /health` - Service health check

## Configuration
- Optical Flow: Farneback method
- Motion Threshold: 0.1 sensitivity
- Max Tracking Points: 1000 simultaneous
- Frame Analysis: Every 5th frame for efficiency

## Input/Output
**Input**: Video file path, analysis type, sensitivity level
**Output**: Camera motion data, object motion vectors, intensity scores

## Resource Requirements
- CPU: 2 cores
- Memory: 3GB
- GPU Memory: 1GB