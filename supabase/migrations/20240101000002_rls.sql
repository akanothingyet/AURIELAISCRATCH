-- Row Level Security Policies for AurielAI
-- Elite service with strict client isolation and team access control

-- Enable RLS on all tables
ALTER TABLE public.video_metadata ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ml_experiments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.client_analytics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.team_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.client_auth_mapping ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.service_accounts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.auth_audit_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_services.service_metrics ENABLE ROW LEVEL SECURITY;

-- Helper function to check if user is a team member
CREATE OR REPLACE FUNCTION public.is_team_member(user_id UUID)
RETURNS BOOLEAN AS $$
BEGIN
    RETURN EXISTS (
        SELECT 1 FROM public.team_members 
        WHERE auth_user_id = user_id 
        AND is_active = true
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Helper function to get team member role
CREATE OR REPLACE FUNCTION public.get_team_member_role(user_id UUID)
RETURNS TEXT AS $$
DECLARE
    member_role TEXT;
BEGIN
    SELECT role INTO member_role
    FROM public.team_members 
    WHERE auth_user_id = user_id 
    AND is_active = true;
    
    RETURN member_role;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Helper function to check client access
CREATE OR REPLACE FUNCTION public.has_client_access(user_id UUID, target_client_id UUID)
RETURNS BOOLEAN AS $$
BEGIN
    -- Team members have access to all clients
    IF public.is_team_member(user_id) THEN
        RETURN true;
    END IF;
    
    -- Check if user has specific client access
    RETURN EXISTS (
        SELECT 1 FROM public.client_auth_mapping
        WHERE auth_user_id = user_id 
        AND client_id = target_client_id
        AND is_active = true
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- VIDEO METADATA POLICIES
-- Team members can view all video metadata
CREATE POLICY "Team members can view all video metadata"
    ON public.video_metadata FOR SELECT
    USING (public.is_team_member(auth.uid()));

-- Team members can insert video metadata
CREATE POLICY "Team members can insert video metadata"
    ON public.video_metadata FOR INSERT
    WITH CHECK (public.is_team_member(auth.uid()));

-- Team members can update video metadata
CREATE POLICY "Team members can update video metadata"
    ON public.video_metadata FOR UPDATE
    USING (public.is_team_member(auth.uid()));

-- Clients can view their own video metadata
CREATE POLICY "Clients can view own video metadata"
    ON public.video_metadata FOR SELECT
    USING (public.has_client_access(auth.uid(), client_id));

-- ML EXPERIMENTS POLICIES
-- Only team members can view ML experiments
CREATE POLICY "Team members can view ML experiments"
    ON public.ml_experiments FOR SELECT
    USING (public.is_team_member(auth.uid()));

-- Only engineers and admins can create ML experiments
CREATE POLICY "Engineers can create ML experiments"
    ON public.ml_experiments FOR INSERT
    WITH CHECK (
        public.get_team_member_role(auth.uid()) IN ('engineer', 'admin')
    );

-- Only engineers and admins can update ML experiments
CREATE POLICY "Engineers can update ML experiments"
    ON public.ml_experiments FOR UPDATE
    USING (
        public.get_team_member_role(auth.uid()) IN ('engineer', 'admin')
    );

-- CLIENT ANALYTICS POLICIES
-- Team members can view all analytics
CREATE POLICY "Team members can view all analytics"
    ON public.client_analytics FOR SELECT
    USING (public.is_team_member(auth.uid()));

-- Team members can insert analytics
CREATE POLICY "Team members can insert analytics"
    ON public.client_analytics FOR INSERT
    WITH CHECK (public.is_team_member(auth.uid()));

-- Clients can view their own analytics
CREATE POLICY "Clients can view own analytics"
    ON public.client_analytics FOR SELECT
    USING (
        public.has_client_access(auth.uid(), client_id)
        AND EXISTS (
            SELECT 1 FROM public.client_auth_mapping
            WHERE auth_user_id = auth.uid()
            AND client_id = client_analytics.client_id
            AND can_view_analytics = true
        )
    );

-- TEAM MEMBERS POLICIES
-- Only admins can view team members
CREATE POLICY "Admins can view team members"
    ON public.team_members FOR SELECT
    USING (public.get_team_member_role(auth.uid()) = 'admin');

-- Only admins can manage team members
CREATE POLICY "Admins can manage team members"
    ON public.team_members FOR ALL
    USING (public.get_team_member_role(auth.uid()) = 'admin');

-- Team members can view their own profile
CREATE POLICY "Team members can view own profile"
    ON public.team_members FOR SELECT
    USING (auth_user_id = auth.uid());

-- CLIENT AUTH MAPPING POLICIES
-- Admins can manage all client mappings
CREATE POLICY "Admins can manage client mappings"
    ON public.client_auth_mapping FOR ALL
    USING (public.get_team_member_role(auth.uid()) = 'admin');

-- Users can view their own mappings
CREATE POLICY "Users can view own mappings"
    ON public.client_auth_mapping FOR SELECT
    USING (auth_user_id = auth.uid());

-- SERVICE ACCOUNTS POLICIES
-- Only admins and engineers can view service accounts
CREATE POLICY "Tech team can view service accounts"
    ON public.service_accounts FOR SELECT
    USING (
        public.get_team_member_role(auth.uid()) IN ('admin', 'engineer')
    );

-- Only admins can manage service accounts
CREATE POLICY "Admins can manage service accounts"
    ON public.service_accounts FOR ALL
    USING (public.get_team_member_role(auth.uid()) = 'admin');

-- AUTH AUDIT LOG POLICIES
-- Only admins can view audit logs
CREATE POLICY "Admins can view audit logs"
    ON public.auth_audit_log FOR SELECT
    USING (public.get_team_member_role(auth.uid()) = 'admin');

-- Audit logs are insert-only (no one can update/delete)
CREATE POLICY "System can insert audit logs"
    ON public.auth_audit_log FOR INSERT
    WITH CHECK (true);  -- Allow system to insert

-- SERVICE METRICS POLICIES
-- Team members can view all service metrics
CREATE POLICY "Team members can view service metrics"
    ON ai_services.service_metrics FOR SELECT
    USING (public.is_team_member(auth.uid()));

-- System can insert service metrics
CREATE POLICY "System can insert service metrics"
    ON ai_services.service_metrics FOR INSERT
    WITH CHECK (true);  -- Allow services to insert

-- Service Account Policies (using service role)
-- Note: Service accounts bypass RLS when using service_role key
-- Additional application-level checks should be implemented

-- Create policy functions for service accounts
CREATE OR REPLACE FUNCTION public.validate_service_account(api_key TEXT)
RETURNS TABLE(service_name TEXT, is_valid BOOLEAN) AS $$
DECLARE
    key_hash TEXT;
BEGIN
    key_hash := crypt(api_key, gen_salt('bf'));
    
    RETURN QUERY
    SELECT sa.service_name, 
           (sa.is_active AND (sa.expires_at IS NULL OR sa.expires_at > NOW()))
    FROM public.service_accounts sa
    WHERE sa.api_key_hash = key_hash;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Log service account usage
CREATE OR REPLACE FUNCTION public.log_service_account_usage(
    p_service_name TEXT,
    p_operation TEXT,
    p_table_name TEXT
)
RETURNS VOID AS $$
BEGIN
    -- Update last used timestamp and increment counter
    UPDATE public.service_accounts
    SET last_used_at = NOW(),
        request_count = request_count + 1
    WHERE service_name = p_service_name;
    
    -- Log to audit table
    INSERT INTO public.auth_audit_log (
        event_type,
        service_account_id,
        event_data,
        created_at
    )
    SELECT 
        'api_key_used',
        id,
        jsonb_build_object(
            'operation', p_operation,
            'table', p_table_name
        ),
        NOW()
    FROM public.service_accounts
    WHERE service_name = p_service_name;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;