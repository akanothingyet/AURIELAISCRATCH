# NSFW Detector Service

## Purpose
Detects not-safe-for-work content in videos to ensure workplace and family-friendly content distribution across platforms.

## Features
- Adult content and nudity detection
- Sexually suggestive imagery identification
- Inappropriate gesture and pose recognition
- Explicit text and graphics detection
- Context-aware content assessment
- Precise timestamp flagging

## API Endpoints
- `POST /detect` - Detect NSFW content in video
- `GET /health` - Service health check

## Configuration
- Model: NSFW classifier with multi-category detection
- GPU Memory: 2GB allocated
- Sensitivity Levels: Low, Medium, High
- Frame Sampling: Configurable analysis frequency

## Input/Output
**Input**: Video file path, sensitivity settings, detection categories
**Output**: NSFW status, risk levels, flagged segments, confidence scores

## Resource Requirements
- CPU: 3 cores
- Memory: 5GB
- GPU Memory: 2GB