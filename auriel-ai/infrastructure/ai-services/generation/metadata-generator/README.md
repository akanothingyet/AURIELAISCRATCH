# Metadata Generator Service

AI service for generating comprehensive video metadata including tags, categories, and SEO data using advanced NLP.

## Features

- SEO-optimized tags and keywords
- Content categorization
- Demographic targeting data
- Platform-specific metadata
- Trending topic alignment
- Accessibility metadata
- Multilingual metadata support

## API Endpoints

### POST /generate
Generate comprehensive video metadata.

**Request:**
```json
{
  "video_data": {
    "title": "Cooking Masterclass",
    "duration": 600,
    "description": "Learn professional cooking techniques"
  },
  "transcript": "Today we'll explore advanced cooking...",
  "target_platforms": ["youtube", "tiktok"],
  "target_language": "en",
  "seo_focus": true,
  "trending_alignment": true
}
```

**Response:**
```json
{
  "primary_metadata": {
    "title_suggestions": ["Ultimate Cooking Masterclass", "Pro Chef Secrets Revealed"],
    "tags": ["cooking", "chef", "recipe", "masterclass"],
    "categories": ["Food & Cooking", "Education"],
    "keywords": ["cooking tips", "chef techniques", "professional cooking"],
    "demographic_targets": {
      "age_range": "25-45",
      "interests": ["cooking", "food", "lifestyle"]
    },
    "seo_score": 0.87,
    "trending_relevance": 0.72
  },
  "platform_specific": {
    "youtube": {
      "tags": ["cooking", "chef", "recipe"],
      "categories": ["Howto & Style"]
    }
  },
  "accessibility_data": {
    "captions_recommended": true,
    "audio_description": false
  },
  "multilingual_tags": {
    "es": ["cocina", "chef", "receta"],
    "fr": ["cuisine", "chef", "recette"]
  },
  "confidence_scores": {
    "categorization": 0.92,
    "keyword_relevance": 0.88
  },
  "processing_time": 1.5
}
```

### GET /health
Health check endpoint.

## Configuration

See `config.yaml` for service configuration including model settings, generation parameters, and platform-specific limits.

## Docker Usage

```bash
docker build -t aurielai/metadata-generator .
docker run -p 8022:8022 aurielai/metadata-generator
```

## Dependencies

- KeyBERT for keyword extraction
- DistilBERT for classification
- Sentence-Transformers for embeddings
- Custom trending analysis models