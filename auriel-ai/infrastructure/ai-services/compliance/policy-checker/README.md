# Policy Checker Service

## Purpose
Validates content against custom policies and compliance rules to ensure content meets specific organizational requirements.

## Features
- Custom rule engine for flexible content validation
- Configurable policy definitions and templates
- Compliance scoring and detailed reporting
- Rule violation detection and tracking
- Policy template management system
- Comprehensive audit trail generation

## API Endpoints
- `POST /check` - Check content against custom policies and rules
- `GET /health` - Service health check

## Configuration
- Rule Engine: Custom policy validation system
- GPU Memory: 1GB allocated
- Compliance Levels: Lenient, Standard, Strict
- Audit Logging: Enabled for compliance tracking

## Input/Output
**Input**: Video file path, policy sets, custom rules, compliance preferences
**Output**: Compliance status, scores, violations, reports, recommendations

## Resource Requirements
- CPU: 2 cores
- Memory: 3GB
- GPU Memory: 1GB