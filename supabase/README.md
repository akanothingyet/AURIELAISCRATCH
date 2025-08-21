# Supabase Integration for AurielAI

## Purpose
Supabase cloud integration for the AurielAI elite video editing service, providing database, authentication, real-time subscriptions, and edge functions.

## Features
- PostgreSQL database with custom schema for video processing
- Row Level Security (RLS) for client isolation
- Real-time subscriptions for processing updates
- Edge functions for serverless compute
- Authentication for 3-person team and elite clients
- Storage buckets for video and model artifacts

## Configuration
The Supabase project is configured through:
- `config.toml` - Main Supabase configuration
- `migrations/` - Database schema migrations
- `functions/` - Edge functions for serverless operations

## Database Schema

### Core Tables
- `video_metadata` - Extended video information with AI analysis results
- `ml_experiments` - MLflow experiment tracking integration
- `client_analytics` - Performance metrics and engagement tracking
- `team_members` - 3-person team authentication and permissions
- `service_accounts` - AI service authentication

### AI Services Schema
- `service_metrics` - Performance metrics for 50+ AI services

## Real-time Channels
- `processing_updates` - Live processing job updates
- `analysis_complete` - AI analysis completion notifications
- `performance_milestone` - Viral detection and milestones
- `system_alerts` - Service failures and high latency alerts

## Edge Functions

### video-metadata
Handles video metadata extraction and storage operations.

### performance-tracker
Tracks video performance across platforms and generates insights.

## Security

### Row Level Security (RLS)
- Client data isolation
- Team member role-based access
- Service account permissions

### Authentication
- Supabase Auth for team members
- Service accounts for AI services
- Future: Client portal access

## Usage

### Local Development
```bash
# Start Supabase locally
npx supabase start

# Run migrations
npx supabase db push

# Deploy edge functions
npx supabase functions deploy
```

### Environment Variables
```bash
SUPABASE_URL=https://[project-id].supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-key
```

## Integration

### With Docker Services
- Each AI service connects using service account credentials
- Real-time updates published to Supabase channels
- Metrics stored in service_metrics table

### With MLflow
- ml_experiments table tracks MLflow experiments
- Model artifacts stored in Supabase storage
- Performance metrics synced bidirectionally

### With Client Dashboard
- Real-time subscriptions for live updates
- Analytics queries via PostgreSQL functions
- Edge functions for complex aggregations

## Migrations

Run migrations in order:
1. `20240101000000_init.sql` - Core schema
2. `20240101000001_auth.sql` - Authentication setup
3. `20240101000002_rls.sql` - Row Level Security
4. `20240101000003_realtime.sql` - Real-time subscriptions
5. `20240101000004_functions.sql` - Database functions

## Monitoring

### Key Metrics
- Database connection pool usage
- Edge function invocations
- Real-time subscription count
- Storage bandwidth usage

### Alerts
- Service failures
- High latency (>5s)
- Database connection exhaustion
- Storage quota warnings

## Backup Strategy
- Automated daily backups via Supabase
- Point-in-time recovery enabled
- Cross-region backup replication (production)

## Performance Optimization
- Indexed queries for common access patterns
- Materialized views for analytics
- Connection pooling for AI services
- Edge function caching

## Troubleshooting

### Common Issues
1. **RLS Policy Violations**: Check user roles and permissions
2. **Real-time Not Working**: Verify table is added to publication
3. **Edge Function Timeout**: Optimize query or increase timeout
4. **Storage Access Denied**: Check bucket policies

### Debug Commands
```sql
-- Check RLS policies
SELECT * FROM pg_policies WHERE tablename = 'video_metadata';

-- Monitor real-time subscriptions
SELECT * FROM pg_stat_replication;

-- View active connections
SELECT * FROM pg_stat_activity;
```

## Future Enhancements
- Client portal with authentication
- Advanced analytics dashboard
- Automated performance reports
- Multi-region deployment
- GraphQL API layer