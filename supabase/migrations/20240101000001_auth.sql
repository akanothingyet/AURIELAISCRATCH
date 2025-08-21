-- Auth Configuration for AurielAI
-- Boutique service for 3-person team with elite clients

-- Create team members table
CREATE TABLE IF NOT EXISTS public.team_members (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    auth_user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    
    -- Team Member Information
    email TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin', 'engineer', 'analyst')),
    
    -- Permissions
    can_manage_clients BOOLEAN DEFAULT false,
    can_access_ml_experiments BOOLEAN DEFAULT true,
    can_deploy_models BOOLEAN DEFAULT false,
    can_access_billing BOOLEAN DEFAULT false,
    can_manage_infrastructure BOOLEAN DEFAULT false,
    
    -- Activity Tracking
    last_login_at TIMESTAMPTZ,
    login_count INTEGER DEFAULT 0,
    
    -- Status
    is_active BOOLEAN DEFAULT true,
    
    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Map auth.users to clients table for client portal access (future feature)
CREATE TABLE IF NOT EXISTS public.client_auth_mapping (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    auth_user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    client_id UUID NOT NULL REFERENCES public.clients(id) ON DELETE CASCADE,
    
    -- Access Control
    access_level TEXT DEFAULT 'viewer' CHECK (access_level IN ('viewer', 'editor', 'admin')),
    can_view_analytics BOOLEAN DEFAULT true,
    can_upload_videos BOOLEAN DEFAULT false,
    can_approve_edits BOOLEAN DEFAULT false,
    
    -- Invitation Details
    invited_by UUID REFERENCES public.team_members(id),
    invitation_token TEXT UNIQUE,
    invitation_accepted_at TIMESTAMPTZ,
    
    -- Status
    is_active BOOLEAN DEFAULT true,
    
    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    -- Ensure one auth user per client
    CONSTRAINT unique_auth_client UNIQUE(auth_user_id, client_id)
);

-- Service Account Policies for AI Services
CREATE TABLE IF NOT EXISTS public.service_accounts (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    
    -- Service Information
    service_name TEXT NOT NULL UNIQUE,
    service_type TEXT NOT NULL CHECK (service_type IN ('ai_service', 'infrastructure', 'monitoring', 'backup')),
    api_key_hash TEXT NOT NULL,
    
    -- Permissions
    allowed_operations TEXT[] DEFAULT ARRAY['read'],
    allowed_tables TEXT[] DEFAULT ARRAY['public.videos', 'public.processing_jobs'],
    rate_limit_per_minute INTEGER DEFAULT 60,
    
    -- IP Restrictions (for production)
    allowed_ips INET[],
    
    -- Usage Tracking
    last_used_at TIMESTAMPTZ,
    request_count INTEGER DEFAULT 0,
    
    -- Status
    is_active BOOLEAN DEFAULT true,
    expires_at TIMESTAMPTZ,
    
    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Audit Log for Auth Events
CREATE TABLE IF NOT EXISTS public.auth_audit_log (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    
    -- Event Information
    event_type TEXT NOT NULL CHECK (event_type IN ('login', 'logout', 'permission_change', 'client_access', 'api_key_used')),
    user_id UUID,
    team_member_id UUID REFERENCES public.team_members(id),
    service_account_id UUID REFERENCES public.service_accounts(id),
    
    -- Event Details
    ip_address INET,
    user_agent TEXT,
    event_data JSONB DEFAULT '{}',
    
    -- Status
    success BOOLEAN DEFAULT true,
    error_message TEXT,
    
    -- Timestamp
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes for performance
CREATE INDEX idx_team_members_email ON public.team_members(email);
CREATE INDEX idx_team_members_role ON public.team_members(role);
CREATE INDEX idx_team_members_active ON public.team_members(is_active);

CREATE INDEX idx_client_auth_mapping_auth ON public.client_auth_mapping(auth_user_id);
CREATE INDEX idx_client_auth_mapping_client ON public.client_auth_mapping(client_id);

CREATE INDEX idx_service_accounts_name ON public.service_accounts(service_name);
CREATE INDEX idx_service_accounts_type ON public.service_accounts(service_type);
CREATE INDEX idx_service_accounts_active ON public.service_accounts(is_active);

CREATE INDEX idx_auth_audit_log_event ON public.auth_audit_log(event_type);
CREATE INDEX idx_auth_audit_log_user ON public.auth_audit_log(user_id);
CREATE INDEX idx_auth_audit_log_created ON public.auth_audit_log(created_at DESC);

-- Apply updated_at triggers
CREATE TRIGGER update_team_members_updated_at BEFORE UPDATE ON public.team_members
    FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();

CREATE TRIGGER update_client_auth_mapping_updated_at BEFORE UPDATE ON public.client_auth_mapping
    FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();

CREATE TRIGGER update_service_accounts_updated_at BEFORE UPDATE ON public.service_accounts
    FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();

-- Insert default team member roles (to be customized with actual team)
-- Note: These are placeholders - actual auth.users entries need to be created via Supabase Auth
INSERT INTO public.team_members (email, full_name, role, can_manage_clients, can_deploy_models, can_access_billing, can_manage_infrastructure)
VALUES 
    ('admin@aurielai.com', 'System Admin', 'admin', true, true, true, true),
    ('engineer@aurielai.com', 'Lead Engineer', 'engineer', false, true, false, true),
    ('analyst@aurielai.com', 'ML Analyst', 'analyst', false, false, false, false)
ON CONFLICT (email) DO NOTHING;