# Object Tracking Service

## Purpose
Tracks objects across video frames to maintain continuity analysis and understand object movement patterns throughout the video timeline.

## Features
- Multi-object tracking with trajectory analysis
- Continuity scoring for object appearances
- Object lifecycle tracking (appearance/disappearance events)
- Real-time tracking capabilities
- Configurable tracking algorithms

## API Endpoints
- `POST /track` - Track objects in video
- `GET /health` - Service health check

## Configuration
- Model: YOLOv8 for detection + ByteTrack for tracking
- GPU Memory: 2GB allocated
- Max Objects: 300 simultaneous tracking
- Track Buffer: 30 frames for lost objects

## Input/Output
**Input**: Video file path, optional frame range
**Output**: Object tracks, continuity scores, object counts

## Resource Requirements
- CPU: 2 cores
- Memory: 4GB
- GPU Memory: 2GB