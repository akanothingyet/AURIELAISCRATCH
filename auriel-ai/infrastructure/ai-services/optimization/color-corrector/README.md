# Color Corrector Service

## Purpose
Provides automatic color correction and grading capabilities to enhance video visual quality and create consistent, professional-looking color profiles.

## Features
- White balance correction
- Exposure and contrast optimization
- Color temperature adjustment
- Saturation and vibrance tuning
- Skin tone preservation
- Multiple style-based color grading options

## API Endpoints
- `POST /correct` - Apply automatic color correction to video
- `GET /health` - Service health check

## Configuration
- Model: Color correction with histogram analysis
- GPU Memory: 3GB allocated
- Styles: Natural, Cinematic, Vibrant, Vintage
- Skin Tone Protection: Enabled

## Input/Output
**Input**: Video file path, correction style, adjustment preferences
**Output**: Color-corrected video, metrics, applied adjustments, quality scores

## Resource Requirements
- CPU: 4 cores
- Memory: 6GB
- GPU Memory: 3GB