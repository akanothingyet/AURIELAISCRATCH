# Content Moderator Service

## Purpose
Moderates content for inappropriate material and policy violations to ensure content meets platform guidelines and community standards.

## Features
- Violence and disturbing content detection
- Hate speech and offensive language analysis
- Inappropriate imagery identification
- Drug and alcohol content detection
- Harassment and bullying indicators
- Platform-specific policy compliance checking

## API Endpoints
- `POST /moderate` - Moderate video content for policy compliance
- `GET /health` - Service health check

## Configuration
- Model: Multi-category content moderation
- GPU Memory: 3GB allocated
- Moderation Levels: Lenient, Standard, Strict
- Platform Profiles: General, YouTube, TikTok, Instagram

## Input/Output
**Input**: Video file path, moderation preferences, platform rules
**Output**: Compliance status, risk categories, violations, recommended actions

## Resource Requirements
- CPU: 4 cores
- Memory: 6GB
- GPU Memory: 3GB