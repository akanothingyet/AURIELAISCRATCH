# Music Detection Service

## Purpose
Detects and classifies musical content in audio streams to understand audio composition and enable appropriate background music selection for video segments.

## Features
- Music vs speech vs silence classification
- Genre detection across 8 major categories
- Tempo and rhythm analysis (60-200 BPM range)
- Key detection and musical analysis
- Mood classification for emotional context
- Instrumental vs vocal differentiation
- Music segment timeline extraction

## API Endpoints
- `POST /detect` - Detect and classify musical content
- `GET /health` - Service health check

## Configuration
- Music Threshold: 0.7 confidence for classification
- Minimum Segment: 5 seconds for music detection
- Genres: Pop, Rock, Jazz, Classical, Electronic, Hip-hop, Country, R&B
- Moods: Happy, Sad, Energetic, Calm, Aggressive, Romantic

## Input/Output
**Input**: Audio file path, analysis type, segment detection, genre classification
**Output**: Music classification, segments, genre, tempo, key, mood, confidence

## Resource Requirements
- CPU: 3 cores
- Memory: 4GB
- GPU Memory: 2GB