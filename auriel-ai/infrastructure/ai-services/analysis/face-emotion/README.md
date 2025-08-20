# Face Emotion Analysis Service

## Purpose
Analyzes facial emotions and expressions in video content to understand emotional impact and audience engagement potential.

## Features
- Multi-face emotion recognition
- Emotion intensity scoring and confidence levels
- Facial landmark detection for expression analysis
- Emotion timeline tracking across video duration
- Support for 7 primary emotion classes

## API Endpoints
- `POST /analyze` - Analyze facial emotions in video
- `GET /health` - Service health check

## Configuration
- Face Detector: MediaPipe
- Emotion Model: FER (Facial Emotion Recognition)
- Max Faces: 10 simultaneous tracking
- Emotion Classes: Angry, Disgust, Fear, Happy, Sad, Surprise, Neutral

## Input/Output
**Input**: Video file path, frame interval, confidence threshold
**Output**: Emotion data, dominant emotion, timeline, face count

## Resource Requirements
- CPU: 2 cores
- Memory: 3GB
- GPU Memory: 1.5GB