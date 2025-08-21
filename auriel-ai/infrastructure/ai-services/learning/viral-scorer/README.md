# Viral Scorer Service

## Purpose
Scores content for viral potential and shareability factors to identify content with high distribution potential and optimize for organic reach.

## Features
- Emotional response trigger analysis
- Novelty and uniqueness factor assessment
- Shareability indicator evaluation
- Timing and relevance scoring
- Social proof element detection
- Cross-platform viral pattern recognition

## API Endpoints
- `POST /score` - Score content for viral potential and shareability
- `GET /health` - Service health check

## Configuration
- Model: Emotion classifier + novelty scorer + trend alignment
- GPU Memory: 3GB allocated
- Viral Threshold: 70+ score for high viral potential
- Emotional Triggers: Surprise, humor, inspiration, outrage, curiosity

## Input/Output
**Input**: Video file, metadata, target platforms, timing context
**Output**: Viral score, shareability factors, emotional triggers, recommendations

## Resource Requirements
- CPU: 4 cores
- Memory: 7GB
- GPU Memory: 3GB