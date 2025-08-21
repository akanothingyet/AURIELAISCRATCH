# Color Analysis Service

## Purpose
Analyzes color palettes, schemes, and emotional impact of video content to understand visual aesthetics and emotional resonance of color choices.

## Features
- Dominant color extraction using K-means clustering
- Color palette generation with hex codes and RGB values
- Color harmony detection (monochromatic, analogous, complementary, etc.)
- Emotional color mapping and mood analysis
- Color temperature assessment (warm/cool)
- Brand color identification and consistency

## API Endpoints
- `POST /analyze` - Analyze color composition in video
- `GET /health` - Service health check

## Configuration
- Palette Size: 8 dominant colors extracted
- Color Extraction: K-means clustering in LAB color space
- Harmony Types: 5 different color harmony schemes detected
- Frame Sampling: Every 60th frame for analysis

## Input/Output
**Input**: Video file path, palette size, analysis type, frame sampling
**Output**: Dominant colors, palette data, harmony type, emotional tone

## Resource Requirements
- CPU: 2 cores
- Memory: 2.5GB
- GPU Memory: 1GB