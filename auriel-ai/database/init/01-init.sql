-- AurielAI Database Initialization Script
-- Creates initial database structure and seed data for Docker deployment

-- Create application database if it doesn't exist
SELECT 'CREATE DATABASE aurielai'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'aurielai');

-- Connect to the application database
\c aurielai;

-- Source the schema files
\i /docker-entrypoint-initdb.d/schemas/001_core_tables.sql
\i /docker-entrypoint-initdb.d/schemas/002_ml_tables.sql

-- ============================================================================
-- INITIAL AI SERVICES REGISTRATION
-- ============================================================================

-- Register all 50+ AI services
INSERT INTO ai_services (name, category, version, docker_image, resource_requirements) VALUES
    -- Analysis Services (12 services)
    ('scene-detector', 'analysis', '1.0.0', 'aurielai/scene-detector:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 2}'),
    ('scene-classifier', 'analysis', '1.0.0', 'aurielai/scene-classifier:latest', '{"gpu": true, "memory_gb": 4, "cpu_cores": 2}'),
    ('scene-quality', 'analysis', '1.0.0', 'aurielai/scene-quality:latest', '{"gpu": true, "memory_gb": 4, "cpu_cores": 2}'),
    ('object-detector', 'analysis', '1.0.0', 'aurielai/object-detector:latest', '{"gpu": true, "memory_gb": 8, "cpu_cores": 4}'),
    ('face-detector', 'analysis', '1.0.0', 'aurielai/face-detector:latest', '{"gpu": true, "memory_gb": 4, "cpu_cores": 2}'),
    ('text-detector', 'analysis', '1.0.0', 'aurielai/text-detector:latest', '{"gpu": true, "memory_gb": 4, "cpu_cores": 2}'),
    ('motion-tracker', 'analysis', '1.0.0', 'aurielai/motion-tracker:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}'),
    ('action-detector', 'analysis', '1.0.0', 'aurielai/action-detector:latest', '{"gpu": true, "memory_gb": 8, "cpu_cores": 4}'),
    ('color-analyzer', 'analysis', '1.0.0', 'aurielai/color-analyzer:latest', '{"gpu": false, "memory_gb": 2, "cpu_cores": 2}'),
    ('lighting-analyzer', 'analysis', '1.0.0', 'aurielai/lighting-analyzer:latest', '{"gpu": true, "memory_gb": 3, "cpu_cores": 2}'),
    ('composition-analyzer', 'analysis', '1.0.0', 'aurielai/composition-analyzer:latest', '{"gpu": true, "memory_gb": 4, "cpu_cores": 2}'),
    ('stability-analyzer', 'analysis', '1.0.0', 'aurielai/stability-analyzer:latest', '{"gpu": false, "memory_gb": 3, "cpu_cores": 2}'),
    
    -- Audio Services (8 services)
    ('speech-to-text', 'audio', '1.0.0', 'aurielai/speech-to-text:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}'),
    ('speaker-identification', 'audio', '1.0.0', 'aurielai/speaker-identification:latest', '{"gpu": false, "memory_gb": 4, "cpu_cores": 4}'),
    ('voice-sentiment', 'audio', '1.0.0', 'aurielai/voice-sentiment:latest', '{"gpu": true, "memory_gb": 3, "cpu_cores": 2}'),
    ('music-detector', 'audio', '1.0.0', 'aurielai/music-detector:latest', '{"gpu": true, "memory_gb": 4, "cpu_cores": 2}'),
    ('sound-classifier', 'audio', '1.0.0', 'aurielai/sound-classifier:latest', '{"gpu": true, "memory_gb": 3, "cpu_cores": 2}'),
    ('audio-enhancer', 'audio', '1.0.0', 'aurielai/audio-enhancer:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}'),
    ('volume-analyzer', 'audio', '1.0.0', 'aurielai/volume-analyzer:latest', '{"gpu": false, "memory_gb": 2, "cpu_cores": 2}'),
    ('rhythm-detector', 'audio', '1.0.0', 'aurielai/rhythm-detector:latest', '{"gpu": false, "memory_gb": 3, "cpu_cores": 2}'),
    
    -- Generation Services (10 services)
    ('thumbnail-generator', 'generation', '1.0.0', 'aurielai/thumbnail-generator:latest', '{"gpu": true, "memory_gb": 8, "cpu_cores": 4}'),
    ('title-overlay', 'generation', '1.0.0', 'aurielai/title-overlay:latest', '{"gpu": true, "memory_gb": 4, "cpu_cores": 2}'),
    ('caption-generator', 'generation', '1.0.0', 'aurielai/caption-generator:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}'),
    ('title-creator', 'generation', '1.0.0', 'aurielai/title-creator:latest', '{"gpu": true, "memory_gb": 4, "cpu_cores": 2}'),
    ('description-writer', 'generation', '1.0.0', 'aurielai/description-writer:latest', '{"gpu": true, "memory_gb": 4, "cpu_cores": 2}'),
    ('hashtag-generator', 'generation', '1.0.0', 'aurielai/hashtag-generator:latest', '{"gpu": true, "memory_gb": 3, "cpu_cores": 2}'),
    ('metadata-enricher', 'generation', '1.0.0', 'aurielai/metadata-enricher:latest', '{"gpu": false, "memory_gb": 4, "cpu_cores": 2}'),
    ('seo-optimizer', 'generation', '1.0.0', 'aurielai/seo-optimizer:latest', '{"gpu": false, "memory_gb": 3, "cpu_cores": 2}'),
    ('trend-adapter', 'generation', '1.0.0', 'aurielai/trend-adapter:latest', '{"gpu": false, "memory_gb": 4, "cpu_cores": 2}'),
    ('transition-generator', 'generation', '1.0.0', 'aurielai/transition-generator:latest', '{"gpu": true, "memory_gb": 8, "cpu_cores": 4}'),
    
    -- Optimization Services (12 services)
    ('pace-optimizer', 'optimization', '1.0.0', 'aurielai/pace-optimizer:latest', '{"gpu": true, "memory_gb": 8, "cpu_cores": 4}'),
    ('cut-optimizer', 'optimization', '1.0.0', 'aurielai/cut-optimizer:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}'),
    ('attention-mapper', 'optimization', '1.0.0', 'aurielai/attention-mapper:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}'),
    ('video-enhancer', 'optimization', '1.0.0', 'aurielai/video-enhancer:latest', '{"gpu": true, "memory_gb": 12, "cpu_cores": 6}'),
    ('color-grader', 'optimization', '1.0.0', 'aurielai/color-grader:latest', '{"gpu": true, "memory_gb": 8, "cpu_cores": 4}'),
    ('stabilizer', 'optimization', '1.0.0', 'aurielai/stabilizer:latest', '{"gpu": true, "memory_gb": 10, "cpu_cores": 6}'),
    ('encoder-optimizer', 'optimization', '1.0.0', 'aurielai/encoder-optimizer:latest', '{"gpu": false, "memory_gb": 8, "cpu_cores": 8}'),
    ('bitrate-optimizer', 'optimization', '1.0.0', 'aurielai/bitrate-optimizer:latest', '{"gpu": false, "memory_gb": 6, "cpu_cores": 6}'),
    ('format-converter', 'optimization', '1.0.0', 'aurielai/format-converter:latest', '{"gpu": false, "memory_gb": 8, "cpu_cores": 8}'),
    ('aspect-ratio-adapter', 'optimization', '1.0.0', 'aurielai/aspect-ratio-adapter:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}'),
    ('duration-optimizer', 'optimization', '1.0.0', 'aurielai/duration-optimizer:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}'),
    ('engagement-optimizer', 'optimization', '1.0.0', 'aurielai/engagement-optimizer:latest', '{"gpu": true, "memory_gb": 8, "cpu_cores": 4}'),
    
    -- Compliance Services (6 services)
    ('copyright-detector', 'compliance', '1.0.0', 'aurielai/copyright-detector:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}'),
    ('content-moderator', 'compliance', '1.0.0', 'aurielai/content-moderator:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}'),
    ('violence-detector', 'compliance', '1.0.0', 'aurielai/violence-detector:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}'),
    ('language-filter', 'compliance', '1.0.0', 'aurielai/language-filter:latest', '{"gpu": true, "memory_gb": 4, "cpu_cores": 2}'),
    ('policy-checker', 'compliance', '1.0.0', 'aurielai/policy-checker:latest', '{"gpu": false, "memory_gb": 4, "cpu_cores": 2}'),
    ('age-rating', 'compliance', '1.0.0', 'aurielai/age-rating:latest', '{"gpu": true, "memory_gb": 4, "cpu_cores": 2}'),
    
    -- Learning Services (4 services)
    ('performance-predictor', 'learning', '1.0.0', 'aurielai/performance-predictor:latest', '{"gpu": true, "memory_gb": 8, "cpu_cores": 4}'),
    ('trend-analyzer', 'learning', '1.0.0', 'aurielai/trend-analyzer:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}'),
    ('rl-coordinator', 'learning', '1.0.0', 'aurielai/rl-coordinator:latest', '{"gpu": true, "memory_gb": 12, "cpu_cores": 6}'),
    ('preference-learner', 'learning', '1.0.0', 'aurielai/preference-learner:latest', '{"gpu": true, "memory_gb": 6, "cpu_cores": 4}');

-- ============================================================================
-- INITIAL RL ENVIRONMENTS
-- ============================================================================

INSERT INTO rl_environments (name, environment_type, state_space_dim, action_space_dim, reward_function_type, config) VALUES
    ('video-editing-env', 'video_editing', 256, 20, 'engagement_weighted', 
     '{"max_cuts": 50, "min_segment_length": 2.0, "max_segment_length": 30.0, "quality_weight": 0.3, "engagement_weight": 0.7}'),
    ('pacing-optimization-env', 'pacing', 128, 10, 'attention_retention', 
     '{"attention_window": 15.0, "pace_variance_penalty": 0.1, "smooth_transition_reward": 0.2}'),
    ('quality-enhancement-env', 'quality', 192, 15, 'quality_improvement', 
     '{"min_quality_threshold": 0.8, "enhancement_cost_weight": 0.1, "processing_time_penalty": 0.05}');

-- ============================================================================
-- INITIAL ML MODELS
-- ============================================================================

INSERT INTO ml_models (name, version, model_type, framework, task_category, model_path, is_active, is_production) VALUES
    ('scene-detector-v1', '1.0.0', 'vision', 'pytorch', 'analysis', '/models/scene_detector_v1.pth', true, true),
    ('object-detector-yolo', '1.0.0', 'vision', 'pytorch', 'analysis', '/models/yolo_object_detector.pth', true, true),
    ('face-recognition-resnet', '1.0.0', 'vision', 'pytorch', 'analysis', '/models/face_recognition_resnet.pth', true, true),
    ('speech-to-text-whisper', '1.0.0', 'audio', 'pytorch', 'audio', '/models/whisper_large.pth', true, true),
    ('sentiment-bert', '1.0.0', 'nlp', 'pytorch', 'audio', '/models/sentiment_bert.pth', true, true),
    ('thumbnail-generator-gan', '1.0.0', 'vision', 'pytorch', 'generation', '/models/thumbnail_gan.pth', true, true),
    ('video-enhancer-esrgan', '1.0.0', 'vision', 'pytorch', 'optimization', '/models/esrgan_video.pth', true, true),
    ('engagement-predictor-lstm', '1.0.0', 'multimodal', 'pytorch', 'learning', '/models/engagement_lstm.pth', true, true);

-- ============================================================================
-- DEMO CLIENT AND PROJECT
-- ============================================================================

-- Create a demo elite client
INSERT INTO clients (id, email, name, company, tier, timezone, is_active) VALUES
    ('00000000-0000-0000-0000-000000000001', 'demo@aurielai.com', 'Demo Elite Client', 'AurielAI Demo Corp', 'elite', 'UTC', true);

-- Create a demo project
INSERT INTO projects (id, client_id, name, description, target_platforms, quality_target) VALUES
    ('00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000001', 
     'Demo Video Project', 'Demonstration project for AurielAI capabilities', 
     ARRAY['youtube', 'tiktok', 'instagram'], 'elite');

-- ============================================================================
-- PERFORMANCE VIEWS
-- ============================================================================

-- View for service health monitoring
CREATE VIEW service_health_overview AS
SELECT 
    s.name,
    s.category,
    s.health_status,
    s.last_health_check,
    COUNT(pj.id) as active_jobs,
    AVG(pj.processing_time_ms) as avg_processing_time,
    (COUNT(CASE WHEN pj.status = 'completed' THEN 1 END)::float / NULLIF(COUNT(pj.id), 0)) as success_rate
FROM ai_services s
LEFT JOIN processing_jobs pj ON s.id = pj.service_id 
    AND pj.created_at > NOW() - INTERVAL '24 hours'
WHERE s.is_active = true
GROUP BY s.id, s.name, s.category, s.health_status, s.last_health_check;

-- View for client project overview
CREATE VIEW client_project_overview AS
SELECT 
    c.name as client_name,
    c.tier,
    p.name as project_name,
    COUNT(v.id) as total_videos,
    COUNT(CASE WHEN v.status = 'completed' THEN 1 END) as completed_videos,
    COUNT(CASE WHEN v.status IN ('queued', 'analyzing', 'processing', 'generating', 'optimizing') THEN 1 END) as processing_videos,
    AVG(v.overall_quality_score) as avg_quality_score,
    MAX(v.created_at) as last_upload
FROM clients c
LEFT JOIN projects p ON c.id = p.client_id
LEFT JOIN videos v ON p.id = v.project_id
WHERE c.is_active = true AND p.is_active = true
GROUP BY c.id, c.name, c.tier, p.id, p.name;

-- View for video processing pipeline status
CREATE VIEW video_pipeline_status AS
SELECT 
    v.id as video_id,
    v.title,
    v.status,
    v.priority,
    c.name as client_name,
    p.name as project_name,
    COUNT(pj.id) as total_jobs,
    COUNT(CASE WHEN pj.status = 'completed' THEN 1 END) as completed_jobs,
    COUNT(CASE WHEN pj.status = 'failed' THEN 1 END) as failed_jobs,
    v.processing_started_at,
    v.processing_completed_at,
    EXTRACT(EPOCH FROM (COALESCE(v.processing_completed_at, NOW()) - v.processing_started_at))/60 as processing_time_minutes
FROM videos v
LEFT JOIN clients c ON v.client_id = c.id
LEFT JOIN projects p ON v.project_id = p.id
LEFT JOIN processing_jobs pj ON v.id = pj.video_id
GROUP BY v.id, v.title, v.status, v.priority, c.name, p.name, v.processing_started_at, v.processing_completed_at;

-- ============================================================================
-- MATERIALIZED VIEWS FOR ANALYTICS
-- ============================================================================

-- Materialized view for performance analytics (refreshed hourly)
CREATE MATERIALIZED VIEW mv_hourly_performance AS
SELECT 
    DATE_TRUNC('hour', mp.measured_at) as hour,
    m.name as model_name,
    m.model_type,
    s.category as service_category,
    AVG(mp.accuracy) as avg_accuracy,
    AVG(mp.inference_time_ms) as avg_inference_time,
    AVG(mp.gpu_utilization) as avg_gpu_utilization,
    COUNT(*) as measurement_count
FROM model_performance mp
JOIN ml_models m ON mp.model_id = m.id
JOIN ai_services s ON mp.service_id = s.id
WHERE mp.measured_at > NOW() - INTERVAL '7 days'
GROUP BY DATE_TRUNC('hour', mp.measured_at), m.name, m.model_type, s.category;

-- Create indexes on materialized view
CREATE INDEX idx_mv_hourly_performance_hour ON mv_hourly_performance(hour);
CREATE INDEX idx_mv_hourly_performance_model ON mv_hourly_performance(model_name);

-- ============================================================================
-- FUNCTIONS FOR COMMON OPERATIONS
-- ============================================================================

-- Function to get next video in processing queue
CREATE OR REPLACE FUNCTION get_next_video_for_processing(service_name TEXT)
RETURNS TABLE(video_id UUID, client_tier client_tier, priority INTEGER) AS $$
BEGIN
    RETURN QUERY
    SELECT DISTINCT v.id, c.tier, v.priority
    FROM videos v
    JOIN clients c ON v.client_id = c.id
    LEFT JOIN processing_jobs pj ON v.id = pj.video_id 
        AND pj.service_id = (SELECT id FROM ai_services WHERE name = service_name)
    WHERE v.status IN ('queued', 'analyzing', 'processing', 'generating', 'optimizing')
        AND (pj.id IS NULL OR pj.status = 'failed')
        AND c.is_active = true
    ORDER BY 
        c.tier DESC, -- Elite clients first
        v.priority DESC, -- Higher priority first
        v.created_at ASC -- Older videos first
    LIMIT 1;
END;
$$ LANGUAGE plpgsql;

-- Function to update service health
CREATE OR REPLACE FUNCTION update_service_health(service_name TEXT, health VARCHAR(20))
RETURNS VOID AS $$
BEGIN
    UPDATE ai_services 
    SET health_status = health, last_health_check = NOW()
    WHERE name = service_name;
END;
$$ LANGUAGE plpgsql;

-- Function to calculate client satisfaction score
CREATE OR REPLACE FUNCTION calculate_client_satisfaction(client_uuid UUID)
RETURNS DECIMAL(5,4) AS $$
DECLARE
    satisfaction_score DECIMAL(5,4);
BEGIN
    SELECT AVG(v.overall_quality_score)
    INTO satisfaction_score
    FROM videos v
    WHERE v.client_id = client_uuid
        AND v.status = 'completed'
        AND v.created_at > NOW() - INTERVAL '30 days';
    
    RETURN COALESCE(satisfaction_score, 0.0);
END;
$$ LANGUAGE plpgsql;

-- Refresh materialized views function
CREATE OR REPLACE FUNCTION refresh_analytics_views()
RETURNS VOID AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY mv_hourly_performance;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- GRANTS AND PERMISSIONS
-- ============================================================================

-- Create application roles
CREATE ROLE aurielai_app;
CREATE ROLE aurielai_readonly;
CREATE ROLE aurielai_analytics;

-- Grant permissions to application role
GRANT USAGE ON SCHEMA public TO aurielai_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO aurielai_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO aurielai_app;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO aurielai_app;

-- Grant read-only permissions
GRANT USAGE ON SCHEMA public TO aurielai_readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO aurielai_readonly;

-- Grant analytics permissions
GRANT USAGE ON SCHEMA public TO aurielai_analytics;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO aurielai_analytics;
GRANT EXECUTE ON FUNCTION refresh_analytics_views() TO aurielai_analytics;

-- Set default privileges for future objects
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO aurielai_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO aurielai_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO aurielai_readonly;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO aurielai_analytics;