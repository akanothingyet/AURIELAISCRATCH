# Composition Analyzer Service

## Purpose
Analyzes visual composition and aesthetic elements in video frames to select visually appealing segments with strong composition for short-form content creation.

## Features
- Rule of thirds adherence analysis
- Leading lines and visual flow detection
- Symmetry and balance assessment
- Visual weight distribution evaluation
- Aesthetic quality scoring using NIMA model
- Depth of field analysis

## API Endpoints
- `POST /analyze` - Analyze visual composition in video
- `GET /health` - Service health check

## Configuration
- Composition Rules: Rule of thirds, leading lines, symmetry, balance, depth of field
- Aesthetic Model: NIMA (Neural Image Assessment)
- Frame Sampling: Every 60th frame for analysis
- Scoring Threshold: 0.6 minimum composition score

## Input/Output
**Input**: Video file path, analysis rules, aesthetic threshold
**Output**: Composition scores, rule adherence, aesthetic ratings, recommendations

## Resource Requirements
- CPU: 2 cores
- Memory: 3GB
- GPU Memory: 1.5GB