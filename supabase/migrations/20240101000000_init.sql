-- Initial Schema Migration for AurielAI
-- Elite AI-powered video editing service with 50+ AI systems

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Create schema for AI services
CREATE SCHEMA IF NOT EXISTS ai_services;

-- Video Metadata Table with Supabase-specific columns
CREATE TABLE IF NOT EXISTS public.video_metadata (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    client_id UUID NOT NULL REFERENCES public.clients(id) ON DELETE CASCADE,
    original_video_id UUID NOT NULL REFERENCES public.videos(id) ON DELETE CASCADE,
    
    -- Supabase-specific columns
    storage_bucket TEXT DEFAULT 'videos',
    storage_path TEXT NOT NULL,
    storage_url TEXT,
    
    -- Metadata
    title TEXT,
    description TEXT,
    duration_seconds NUMERIC(10, 2),
    resolution TEXT,
    fps INTEGER,
    codec TEXT,
    bitrate INTEGER,
    file_size_bytes BIGINT,
    
    -- AI Analysis Results
    scene_analysis JSONB DEFAULT '{}',
    object_detection JSONB DEFAULT '{}',
    face_recognition JSONB DEFAULT '{}',
    audio_analysis JSONB DEFAULT '{}',
    sentiment_analysis JSONB DEFAULT '{}',
    
    -- Performance Metrics
    processing_time_seconds NUMERIC(10, 2),
    ai_services_used TEXT[],
    total_cost_usd NUMERIC(10, 4),
    
    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    analyzed_at TIMESTAMPTZ,
    
    -- Indexes for performance
    CONSTRAINT unique_video_client UNIQUE(original_video_id, client_id)
);

-- ML Experiments Table for MLflow Integration
CREATE TABLE IF NOT EXISTS public.ml_experiments (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    experiment_name TEXT NOT NULL UNIQUE,
    mlflow_experiment_id TEXT UNIQUE,
    
    -- Experiment Configuration
    model_type TEXT NOT NULL,
    ai_service TEXT NOT NULL,
    hyperparameters JSONB DEFAULT '{}',
    training_dataset JSONB DEFAULT '{}',
    
    -- Performance Metrics
    accuracy NUMERIC(5, 4),
    precision_score NUMERIC(5, 4),
    recall NUMERIC(5, 4),
    f1_score NUMERIC(5, 4),
    loss NUMERIC(10, 6),
    
    -- Training Details
    epochs INTEGER,
    batch_size INTEGER,
    learning_rate NUMERIC(10, 8),
    optimizer TEXT,
    
    -- Resource Usage
    training_time_seconds NUMERIC(10, 2),
    gpu_hours NUMERIC(10, 2),
    memory_peak_gb NUMERIC(5, 2),
    
    -- Model Artifacts
    model_path TEXT,
    model_version TEXT,
    model_size_mb NUMERIC(10, 2),
    
    -- Status
    status TEXT CHECK (status IN ('running', 'completed', 'failed', 'scheduled')),
    error_message TEXT,
    
    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    
    -- Metadata
    created_by TEXT,
    tags TEXT[],
    notes TEXT
);

-- Client Analytics Table for Performance Tracking
CREATE TABLE IF NOT EXISTS public.client_analytics (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    client_id UUID NOT NULL REFERENCES public.clients(id) ON DELETE CASCADE,
    
    -- Video Performance
    video_id UUID REFERENCES public.videos(id) ON DELETE SET NULL,
    platform TEXT NOT NULL,
    
    -- Engagement Metrics
    views INTEGER DEFAULT 0,
    likes INTEGER DEFAULT 0,
    comments INTEGER DEFAULT 0,
    shares INTEGER DEFAULT 0,
    watch_time_minutes NUMERIC(10, 2),
    completion_rate NUMERIC(5, 4),
    
    -- Platform-Specific Metrics
    platform_metrics JSONB DEFAULT '{}',
    
    -- AI Performance
    ai_predictions JSONB DEFAULT '{}',
    actual_performance JSONB DEFAULT '{}',
    prediction_accuracy NUMERIC(5, 4),
    
    -- Revenue Metrics (for elite clients)
    estimated_revenue_usd NUMERIC(10, 2),
    cpm NUMERIC(10, 4),
    conversion_rate NUMERIC(5, 4),
    
    -- Timestamps
    tracked_at TIMESTAMPTZ DEFAULT NOW(),
    period_start TIMESTAMPTZ NOT NULL,
    period_end TIMESTAMPTZ NOT NULL,
    
    -- Indexes
    CONSTRAINT unique_video_period UNIQUE(video_id, period_start, period_end)
);

-- AI Service Metrics Table
CREATE TABLE IF NOT EXISTS ai_services.service_metrics (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    service_name TEXT NOT NULL,
    service_version TEXT NOT NULL,
    
    -- Request Information
    request_id UUID NOT NULL,
    video_id UUID REFERENCES public.videos(id) ON DELETE SET NULL,
    
    -- Performance Metrics
    inference_time_ms NUMERIC(10, 2),
    preprocessing_time_ms NUMERIC(10, 2),
    postprocessing_time_ms NUMERIC(10, 2),
    total_time_ms NUMERIC(10, 2),
    
    -- Resource Usage
    cpu_usage_percent NUMERIC(5, 2),
    memory_usage_mb NUMERIC(10, 2),
    gpu_usage_percent NUMERIC(5, 2),
    gpu_memory_mb NUMERIC(10, 2),
    
    -- Model Performance
    confidence_score NUMERIC(5, 4),
    model_version TEXT,
    input_size_bytes BIGINT,
    output_size_bytes BIGINT,
    
    -- Status
    status TEXT CHECK (status IN ('success', 'failure', 'timeout', 'error')),
    error_type TEXT,
    error_message TEXT,
    
    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ
);

-- Create indexes for performance
CREATE INDEX idx_video_metadata_client ON public.video_metadata(client_id);
CREATE INDEX idx_video_metadata_created ON public.video_metadata(created_at DESC);
CREATE INDEX idx_video_metadata_storage ON public.video_metadata(storage_bucket, storage_path);

CREATE INDEX idx_ml_experiments_status ON public.ml_experiments(status);
CREATE INDEX idx_ml_experiments_service ON public.ml_experiments(ai_service);
CREATE INDEX idx_ml_experiments_created ON public.ml_experiments(created_at DESC);

CREATE INDEX idx_client_analytics_client ON public.client_analytics(client_id);
CREATE INDEX idx_client_analytics_video ON public.client_analytics(video_id);
CREATE INDEX idx_client_analytics_period ON public.client_analytics(period_start, period_end);

CREATE INDEX idx_service_metrics_service ON ai_services.service_metrics(service_name, service_version);
CREATE INDEX idx_service_metrics_video ON ai_services.service_metrics(video_id);
CREATE INDEX idx_service_metrics_created ON ai_services.service_metrics(created_at DESC);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION public.update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply updated_at trigger to tables
CREATE TRIGGER update_video_metadata_updated_at BEFORE UPDATE ON public.video_metadata
    FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();