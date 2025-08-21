-- AurielAI Core Database Schema
-- Elite video processing platform with 50+ AI services
-- Optimized for high-performance workflows and ML model management

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- ============================================================================
-- ENUMS AND TYPES
-- ============================================================================

-- Processing status for videos and jobs
CREATE TYPE processing_status AS ENUM (
    'uploaded',
    'queued',
    'analyzing',
    'processing',
    'generating',
    'optimizing',
    'reviewing',
    'approved',
    'completed',
    'failed',
    'cancelled'
);

-- Quality rating scale
CREATE TYPE quality_rating AS ENUM (
    'poor',
    'fair',
    'good', 
    'excellent',
    'elite'
);

-- Client tier levels
CREATE TYPE client_tier AS ENUM (
    'premium',
    'elite',
    'legendary'
);

-- AI service categories
CREATE TYPE service_category AS ENUM (
    'analysis',
    'audio',
    'generation',
    'optimization',
    'compliance',
    'learning'
);

-- Platform types for content distribution
CREATE TYPE platform_type AS ENUM (
    'youtube',
    'tiktok',
    'instagram',
    'twitter',
    'linkedin',
    'facebook'
);

-- ============================================================================
-- CLIENTS AND AUTHENTICATION
-- ============================================================================

-- Elite clients table
CREATE TABLE clients (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    company VARCHAR(255),
    tier client_tier NOT NULL DEFAULT 'premium',
    
    -- Contact information
    phone VARCHAR(50),
    timezone VARCHAR(50) DEFAULT 'UTC',
    
    -- Account status
    is_active BOOLEAN DEFAULT true,
    subscription_expires_at TIMESTAMP WITH TIME ZONE,
    
    -- Preferences
    default_quality_target quality_rating DEFAULT 'excellent',
    auto_approve_threshold DECIMAL(3,2) DEFAULT 0.95,
    notification_preferences JSONB DEFAULT '{}',
    
    -- Audit fields
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login_at TIMESTAMP WITH TIME ZONE
);

-- Client API keys for programmatic access
CREATE TABLE client_api_keys (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_id UUID NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    key_hash VARCHAR(255) UNIQUE NOT NULL,
    permissions JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT true,
    expires_at TIMESTAMP WITH TIME ZONE,
    last_used_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- PROJECTS AND VIDEOS
-- ============================================================================

-- Client projects for organizing videos
CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_id UUID NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    
    -- Project settings
    target_platforms platform_type[] DEFAULT ARRAY['youtube'],
    quality_target quality_rating DEFAULT 'excellent',
    auto_approval BOOLEAN DEFAULT false,
    
    -- Brand guidelines
    brand_colors JSONB,
    brand_fonts JSONB,
    style_preferences JSONB,
    
    -- Status
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Main videos table - source videos for processing
CREATE TABLE videos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_id UUID NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    project_id UUID REFERENCES projects(id) ON DELETE SET NULL,
    
    -- File information
    original_filename VARCHAR(500) NOT NULL,
    file_path VARCHAR(1000) NOT NULL,
    file_size BIGINT NOT NULL,
    duration_seconds DECIMAL(10,3),
    
    -- Video metadata
    title VARCHAR(500),
    description TEXT,
    tags TEXT[],
    
    -- Technical specs
    resolution VARCHAR(20), -- e.g., '1920x1080'
    fps DECIMAL(6,3),
    codec VARCHAR(50),
    bitrate INTEGER,
    
    -- Processing status
    status processing_status DEFAULT 'uploaded',
    priority INTEGER DEFAULT 0,
    
    -- Quality scores (populated during analysis)
    overall_quality_score DECIMAL(5,4),
    technical_quality_score DECIMAL(5,4),
    content_quality_score DECIMAL(5,4),
    
    -- Timestamps
    uploaded_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    processing_started_at TIMESTAMP WITH TIME ZONE,
    processing_completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Partitioning by month for large video tables
CREATE TABLE videos_y2024m01 PARTITION OF videos
    FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
CREATE TABLE videos_y2024m02 PARTITION OF videos
    FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');
-- Additional monthly partitions would be created as needed

-- ============================================================================
-- AI PROCESSING AND ANALYSIS
-- ============================================================================

-- AI services registry
CREATE TABLE ai_services (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) UNIQUE NOT NULL,
    category service_category NOT NULL,
    version VARCHAR(50) NOT NULL,
    
    -- Service configuration
    docker_image VARCHAR(255) NOT NULL,
    resource_requirements JSONB,
    model_path VARCHAR(500),
    
    -- Performance metrics
    average_processing_time DECIMAL(10,3),
    success_rate DECIMAL(5,4),
    
    -- Status
    is_active BOOLEAN DEFAULT true,
    health_status VARCHAR(20) DEFAULT 'unknown',
    last_health_check TIMESTAMP WITH TIME ZONE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Individual processing jobs for each AI service
CREATE TABLE processing_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    service_id UUID NOT NULL REFERENCES ai_services(id),
    
    -- Job details
    job_type VARCHAR(100) NOT NULL,
    input_data JSONB,
    output_data JSONB,
    
    -- Processing metadata
    status processing_status DEFAULT 'queued',
    priority INTEGER DEFAULT 0,
    retry_count INTEGER DEFAULT 0,
    max_retries INTEGER DEFAULT 3,
    
    -- Performance tracking
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    processing_time_ms INTEGER,
    
    -- Error handling
    error_message TEXT,
    error_details JSONB,
    
    -- Resource usage
    gpu_time_ms INTEGER,
    memory_peak_mb INTEGER,
    cpu_time_ms INTEGER,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Video analysis results from AI services
CREATE TABLE video_analysis (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    service_id UUID NOT NULL REFERENCES ai_services(id),
    
    -- Analysis type and version
    analysis_type VARCHAR(100) NOT NULL,
    model_version VARCHAR(50),
    
    -- Analysis results
    results JSONB NOT NULL,
    confidence_score DECIMAL(5,4),
    
    -- Metadata
    processing_time_ms INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Scene segments detected in videos
CREATE TABLE video_segments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    
    -- Segment timing
    start_time_seconds DECIMAL(10,3) NOT NULL,
    end_time_seconds DECIMAL(10,3) NOT NULL,
    
    -- Segment metadata
    segment_type VARCHAR(50), -- 'scene', 'highlight', 'chapter'
    title VARCHAR(255),
    description TEXT,
    
    -- Quality and engagement scores
    quality_score DECIMAL(5,4),
    engagement_score DECIMAL(5,4),
    attention_score DECIMAL(5,4),
    
    -- Visual characteristics
    dominant_colors JSONB,
    motion_intensity DECIMAL(5,4),
    face_count INTEGER DEFAULT 0,
    text_overlay_detected BOOLEAN DEFAULT false,
    
    -- Audio characteristics
    has_speech BOOLEAN DEFAULT false,
    has_music BOOLEAN DEFAULT false,
    audio_quality_score DECIMAL(5,4),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

-- Core lookup indexes
CREATE INDEX idx_videos_client_id ON videos(client_id);
CREATE INDEX idx_videos_project_id ON videos(project_id);
CREATE INDEX idx_videos_status ON videos(status);
CREATE INDEX idx_videos_created_at ON videos(created_at);

CREATE INDEX idx_processing_jobs_video_id ON processing_jobs(video_id);
CREATE INDEX idx_processing_jobs_service_id ON processing_jobs(service_id);
CREATE INDEX idx_processing_jobs_status ON processing_jobs(status);
CREATE INDEX idx_processing_jobs_priority ON processing_jobs(priority DESC);

CREATE INDEX idx_video_analysis_video_id ON video_analysis(video_id);
CREATE INDEX idx_video_analysis_service_id ON video_analysis(service_id);
CREATE INDEX idx_video_analysis_type ON video_analysis(analysis_type);

CREATE INDEX idx_video_segments_video_id ON video_segments(video_id);
CREATE INDEX idx_video_segments_timing ON video_segments(start_time_seconds, end_time_seconds);

-- Composite indexes for common queries
CREATE INDEX idx_videos_client_status ON videos(client_id, status);
CREATE INDEX idx_videos_project_status ON videos(project_id, status);
CREATE INDEX idx_jobs_video_service ON processing_jobs(video_id, service_id);

-- Performance indexes
CREATE INDEX idx_videos_quality_score ON videos(overall_quality_score DESC);
CREATE INDEX idx_segments_engagement ON video_segments(engagement_score DESC);

-- Text search indexes
CREATE INDEX idx_videos_title_trgm ON videos USING GIN (title gin_trgm_ops);
CREATE INDEX idx_projects_name_trgm ON projects USING GIN (name gin_trgm_ops);

-- JSONB indexes for metadata queries
CREATE INDEX idx_video_analysis_results ON video_analysis USING GIN (results);
CREATE INDEX idx_client_preferences ON clients USING GIN (notification_preferences);

-- ============================================================================
-- TRIGGERS FOR AUTOMATIC UPDATES
-- ============================================================================

-- Function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply update triggers to relevant tables
CREATE TRIGGER update_clients_updated_at
    BEFORE UPDATE ON clients
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_projects_updated_at
    BEFORE UPDATE ON projects
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_videos_updated_at
    BEFORE UPDATE ON videos
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_processing_jobs_updated_at
    BEFORE UPDATE ON processing_jobs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- ROW LEVEL SECURITY
-- ============================================================================

-- Enable RLS on sensitive tables
ALTER TABLE clients ENABLE ROW LEVEL SECURITY;
ALTER TABLE projects ENABLE ROW LEVEL SECURITY;
ALTER TABLE videos ENABLE ROW LEVEL SECURITY;
ALTER TABLE processing_jobs ENABLE ROW LEVEL SECURITY;

-- Policies will be created separately for different access patterns