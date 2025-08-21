# Video Metadata Edge Function

## Purpose
Edge function for handling video metadata operations, including extraction, storage, and retrieval of video information for the AurielAI elite video editing service.

## Features
- Extract video metadata from uploaded files
- Store metadata in Supabase database
- Retrieve metadata for processing jobs
- Validate video formats and specifications
- Calculate processing requirements

## Configuration
Function runs on Supabase Edge runtime with access to:
- Supabase storage buckets
- PostgreSQL database
- Video analysis services

## Usage
```typescript
// POST /video-metadata/extract
{
  "video_id": "uuid",
  "storage_path": "videos/client_id/video.mp4"
}

// GET /video-metadata/:video_id
// Returns complete metadata for video
```

## Integration
- Triggered after video upload to storage
- Called by processing pipeline
- Updates video_metadata table
- Notifies real-time subscribers