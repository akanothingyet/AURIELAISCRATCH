# Sound Effects Detection Service

## Purpose
Detects and classifies sound effects and ambient audio to understand audio context and enhance video segments with appropriate sound design elements.

## Features
- Sound effect classification across 9 major categories
- Ambient sound detection and environmental context
- Audio event timestamps with confidence scoring
- Real-time audio event detection capabilities
- Noise level and intensity measurement
- Temporal smoothing for consistent detection

## API Endpoints
- `POST /detect` - Detect and classify sound effects in audio
- `GET /health` - Service health check

## Configuration
- Model: YAMNet for audio event classification
- Categories: Applause, laughter, impacts, footsteps, doors, vehicles, nature, crowds, mechanical
- Window Size: 0.96 seconds with 0.48 second hop
- Sample Rate: 16kHz for optimal processing

## Input/Output
**Input**: Audio file path, detection categories, confidence threshold, segment analysis
**Output**: Detected effects, ambient sounds, audio events, noise level, quality assessment

## Resource Requirements
- CPU: 2 cores
- Memory: 3GB
- GPU Memory: 1.5GB