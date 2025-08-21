# Engagement Predictor Service

## Purpose
Predicts viewer engagement metrics and interaction patterns to optimize content for maximum audience interaction and platform algorithm performance.

## Features
- Like/dislike ratio prediction
- Comment volume and sentiment forecasting
- Share probability assessment
- Watch time and retention estimation
- Click-through rate prediction
- Subscriber conversion likelihood analysis

## API Endpoints
- `POST /predict` - Predict viewer engagement metrics and interaction patterns
- `GET /health` - Service health check

## Configuration
- Model: Gradient boosting + LSTM for engagement prediction
- GPU Memory: 3GB allocated
- Metrics: Likes, comments, shares, watch time, CTR, conversions
- Multi-dimensional feature engineering

## Input/Output
**Input**: Video file, metadata, platform, historical data, audience info
**Output**: Predicted engagement metrics, interaction hotspots, optimization tips

## Resource Requirements
- CPU: 5 cores
- Memory: 8GB
- GPU Memory: 3GB