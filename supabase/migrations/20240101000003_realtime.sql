-- Realtime Subscriptions Configuration for AurielAI
-- Enable real-time updates for video processing and analytics

-- Enable realtime for processing_jobs table
ALTER PUBLICATION supabase_realtime ADD TABLE public.processing_jobs;

-- Enable realtime for video_analysis table  
ALTER PUBLICATION supabase_realtime ADD TABLE public.video_analysis;

-- Enable realtime for client_analytics table (for live dashboard updates)
ALTER PUBLICATION supabase_realtime ADD TABLE public.client_analytics;

-- Create notification channels for different event types
CREATE OR REPLACE FUNCTION public.notify_processing_update()
RETURNS TRIGGER AS $$
DECLARE
    payload JSON;
BEGIN
    -- Build notification payload
    payload = json_build_object(
        'operation', TG_OP,
        'job_id', NEW.id,
        'video_id', NEW.video_id,
        'client_id', NEW.client_id,
        'status', NEW.status,
        'progress', NEW.progress_percentage,
        'current_stage', NEW.current_stage,
        'timestamp', NOW()
    );
    
    -- Send notification to channel
    PERFORM pg_notify('processing_updates', payload::text);
    
    -- Also send to client-specific channel
    PERFORM pg_notify(
        'client_' || NEW.client_id::text, 
        payload::text
    );
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger for processing job updates
CREATE TRIGGER notify_processing_changes
    AFTER INSERT OR UPDATE ON public.processing_jobs
    FOR EACH ROW
    EXECUTE FUNCTION public.notify_processing_update();

-- Notification for AI analysis completion
CREATE OR REPLACE FUNCTION public.notify_analysis_complete()
RETURNS TRIGGER AS $$
DECLARE
    payload JSON;
BEGIN
    -- Only notify when analysis is marked complete
    IF NEW.status = 'completed' AND OLD.status != 'completed' THEN
        payload = json_build_object(
            'video_id', NEW.video_id,
            'analysis_type', NEW.analysis_type,
            'service_name', NEW.service_name,
            'results_summary', NEW.results->'summary',
            'confidence_score', NEW.confidence_score,
            'completed_at', NOW()
        );
        
        PERFORM pg_notify('analysis_complete', payload::text);
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger for analysis completion
CREATE TRIGGER notify_analysis_completion
    AFTER UPDATE ON public.video_analysis
    FOR EACH ROW
    EXECUTE FUNCTION public.notify_analysis_complete();

-- Notification for performance milestones
CREATE OR REPLACE FUNCTION public.notify_performance_milestone()
RETURNS TRIGGER AS $$
DECLARE
    payload JSON;
    previous_views INTEGER;
BEGIN
    -- Get previous views count
    SELECT views INTO previous_views
    FROM public.client_analytics
    WHERE video_id = NEW.video_id
    AND created_at < NEW.created_at
    ORDER BY created_at DESC
    LIMIT 1;
    
    -- Check for significant milestones
    IF previous_views IS NOT NULL THEN
        -- Viral threshold detection (10x increase)
        IF NEW.views > previous_views * 10 THEN
            payload = json_build_object(
                'type', 'viral_detection',
                'video_id', NEW.video_id,
                'client_id', NEW.client_id,
                'views', NEW.views,
                'previous_views', previous_views,
                'growth_rate', (NEW.views - previous_views)::FLOAT / previous_views,
                'timestamp', NOW()
            );
            
            PERFORM pg_notify('performance_milestone', payload::text);
        END IF;
        
        -- View count milestones
        IF (previous_views < 1000 AND NEW.views >= 1000) OR
           (previous_views < 10000 AND NEW.views >= 10000) OR
           (previous_views < 100000 AND NEW.views >= 100000) OR
           (previous_views < 1000000 AND NEW.views >= 1000000) THEN
            
            payload = json_build_object(
                'type', 'view_milestone',
                'video_id', NEW.video_id,
                'client_id', NEW.client_id,
                'milestone', NEW.views,
                'timestamp', NOW()
            );
            
            PERFORM pg_notify('performance_milestone', payload::text);
        END IF;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger for performance milestones
CREATE TRIGGER notify_performance_milestones
    AFTER INSERT ON public.client_analytics
    FOR EACH ROW
    EXECUTE FUNCTION public.notify_performance_milestone();

-- Create channels for system alerts
CREATE OR REPLACE FUNCTION public.notify_system_alert()
RETURNS TRIGGER AS $$
DECLARE
    payload JSON;
BEGIN
    -- Notify on service failures
    IF NEW.status = 'failed' THEN
        payload = json_build_object(
            'alert_type', 'service_failure',
            'service_name', NEW.service_name,
            'service_version', NEW.service_version,
            'video_id', NEW.video_id,
            'error_type', NEW.error_type,
            'error_message', NEW.error_message,
            'timestamp', NOW()
        );
        
        PERFORM pg_notify('system_alerts', payload::text);
    END IF;
    
    -- Notify on high latency
    IF NEW.total_time_ms > 5000 THEN  -- Alert if processing takes > 5 seconds
        payload = json_build_object(
            'alert_type', 'high_latency',
            'service_name', NEW.service_name,
            'latency_ms', NEW.total_time_ms,
            'video_id', NEW.video_id,
            'timestamp', NOW()
        );
        
        PERFORM pg_notify('system_alerts', payload::text);
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger for system alerts
CREATE TRIGGER notify_system_alerts
    AFTER INSERT ON ai_services.service_metrics
    FOR EACH ROW
    EXECUTE FUNCTION public.notify_system_alert();

-- Create notification aggregation table for dashboard
CREATE TABLE IF NOT EXISTS public.realtime_notifications (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    channel TEXT NOT NULL,
    event_type TEXT NOT NULL,
    payload JSONB NOT NULL,
    
    -- Targeting
    client_id UUID REFERENCES public.clients(id) ON DELETE CASCADE,
    team_member_id UUID REFERENCES public.team_members(id) ON DELETE CASCADE,
    
    -- Status
    is_read BOOLEAN DEFAULT false,
    read_at TIMESTAMPTZ,
    
    -- Priority
    priority TEXT DEFAULT 'normal' CHECK (priority IN ('low', 'normal', 'high', 'critical')),
    
    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ DEFAULT (NOW() + INTERVAL '7 days')
);

-- Index for notification queries
CREATE INDEX idx_notifications_client ON public.realtime_notifications(client_id);
CREATE INDEX idx_notifications_team ON public.realtime_notifications(team_member_id);
CREATE INDEX idx_notifications_unread ON public.realtime_notifications(is_read) WHERE is_read = false;
CREATE INDEX idx_notifications_created ON public.realtime_notifications(created_at DESC);

-- Enable RLS on notifications table
ALTER TABLE public.realtime_notifications ENABLE ROW LEVEL SECURITY;

-- Notification policies
CREATE POLICY "Team members can view all notifications"
    ON public.realtime_notifications FOR SELECT
    USING (public.is_team_member(auth.uid()));

CREATE POLICY "Users can view their notifications"
    ON public.realtime_notifications FOR SELECT
    USING (
        team_member_id = (
            SELECT id FROM public.team_members 
            WHERE auth_user_id = auth.uid()
        )
        OR
        client_id IN (
            SELECT client_id FROM public.client_auth_mapping
            WHERE auth_user_id = auth.uid()
        )
    );

-- Function to store notifications
CREATE OR REPLACE FUNCTION public.store_notification(
    p_channel TEXT,
    p_event_type TEXT,
    p_payload JSONB,
    p_client_id UUID DEFAULT NULL,
    p_priority TEXT DEFAULT 'normal'
)
RETURNS UUID AS $$
DECLARE
    notification_id UUID;
BEGIN
    INSERT INTO public.realtime_notifications (
        channel,
        event_type,
        payload,
        client_id,
        priority
    ) VALUES (
        p_channel,
        p_event_type,
        p_payload,
        p_client_id,
        p_priority
    ) RETURNING id INTO notification_id;
    
    RETURN notification_id;
END;
$$ LANGUAGE plpgsql;

-- Clean up old notifications
CREATE OR REPLACE FUNCTION public.cleanup_old_notifications()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM public.realtime_notifications
    WHERE expires_at < NOW()
    OR (is_read = true AND read_at < NOW() - INTERVAL '24 hours');
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;