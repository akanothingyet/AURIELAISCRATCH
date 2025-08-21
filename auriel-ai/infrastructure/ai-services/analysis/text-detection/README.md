# Text Detection Service

AI service for detecting and extracting text from video frames using advanced OCR techniques.

## Features

- Multi-language text detection and recognition
- Text region localization with bounding boxes
- Font size and style analysis
- Text readability scoring
- Language detection
- Text density analysis for video segments

## API Endpoints

### POST /detect
Detect and extract text from video frames.

**Request:**
```json
{
  "video_path": "path/to/video.mp4",
  "frame_indices": [100, 200, 300],
  "detection_config": {
    "min_confidence": 0.6
  },
  "languages": ["en", "es"]
}
```

**Response:**
```json
{
  "text_regions": [
    {
      "text": "Sample Text",
      "confidence": 0.95,
      "bbox": [100, 50, 200, 30],
      "font_size": 24.0,
      "language": "en"
    }
  ],
  "total_text_count": 15,
  "avg_confidence": 0.87,
  "readability_score": 0.92,
  "text_density": 0.15,
  "processing_time": 2.3
}
```

### GET /health
Health check endpoint.

## Configuration

See `config.yaml` for service configuration options including OCR engine settings, detection thresholds, and resource limits.

## Docker Usage

```bash
docker build -t aurielai/text-detection .
docker run -p 8010:8010 aurielai/text-detection
```

## Dependencies

- EasyOCR for text detection
- Tesseract OCR as fallback
- OpenCV for image processing
- Transformers for language detection