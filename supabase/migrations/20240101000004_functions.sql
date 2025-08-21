-- Database Functions for AurielAI
-- Stored procedures and functions for common operations

-- Function to start a new video processing job
CREATE OR REPLACE FUNCTION public.start_video_processing(
    p_video_id UUID,
    p_client_id UUID,
    p_processing_type TEXT,
    p_target_platforms TEXT[] DEFAULT ARRAY['youtube', 'tiktok', 'instagram'],
    p_priority TEXT DEFAULT 'normal'
)
RETURNS UUID AS $$
DECLARE
    job_id UUID;
BEGIN
    -- Create processing job
    INSERT INTO public.processing_jobs (
        video_id,
        client_id,
        processing_type,
        target_platforms,
        priority,
        status,
        current_stage,
        created_at
    ) VALUES (
        p_video_id,
        p_client_id,
        p_processing_type,
        p_target_platforms,
        p_priority,
        'queued',
        'initialization',
        NOW()
    ) RETURNING id INTO job_id;
    
    -- Initialize video analysis entries for each AI service
    INSERT INTO public.video_analysis (
        video_id,
        processing_job_id,
        analysis_type,
        service_name,
        status
    )
    SELECT 
        p_video_id,
        job_id,
        service_type,
        service_name,
        'pending'
    FROM (
        VALUES 
            ('scene_detection', 'scene_detector_v2'),
            ('object_detection', 'object_detector_yolo'),
            ('face_recognition', 'face_analyzer_v3'),
            ('speech_to_text', 'whisper_transcriber'),
            ('sentiment_analysis', 'sentiment_analyzer_bert'),
            ('music_detection', 'music_detector_v2'),
            ('motion_tracking', 'motion_tracker_optical_flow')
    ) AS services(service_type, service_name);
    
    RETURN job_id;
END;
$$ LANGUAGE plpgsql;

-- Function to update processing progress
CREATE OR REPLACE FUNCTION public.update_processing_progress(
    p_job_id UUID,
    p_stage TEXT,
    p_progress NUMERIC,
    p_message TEXT DEFAULT NULL
)
RETURNS BOOLEAN AS $$
BEGIN
    UPDATE public.processing_jobs
    SET 
        current_stage = p_stage,
        progress_percentage = p_progress,
        status = CASE 
            WHEN p_progress >= 100 THEN 'completed'
            WHEN p_progress > 0 THEN 'processing'
            ELSE status
        END,
        completed_at = CASE 
            WHEN p_progress >= 100 THEN NOW()
            ELSE completed_at
        END,
        updated_at = NOW()
    WHERE id = p_job_id;
    
    -- Log progress update
    IF p_message IS NOT NULL THEN
        INSERT INTO public.job_logs (
            job_id,
            stage,
            message,
            log_level,
            created_at
        ) VALUES (
            p_job_id,
            p_stage,
            p_message,
            'info',
            NOW()
        );
    END IF;
    
    RETURN FOUND;
END;
$$ LANGUAGE plpgsql;

-- Function to calculate video processing cost
CREATE OR REPLACE FUNCTION public.calculate_processing_cost(
    p_video_duration_seconds NUMERIC,
    p_services_used TEXT[],
    p_resolution TEXT DEFAULT '1080p',
    p_is_premium_client BOOLEAN DEFAULT false
)
RETURNS NUMERIC AS $$
DECLARE
    base_cost NUMERIC := 0.10;  -- Base cost per minute
    service_multiplier NUMERIC := 1.0;
    resolution_multiplier NUMERIC;
    total_cost NUMERIC;
BEGIN
    -- Resolution multiplier
    resolution_multiplier := CASE p_resolution
        WHEN '4k' THEN 2.5
        WHEN '2k' THEN 1.5
        WHEN '1080p' THEN 1.0
        WHEN '720p' THEN 0.8
        ELSE 1.0
    END;
    
    -- Service multiplier based on number of AI services used
    service_multiplier := 1.0 + (array_length(p_services_used, 1) * 0.15);
    
    -- Calculate total cost
    total_cost := (p_video_duration_seconds / 60.0) * base_cost * resolution_multiplier * service_multiplier;
    
    -- Apply premium discount
    IF p_is_premium_client THEN
        total_cost := total_cost * 0.8;  -- 20% discount for elite clients
    END IF;
    
    RETURN ROUND(total_cost, 4);
END;
$$ LANGUAGE plpgsql;

-- Function to get video performance metrics
CREATE OR REPLACE FUNCTION public.get_video_performance_metrics(
    p_video_id UUID,
    p_date_from TIMESTAMPTZ DEFAULT NOW() - INTERVAL '30 days',
    p_date_to TIMESTAMPTZ DEFAULT NOW()
)
RETURNS TABLE (
    platform TEXT,
    total_views BIGINT,
    total_likes BIGINT,
    total_comments BIGINT,
    total_shares BIGINT,
    avg_watch_time NUMERIC,
    avg_completion_rate NUMERIC,
    engagement_rate NUMERIC,
    estimated_revenue NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        ca.platform,
        SUM(ca.views)::BIGINT as total_views,
        SUM(ca.likes)::BIGINT as total_likes,
        SUM(ca.comments)::BIGINT as total_comments,
        SUM(ca.shares)::BIGINT as total_shares,
        AVG(ca.watch_time_minutes)::NUMERIC as avg_watch_time,
        AVG(ca.completion_rate)::NUMERIC as avg_completion_rate,
        CASE 
            WHEN SUM(ca.views) > 0 THEN 
                ((SUM(ca.likes) + SUM(ca.comments) + SUM(ca.shares))::NUMERIC / SUM(ca.views)) * 100
            ELSE 0
        END as engagement_rate,
        SUM(ca.estimated_revenue_usd)::NUMERIC as estimated_revenue
    FROM public.client_analytics ca
    WHERE ca.video_id = p_video_id
    AND ca.tracked_at BETWEEN p_date_from AND p_date_to
    GROUP BY ca.platform;
END;
$$ LANGUAGE plpgsql;

-- Function to get AI service performance stats
CREATE OR REPLACE FUNCTION public.get_ai_service_stats(
    p_service_name TEXT DEFAULT NULL,
    p_date_from TIMESTAMPTZ DEFAULT NOW() - INTERVAL '7 days'
)
RETURNS TABLE (
    service_name TEXT,
    total_requests BIGINT,
    success_rate NUMERIC,
    avg_inference_time_ms NUMERIC,
    p95_inference_time_ms NUMERIC,
    avg_confidence_score NUMERIC,
    total_failures BIGINT,
    avg_cpu_usage NUMERIC,
    avg_gpu_usage NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        sm.service_name,
        COUNT(*)::BIGINT as total_requests,
        (COUNT(*) FILTER (WHERE sm.status = 'success')::NUMERIC / COUNT(*)) * 100 as success_rate,
        AVG(sm.inference_time_ms)::NUMERIC as avg_inference_time_ms,
        PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY sm.inference_time_ms)::NUMERIC as p95_inference_time_ms,
        AVG(sm.confidence_score)::NUMERIC as avg_confidence_score,
        COUNT(*) FILTER (WHERE sm.status != 'success')::BIGINT as total_failures,
        AVG(sm.cpu_usage_percent)::NUMERIC as avg_cpu_usage,
        AVG(sm.gpu_usage_percent)::NUMERIC as avg_gpu_usage
    FROM ai_services.service_metrics sm
    WHERE sm.created_at >= p_date_from
    AND (p_service_name IS NULL OR sm.service_name = p_service_name)
    GROUP BY sm.service_name;
END;
$$ LANGUAGE plpgsql;

-- Function to detect trending content patterns
CREATE OR REPLACE FUNCTION public.detect_trending_patterns(
    p_lookback_days INTEGER DEFAULT 7,
    p_min_videos INTEGER DEFAULT 5
)
RETURNS TABLE (
    pattern_type TEXT,
    pattern_value TEXT,
    video_count INTEGER,
    avg_views NUMERIC,
    avg_engagement_rate NUMERIC,
    growth_rate NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    WITH video_patterns AS (
        SELECT 
            v.id,
            vm.scene_analysis->>'dominant_colors' as colors,
            vm.audio_analysis->>'music_genre' as music_genre,
            vm.sentiment_analysis->>'overall_sentiment' as sentiment,
            ca.views,
            ca.likes + ca.comments + ca.shares as engagements
        FROM public.videos v
        JOIN public.video_metadata vm ON v.id = vm.original_video_id
        JOIN public.client_analytics ca ON v.id = ca.video_id
        WHERE ca.tracked_at >= NOW() - INTERVAL '1 day' * p_lookback_days
    ),
    pattern_stats AS (
        SELECT 
            'music_genre' as pattern_type,
            music_genre as pattern_value,
            COUNT(DISTINCT id) as video_count,
            AVG(views) as avg_views,
            AVG(CASE WHEN views > 0 THEN engagements::NUMERIC / views * 100 ELSE 0 END) as avg_engagement_rate
        FROM video_patterns
        WHERE music_genre IS NOT NULL
        GROUP BY music_genre
        
        UNION ALL
        
        SELECT 
            'sentiment' as pattern_type,
            sentiment as pattern_value,
            COUNT(DISTINCT id) as video_count,
            AVG(views) as avg_views,
            AVG(CASE WHEN views > 0 THEN engagements::NUMERIC / views * 100 ELSE 0 END) as avg_engagement_rate
        FROM video_patterns
        WHERE sentiment IS NOT NULL
        GROUP BY sentiment
    )
    SELECT 
        ps.pattern_type,
        ps.pattern_value,
        ps.video_count::INTEGER,
        ps.avg_views::NUMERIC,
        ps.avg_engagement_rate::NUMERIC,
        0::NUMERIC as growth_rate  -- Placeholder for growth calculation
    FROM pattern_stats ps
    WHERE ps.video_count >= p_min_videos
    ORDER BY ps.avg_views DESC;
END;
$$ LANGUAGE plpgsql;

-- Function to recommend optimal posting time
CREATE OR REPLACE FUNCTION public.recommend_posting_time(
    p_client_id UUID,
    p_platform TEXT,
    p_timezone TEXT DEFAULT 'UTC'
)
RETURNS TABLE (
    day_of_week INTEGER,
    hour_of_day INTEGER,
    avg_views NUMERIC,
    avg_engagement_rate NUMERIC,
    recommendation_score NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    WITH performance_by_time AS (
        SELECT 
            EXTRACT(DOW FROM ca.tracked_at AT TIME ZONE p_timezone)::INTEGER as day_of_week,
            EXTRACT(HOUR FROM ca.tracked_at AT TIME ZONE p_timezone)::INTEGER as hour_of_day,
            AVG(ca.views) as avg_views,
            AVG(CASE 
                WHEN ca.views > 0 THEN 
                    ((ca.likes + ca.comments + ca.shares)::NUMERIC / ca.views) * 100
                ELSE 0 
            END) as avg_engagement_rate
        FROM public.client_analytics ca
        WHERE ca.client_id = p_client_id
        AND ca.platform = p_platform
        AND ca.tracked_at >= NOW() - INTERVAL '90 days'
        GROUP BY 
            EXTRACT(DOW FROM ca.tracked_at AT TIME ZONE p_timezone),
            EXTRACT(HOUR FROM ca.tracked_at AT TIME ZONE p_timezone)
    )
    SELECT 
        pbt.day_of_week,
        pbt.hour_of_day,
        pbt.avg_views::NUMERIC,
        pbt.avg_engagement_rate::NUMERIC,
        (pbt.avg_views * 0.7 + pbt.avg_engagement_rate * 100 * 0.3)::NUMERIC as recommendation_score
    FROM performance_by_time pbt
    ORDER BY recommendation_score DESC
    LIMIT 10;
END;
$$ LANGUAGE plpgsql;

-- Trigger function for automatic timestamp updates (if not already created)
CREATE OR REPLACE FUNCTION public.update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Function to cleanup expired data
CREATE OR REPLACE FUNCTION public.cleanup_expired_data()
RETURNS TABLE (
    table_name TEXT,
    deleted_count INTEGER
) AS $$
DECLARE
    notifications_deleted INTEGER;
    logs_deleted INTEGER;
    metrics_deleted INTEGER;
BEGIN
    -- Clean up old notifications
    DELETE FROM public.realtime_notifications
    WHERE expires_at < NOW();
    GET DIAGNOSTICS notifications_deleted = ROW_COUNT;
    
    -- Clean up old job logs (keep 30 days)
    DELETE FROM public.job_logs
    WHERE created_at < NOW() - INTERVAL '30 days';
    GET DIAGNOSTICS logs_deleted = ROW_COUNT;
    
    -- Clean up old service metrics (keep 90 days)
    DELETE FROM ai_services.service_metrics
    WHERE created_at < NOW() - INTERVAL '90 days';
    GET DIAGNOSTICS metrics_deleted = ROW_COUNT;
    
    RETURN QUERY
    SELECT 'realtime_notifications', notifications_deleted
    UNION ALL
    SELECT 'job_logs', logs_deleted
    UNION ALL
    SELECT 'service_metrics', metrics_deleted;
END;
$$ LANGUAGE plpgsql;

-- Function to validate video upload
CREATE OR REPLACE FUNCTION public.validate_video_upload(
    p_client_id UUID,
    p_file_size_bytes BIGINT,
    p_duration_seconds NUMERIC,
    p_format TEXT
)
RETURNS TABLE (
    is_valid BOOLEAN,
    error_message TEXT
) AS $$
DECLARE
    client_tier TEXT;
    max_file_size BIGINT;
    max_duration NUMERIC;
BEGIN
    -- Get client tier
    SELECT subscription_tier INTO client_tier
    FROM public.clients
    WHERE id = p_client_id;
    
    -- Set limits based on tier
    IF client_tier = 'enterprise' THEN
        max_file_size := 10737418240;  -- 10GB
        max_duration := 7200;  -- 2 hours
    ELSIF client_tier = 'premium' THEN
        max_file_size := 5368709120;  -- 5GB
        max_duration := 3600;  -- 1 hour
    ELSE
        max_file_size := 2147483648;  -- 2GB
        max_duration := 1800;  -- 30 minutes
    END IF;
    
    -- Validate
    IF p_file_size_bytes > max_file_size THEN
        RETURN QUERY SELECT false, 'File size exceeds limit for your subscription tier';
    ELSIF p_duration_seconds > max_duration THEN
        RETURN QUERY SELECT false, 'Video duration exceeds limit for your subscription tier';
    ELSIF p_format NOT IN ('mp4', 'mov', 'avi', 'mkv', 'webm') THEN
        RETURN QUERY SELECT false, 'Unsupported video format';
    ELSE
        RETURN QUERY SELECT true, NULL::TEXT;
    END IF;
END;
$$ LANGUAGE plpgsql;