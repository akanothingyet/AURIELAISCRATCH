# Description Generator Service

AI service for generating compelling video descriptions and summaries using advanced NLG techniques.

## Features

- Video content summaries and descriptions
- SEO-optimized content generation
- Platform-specific formatting
- Keyword integration and density control
- Call-to-action generation
- Multi-language support
- Hashtag generation

## API Endpoints

### POST /generate
Generate compelling video descriptions.

**Request:**
```json
{
  "video_metadata": {
    "title": "Amazing Cooking Tips",
    "duration": 180,
    "category": "cooking"
  },
  "transcript": "Today I'll show you...",
  "target_platform": "youtube",
  "tone": "engaging",
  "max_length": 3000,
  "keywords": ["cooking", "tips", "recipe"],
  "include_cta": true
}
```

**Response:**
```json
{
  "primary_description": "Discover amazing cooking tips that will transform your kitchen skills...",
  "short_description": "Quick cooking tips for better meals!",
  "seo_description": "Learn essential cooking tips and techniques to improve your culinary skills...",
  "hashtags": ["#cooking", "#tips", "#recipe", "#foodie"],
  "keywords_used": ["cooking", "tips", "recipe"],
  "readability_score": 8.5,
  "character_count": 2847,
  "processing_time": 1.8
}
```

### GET /health
Health check endpoint.

## Configuration

See `config.yaml` for service configuration including model settings, generation parameters, and platform-specific limits.

## Docker Usage

```bash
docker build -t aurielai/description-generator .
docker run -p 8020:8020 aurielai/description-generator
```

## Dependencies

- GPT-3.5-turbo for primary generation
- BART for fallback generation
- SpaCy for text processing
- TextStat for readability analysis