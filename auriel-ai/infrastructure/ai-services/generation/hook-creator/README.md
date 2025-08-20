# Hook Creator Service

AI service for generating compelling video hooks and opening statements using advanced NLG techniques.

## Features

- Attention-grabbing opening lines
- Curiosity-driven hooks
- Platform-specific optimization
- A/B testing variations
- Emotional appeal generation
- Trend-based suggestions
- Hook performance prediction

## API Endpoints

### POST /create
Generate compelling video hooks.

**Request:**
```json
{
  "video_content": {
    "title": "Amazing Life Hacks",
    "topic": "productivity",
    "duration": 240
  },
  "target_audience": "millennials",
  "platform": "youtube",
  "hook_style": "curiosity",
  "max_length": 120,
  "variations_count": 8
}
```

**Response:**
```json
{
  "hooks": [
    {
      "text": "What if I told you that 3 minutes could change your entire day?",
      "style": "curiosity",
      "emotional_score": 0.82,
      "curiosity_score": 0.95,
      "predicted_retention": 0.78,
      "character_count": 62
    }
  ],
  "best_hook": {
    "text": "What if I told you that 3 minutes could change your entire day?",
    "style": "curiosity",
    "emotional_score": 0.82,
    "curiosity_score": 0.95,
    "predicted_retention": 0.78,
    "character_count": 62
  },
  "avg_predicted_retention": 0.73,
  "style_distribution": {
    "curiosity": 4,
    "emotional": 2,
    "direct": 2
  },
  "processing_time": 2.1
}
```

### GET /health
Health check endpoint.

## Configuration

See `config.yaml` for service configuration including model settings, generation parameters, and platform-specific optimizations.

## Docker Usage

```bash
docker build -t aurielai/hook-creator .
docker run -p 8021:8021 aurielai/hook-creator
```

## Dependencies

- GPT-4 for primary hook generation
- GPT-3.5-turbo for fallback generation
- Custom retention prediction models
- Emotional analysis libraries