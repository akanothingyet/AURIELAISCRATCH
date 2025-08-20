# NGINX Configuration for AurielAI

## Overview

This directory contains the NGINX configuration for routing and load balancing the 50+ AI services in the AurielAI platform.

## Structure

```
nginx/
├── nginx.conf           # Main NGINX configuration
├── certs/              # SSL certificates
│   ├── localhost.crt   # Public certificate
│   └── localhost.key   # Private key
└── conf.d/             # Server block configurations
    ├── dashboard.conf  # Dashboard routing (port 443)
    ├── api.conf       # API gateway routing (port 8443)
    └── monitoring.conf # Monitoring services (port 9443)
```

## Features

### Load Balancing
- **Least connections** algorithm for optimal distribution
- Health checks with automatic failover
- Service clustering by category (analysis, audio, generation, etc.)

### Security
- SSL/TLS encryption (TLS 1.2 and 1.3)
- Rate limiting for API endpoints
- Basic authentication for monitoring services
- Security headers (XSS, CSRF protection)

### Performance
- Gzip compression
- Client-side caching
- WebSocket support
- Large file upload support (5GB max)

## Service Clusters

### Analysis Services (Port 9001-9010)
- Scene detection, object tracking, face emotion
- Motion analysis, quality assessment
- Visual complexity, color analysis

### Audio Services (Port 9011-9018)
- Speech-to-text, music detection
- Sound effects, audio quality
- Voice emotion, background noise

### Generation Services (Port 9019-9026)
- Thumbnail creation, title generation
- Caption writing, hashtag optimization
- Hook creation, subtitle generation

### Optimization Services (Port 9035-9042)
- Pacing analysis, transition optimization
- Crop detection, stabilization
- Color correction, resolution upscaling

### Compliance Services (Port 9043-9049)
- Copyright checking, content moderation
- Platform validation, age checking
- NSFW detection, brand safety

### Learning Services (Port 9050-9056)
- Performance prediction, trend analysis
- Audience analysis, style recommendation
- Engagement prediction, viral scoring

## SSL Certificate Generation

Generate self-signed certificates for local development:

```bash
# Navigate to certs directory
cd infrastructure/nginx/certs

# Generate certificate and key
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout localhost.key \
  -out localhost.crt \
  -subj "/C=US/ST=State/L=City/O=AurielAI/CN=localhost"

# Set proper permissions
chmod 600 localhost.key
chmod 644 localhost.crt
```

## Access Points

- **Dashboard**: https://localhost
- **API Gateway**: https://localhost:8443/api
- **MLflow**: https://localhost:9443/mlflow
- **Grafana**: https://localhost:9443/grafana
- **Prometheus**: https://localhost:9443/prometheus

## Rate Limiting

- **API Endpoints**: 100 requests/second
- **Upload Endpoints**: 5 requests/minute
- **Connection Limit**: 100 concurrent connections per IP

## Health Checks

All services have health check endpoints:
- Dashboard: `/health`
- API: `/api/health`
- Individual services: `/{service}/health`

## Monitoring

Access monitoring services at https://localhost:9443 with basic auth:
- Username: Set in environment variable
- Password: Set in environment variable

## Troubleshooting

### Common Issues

1. **502 Bad Gateway**
   - Check if the upstream service is running
   - Verify Docker network connectivity
   - Check service logs

2. **SSL Certificate Errors**
   - Accept self-signed certificate in browser
   - Or add certificate to trusted store

3. **Rate Limit Exceeded**
   - Adjust rate limiting zones in nginx.conf
   - Or implement API key authentication

4. **Large File Upload Fails**
   - Check `client_max_body_size` setting
   - Verify timeout settings
   - Check available disk space

## Docker Integration

NGINX runs as a container in the Docker Compose stack:

```yaml
nginx:
  image: nginx:alpine
  volumes:
    - ./infrastructure/nginx/nginx.conf:/etc/nginx/nginx.conf
    - ./infrastructure/nginx/conf.d:/etc/nginx/conf.d
    - ./infrastructure/nginx/certs:/etc/nginx/certs
  ports:
    - "443:443"
    - "8443:8443"
    - "9443:9443"
  networks:
    - auriel-network
```

## Performance Tuning

For production deployment:

1. Increase worker connections
2. Enable caching for static assets
3. Implement CDN for video delivery
4. Use production SSL certificates
5. Enable HTTP/2 push
6. Configure upstream keepalive

## Security Best Practices

1. Use strong SSL certificates
2. Implement OAuth2/JWT authentication
3. Enable WAF (Web Application Firewall)
4. Regular security updates
5. Monitor access logs
6. Implement DDoS protection

## Maintenance

Regular maintenance tasks:
- Rotate logs weekly
- Update SSL certificates before expiry
- Monitor upstream service health
- Review rate limiting thresholds
- Update security headers