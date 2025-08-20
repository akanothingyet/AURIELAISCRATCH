# Audience Analyzer Service

## Purpose
Analyzes target audiences and viewer preferences for content optimization to maximize viewer engagement and retention through targeted content strategies.

## Features
- Demographic analysis and audience segmentation
- Viewing behavior pattern recognition
- Content preference mapping and analysis
- Engagement timing optimization
- Platform-specific audience insights
- Personalization opportunity identification

## API Endpoints
- `POST /analyze` - Analyze target audience and viewer preferences
- `GET /health` - Service health check

## Configuration
- Model: K-means clustering + LSTM behavior analysis
- GPU Memory: 3GB allocated
- Age Ranges: 13-17, 18-24, 25-34, 35-44, 45-54, 55+
- Interest Categories: Entertainment, Education, Lifestyle, Tech, Gaming

## Input/Output
**Input**: Content category, target demographics, platform, analysis preferences
**Output**: Audience segments, insights, behavior patterns, preferences, timing

## Resource Requirements
- CPU: 4 cores
- Memory: 7GB
- GPU Memory: 3GB