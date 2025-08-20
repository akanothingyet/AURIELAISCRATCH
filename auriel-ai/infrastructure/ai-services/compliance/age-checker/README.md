# Age Checker Service

## Purpose
Determines appropriate age ratings and restrictions for content to ensure content reaches suitable audiences and complies with rating standards.

## Features
- Violence and intense content assessment
- Language and profanity analysis
- Sexual content and suggestive theme detection
- Substance use identification
- Scary or disturbing imagery evaluation
- Multi-rating system support

## API Endpoints
- `POST /check` - Determine appropriate age rating for content
- `GET /health` - Service health check

## Configuration
- Model: Multi-factor age rating classifier
- GPU Memory: 2GB allocated
- Rating Systems: ESRB, PEGI, MPAA, CERO
- Cultural Context: Localized rating standards

## Input/Output
**Input**: Video file path, rating system preference, cultural context
**Output**: Recommended rating, confidence, content factors, reasoning

## Resource Requirements
- CPU: 3 cores
- Memory: 5GB
- GPU Memory: 2GB