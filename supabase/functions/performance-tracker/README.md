# Performance Tracker Edge Function

## Purpose
Edge function for tracking video performance metrics across platforms and generating analytics insights for elite clients.

## Features
- Collect performance metrics from multiple platforms
- Calculate engagement rates and viral indicators
- Generate performance reports
- Predict future performance trends
- Trigger alerts for performance milestones

## Configuration
Integrates with:
- YouTube Analytics API
- TikTok Analytics API
- Instagram Insights API
- Client analytics dashboard

## Usage
```typescript
// POST /performance-tracker/track
{
  "video_id": "uuid",
  "platform": "youtube",
  "metrics": {
    "views": 10000,
    "likes": 500,
    "comments": 50
  }
}

// GET /performance-tracker/report/:client_id
// Returns performance report for client
```

## Integration
- Scheduled cron job for metric collection
- Real-time updates via webhooks
- Updates client_analytics table
- Sends notifications for milestones