# AurielAI Gateway

API Gateway for managing requests across 50+ AI services with intelligent routing, load balancing, and circuit breaking.

## Architecture

The gateway provides:
- **Route Management**: Intelligent routing to AI services
- **Service Discovery**: Automatic service registry and health monitoring
- **Load Balancing**: Round-robin and least-connections algorithms
- **Circuit Breakers**: Fault tolerance and fallback handling
- **Authentication**: Elite client authentication and rate limiting
- **Response Aggregation**: Combining multiple service responses
- **CORS Management**: Cross-origin request handling

## Structure

```
gateway/
├── routes/           # API routing logic
├── middleware/       # Authentication, logging, rate limiting
├── aggregation/      # Response merging and data combination
├── load-balancing/   # Load balancing algorithms
├── circuit-breakers/ # Fault tolerance mechanisms
└── README.md         # This file
```

## Usage

The gateway acts as the single entry point for all AI service requests, providing:
- Unified API interface
- Service health monitoring
- Request/response transformation
- Error handling and fallbacks
- Performance monitoring

## Configuration

Each component is configured via YAML files in the `config/` directory.
See individual service documentation for specific configuration options.