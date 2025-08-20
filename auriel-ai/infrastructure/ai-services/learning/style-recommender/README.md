# Style Recommender Service

## Purpose
Recommends optimal visual and editing styles based on content and target audience to create content that resonates through optimized style choices.

## Features
- Visual style preference analysis by demographics
- Color palette optimization and harmony
- Editing pace and transition style matching
- Typography and text overlay recommendations
- Music and audio style coordination
- Platform-specific style trend integration

## API Endpoints
- `POST /recommend` - Recommend optimal visual and editing styles
- `GET /health` - Service health check

## Configuration
- Model: Aesthetic classifier + color harmony + trend tracker
- GPU Memory: 2GB allocated
- Visual Styles: Minimalist, Cinematic, Vibrant, Professional, Artistic
- Moods: Energetic, Calm, Professional, Fun, Dramatic

## Input/Output
**Input**: Content category, target audience, platform, mood, brand guidelines
**Output**: Style recommendations, color palette, editing/typography/music styles

## Resource Requirements
- CPU: 3 cores
- Memory: 6GB
- GPU Memory: 2GB