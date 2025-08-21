# Click-Through Predictor Service

AI service for predicting video click-through rates using advanced machine learning models.

## Features

- Thumbnail attractiveness scoring
- Title engagement prediction
- Audience targeting optimization
- Platform-specific CTR modeling
- A/B testing prediction
- Trend-based adjustments
- Real-time model updates

## API Endpoints

### POST /predict
Predict video click-through rates.

**Request:**
```json
{
  "video_metadata": {
    "title": "Amazing Life Hacks You Need to Know",
    "description": "Discover incredible life hacks...",
    "duration": 180,
    "category": "lifestyle"
  },
  "thumbnail_features": {
    "has_face": true,
    "color_scheme": "bright",
    "text_overlay": true,
    "visual_complexity": 0.7
  },
  "target_audience": {
    "age_range": "18-35",
    "interests": ["lifestyle", "productivity"],
    "platform_behavior": "high_engagement"
  },
  "platform": "youtube",
  "historical_performance": {
    "avg_ctr": 0.045,
    "subscriber_count": 50000
  }
}
```

**Response:**
```json
{
  "primary_prediction": {
    "predicted_ctr": 0.067,
    "confidence_interval": [0.061, 0.073],
    "feature_importance": {
      "thumbnail_face": 0.25,
      "title_length": 0.18,
      "trending_keywords": 0.15
    },
    "optimization_suggestions": [
      "Add emotional expression to face in thumbnail",
      "Optimize title length to 60-70 characters"
    ],
    "risk_factors": [
      "High competition in category",
      "Upload time not optimal"
    ]
  },
  "platform_predictions": {
    "youtube": {
      "predicted_ctr": 0.067
    },
    "tiktok": {
      "predicted_ctr": 0.089
    }
  },
  "benchmark_comparison": {
    "category_average": 0.042,
    "channel_average": 0.055,
    "platform_average": 0.038
  },
  "model_version": "v2.1.0",
  "processing_time": 0.8
}
```

### POST /retrain
Retrain CTR prediction models with new data.

### GET /health
Health check endpoint.

## Configuration

See `config.yaml` for service configuration including model algorithms, feature selection, and retraining parameters.

## Docker Usage

```bash
docker build -t aurielai/click-through-predictor .
docker run -p 8030:8030 aurielai/click-through-predictor
```

## Dependencies

- XGBoost for primary predictions
- LightGBM and CatBoost for ensemble
- MLflow for experiment tracking
- Optuna for hyperparameter optimization