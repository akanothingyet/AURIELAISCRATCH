# Logo Recognition Service

AI service for detecting and identifying brand logos in video frames using advanced computer vision.

## Features

- Brand logo detection and classification
- Logo positioning and size analysis
- Brand recognition confidence scoring
- Logo appearance duration tracking
- Brand exposure metrics calculation
- Competitor brand analysis

## API Endpoints

### POST /recognize
Detect and identify brand logos in video frames.

**Request:**
```json
{
  "video_path": "path/to/video.mp4",
  "frame_indices": [100, 200, 300],
  "recognition_config": {
    "min_confidence": 0.7
  },
  "target_brands": ["nike", "adidas", "apple"]
}
```

**Response:**
```json
{
  "detected_logos": [
    {
      "brand_name": "nike",
      "confidence": 0.95,
      "bbox": [150, 80, 120, 60],
      "logo_size": 7200.0,
      "visibility_score": 0.92,
      "frame_index": 100
    }
  ],
  "unique_brands": ["nike", "apple"],
  "total_detections": 15,
  "avg_confidence": 0.87,
  "brand_exposure_time": {
    "nike": 12.5,
    "apple": 8.2
  },
  "processing_time": 3.1
}
```

### GET /health
Health check endpoint.

## Configuration

See `config.yaml` for service configuration including detection models, recognition thresholds, and resource limits.

## Docker Usage

```bash
docker build -t aurielai/logo-recognition .
docker run --gpus all -p 8011:8011 aurielai/logo-recognition
```

## Dependencies

- YOLOv8 for logo detection
- CLIP for brand classification
- OpenCV for image processing
- Custom brand database for recognition