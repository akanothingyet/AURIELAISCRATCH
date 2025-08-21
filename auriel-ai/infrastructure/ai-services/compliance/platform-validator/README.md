# Platform Validator Service

## Purpose
Validates content against specific platform requirements and guidelines to ensure successful distribution across multiple platforms.

## Features
- Technical specification compliance checking
- Content format requirement validation
- Duration and file size limit verification
- Aspect ratio and resolution standards
- Audio specification validation
- Platform-specific feature compliance

## API Endpoints
- `POST /validate` - Validate content against platform requirements
- `GET /health` - Service health check

## Configuration
- Supported Platforms: YouTube, TikTok, Instagram
- Validation Levels: Basic, Comprehensive, Strict
- Technical Requirements: Audio/video codec validation
- Size/Duration Limits: Platform-specific constraints

## Input/Output
**Input**: Video file path, target platforms, validation preferences
**Output**: Platform compliance status, technical/content issues, recommendations

## Resource Requirements
- CPU: 2 cores
- Memory: 4GB
- GPU Memory: 1GB