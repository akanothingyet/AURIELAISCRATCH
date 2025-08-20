# Brand Safety Service

## Purpose
Ensures content is safe for brand association and advertising by analyzing potential risks and protecting brand reputation.

## Features
- Content sentiment and tone analysis
- Political and controversial topic detection
- Disaster and crisis content identification
- Crime and violence theme assessment
- Misinformation and conspiracy theory detection
- Advertiser-friendly content scoring

## API Endpoints
- `POST /assess` - Assess content for brand safety and advertising suitability
- `GET /health` - Service health check

## Configuration
- Model: Brand safety classifier with sentiment analysis
- GPU Memory: 2GB allocated
- Brand Categories: General, Luxury, Family, Tech, Finance
- Safety Levels: Permissive, Standard, Strict

## Input/Output
**Input**: Video file path, brand category, safety preferences
**Output**: Brand safety status, scores, risk factors, recommendations

## Resource Requirements
- CPU: 3 cores
- Memory: 5GB
- GPU Memory: 2GB