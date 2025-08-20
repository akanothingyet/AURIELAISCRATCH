# Speech-to-Text Service

## Purpose
Converts spoken audio to text transcriptions with timestamps for generating captions, analyzing spoken content, and extracting key phrases from video audio.

## Features
- High-accuracy transcription using OpenAI Whisper models
- Word-level and sentence-level timestamp generation
- Automatic language detection and multi-language support
- Voice activity detection for efficient processing
- Optional speaker diarization for multi-speaker content
- Confidence scoring for transcription quality assessment

## API Endpoints
- `POST /transcribe` - Convert speech to text with timestamps
- `GET /health` - Service health check

## Configuration
- Default Model: Whisper Base (good balance of speed/accuracy)
- Supported Languages: 10 major languages
- Chunk Processing: 30-second chunks with 5-second overlap
- VAD: Voice Activity Detection enabled

## Input/Output
**Input**: Audio file path, language preference, model size, timestamp options
**Output**: Full text, timestamped segments, language, confidence, duration

## Resource Requirements
- CPU: 4 cores
- Memory: 6GB
- GPU Memory: 3GB