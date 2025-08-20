-- AurielAI Machine Learning Tables
-- Specialized tables for ML model management, training, and performance tracking

-- ============================================================================
-- ML MODELS AND EXPERIMENTS
-- ============================================================================

-- ML model registry
CREATE TABLE ml_models (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    version VARCHAR(50) NOT NULL,
    
    -- Model metadata
    model_type VARCHAR(50) NOT NULL, -- 'vision', 'nlp', 'audio', 'multimodal'
    framework VARCHAR(50), -- 'pytorch', 'tensorflow', 'onnx'
    task_category service_category NOT NULL,
    
    -- Model files and artifacts
    model_path VARCHAR(500) NOT NULL,
    config_path VARCHAR(500),
    weights_size_mb INTEGER,
    
    -- Performance metrics
    accuracy DECIMAL(5,4),
    precision_score DECIMAL(5,4),
    recall DECIMAL(5,4),
    f1_score DECIMAL(5,4),
    inference_time_ms DECIMAL(8,3),
    
    -- Resource requirements
    min_gpu_memory_mb INTEGER,
    min_ram_mb INTEGER,
    cpu_cores INTEGER DEFAULT 1,
    
    -- Model status
    is_active BOOLEAN DEFAULT true,
    is_production BOOLEAN DEFAULT false,
    deployment_status VARCHAR(20) DEFAULT 'development',
    
    -- Metadata
    description TEXT,
    training_dataset_id UUID,
    parent_model_id UUID REFERENCES ml_models(id),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(name, version)
);

-- Training datasets
CREATE TABLE training_datasets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    version VARCHAR(50) NOT NULL,
    
    -- Dataset metadata
    dataset_type VARCHAR(50) NOT NULL, -- 'video', 'image', 'audio', 'text'
    task_type VARCHAR(100) NOT NULL,
    
    -- Data location and format
    data_path VARCHAR(500) NOT NULL,
    annotations_path VARCHAR(500),
    format VARCHAR(50), -- 'coco', 'yolo', 'custom'
    
    -- Dataset statistics
    total_samples INTEGER NOT NULL,
    training_samples INTEGER,
    validation_samples INTEGER,
    test_samples INTEGER,
    
    -- Data characteristics
    data_size_gb DECIMAL(10,3),
    num_classes INTEGER,
    class_distribution JSONB,
    
    -- Quality metrics
    annotation_quality_score DECIMAL(5,4),
    data_balance_score DECIMAL(5,4),
    
    -- Status
    is_active BOOLEAN DEFAULT true,
    processing_status processing_status DEFAULT 'completed',
    
    -- Metadata
    description TEXT,
    source_description TEXT,
    collection_date DATE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(name, version)
);

-- ML experiments tracking (integrated with MLflow)
CREATE TABLE ml_experiments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    mlflow_experiment_id VARCHAR(255),
    mlflow_run_id VARCHAR(255),
    
    -- Experiment metadata
    name VARCHAR(255) NOT NULL,
    description TEXT,
    
    -- Model and data
    model_id UUID REFERENCES ml_models(id),
    dataset_id UUID REFERENCES training_datasets(id),
    base_model_id UUID REFERENCES ml_models(id),
    
    -- Training configuration
    hyperparameters JSONB,
    training_config JSONB,
    
    -- Results
    metrics JSONB,
    artifacts JSONB,
    
    -- Status
    status processing_status DEFAULT 'queued',
    
    -- Timing
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    duration_minutes INTEGER,
    
    -- Resource usage
    gpu_hours DECIMAL(8,3),
    compute_cost DECIMAL(10,2),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- REINFORCEMENT LEARNING
-- ============================================================================

-- RL environments for different optimization tasks
CREATE TABLE rl_environments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) UNIQUE NOT NULL,
    
    -- Environment configuration
    environment_type VARCHAR(50) NOT NULL, -- 'video_editing', 'pacing', 'quality'
    state_space_dim INTEGER NOT NULL,
    action_space_dim INTEGER NOT NULL,
    reward_function_type VARCHAR(50),
    
    -- Environment parameters
    config JSONB NOT NULL,
    
    -- Status
    is_active BOOLEAN DEFAULT true,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- RL agents (policies) for different tasks
CREATE TABLE rl_agents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    environment_id UUID NOT NULL REFERENCES rl_environments(id),
    name VARCHAR(100) NOT NULL,
    
    -- Agent configuration
    algorithm VARCHAR(50) NOT NULL, -- 'ppo', 'sac', 'dqn'
    network_architecture JSONB,
    hyperparameters JSONB,
    
    -- Agent state
    model_path VARCHAR(500),
    checkpoint_path VARCHAR(500),
    
    -- Performance metrics
    average_reward DECIMAL(10,4),
    best_reward DECIMAL(10,4),
    training_episodes INTEGER DEFAULT 0,
    
    -- Status
    is_active BOOLEAN DEFAULT true,
    is_training BOOLEAN DEFAULT false,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(environment_id, name)
);

-- RL training episodes
CREATE TABLE rl_episodes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id UUID NOT NULL REFERENCES rl_agents(id) ON DELETE CASCADE,
    
    -- Episode metadata
    episode_number INTEGER NOT NULL,
    
    -- Episode results
    total_reward DECIMAL(10,4),
    episode_length INTEGER,
    final_state JSONB,
    
    -- Performance metrics
    actions_taken JSONB,
    state_trajectory JSONB,
    
    -- Context (what video/client this was for)
    video_id UUID REFERENCES videos(id),
    client_id UUID REFERENCES clients(id),
    
    -- Timing
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- MODEL PERFORMANCE AND MONITORING
-- ============================================================================

-- Real-time model performance tracking
CREATE TABLE model_performance (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_id UUID NOT NULL REFERENCES ml_models(id) ON DELETE CASCADE,
    service_id UUID REFERENCES ai_services(id),
    
    -- Performance metrics
    accuracy DECIMAL(5,4),
    precision_score DECIMAL(5,4),
    recall DECIMAL(5,4),
    f1_score DECIMAL(5,4),
    
    -- Speed metrics
    inference_time_ms DECIMAL(8,3),
    throughput_per_second DECIMAL(8,3),
    
    -- Resource usage
    gpu_utilization DECIMAL(5,4),
    memory_usage_mb INTEGER,
    cpu_utilization DECIMAL(5,4),
    
    -- Data characteristics
    batch_size INTEGER,
    input_dimensions JSONB,
    
    -- Context
    video_id UUID REFERENCES videos(id),
    client_id UUID REFERENCES clients(id),
    
    -- Error tracking
    error_rate DECIMAL(5,4),
    error_types JSONB,
    
    measured_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Model drift detection
CREATE TABLE model_drift_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_id UUID NOT NULL REFERENCES ml_models(id) ON DELETE CASCADE,
    
    -- Drift metrics
    feature_drift_score DECIMAL(5,4),
    prediction_drift_score DECIMAL(5,4),
    data_quality_score DECIMAL(5,4),
    
    -- Statistical tests
    ks_test_statistic DECIMAL(10,6),
    chi_square_statistic DECIMAL(10,6),
    p_value DECIMAL(10,6),
    
    -- Threshold alerts
    drift_detected BOOLEAN DEFAULT false,
    alert_level VARCHAR(20), -- 'low', 'medium', 'high', 'critical'
    
    -- Reference data
    reference_period_start TIMESTAMP WITH TIME ZONE,
    reference_period_end TIMESTAMP WITH TIME ZONE,
    comparison_period_start TIMESTAMP WITH TIME ZONE,
    comparison_period_end TIMESTAMP WITH TIME ZONE,
    
    -- Recommendations
    recommended_action VARCHAR(100),
    retrain_recommended BOOLEAN DEFAULT false,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- A/B testing for model comparisons
CREATE TABLE ab_tests (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    
    -- Test configuration
    control_model_id UUID NOT NULL REFERENCES ml_models(id),
    treatment_model_id UUID NOT NULL REFERENCES ml_models(id),
    traffic_split DECIMAL(3,2) DEFAULT 0.5, -- percentage to treatment
    
    -- Test criteria
    success_metric VARCHAR(100), -- 'accuracy', 'user_satisfaction', 'processing_time'
    minimum_sample_size INTEGER DEFAULT 100,
    confidence_level DECIMAL(3,2) DEFAULT 0.95,
    
    -- Test status
    status processing_status DEFAULT 'queued',
    is_active BOOLEAN DEFAULT true,
    
    -- Results
    control_metric_value DECIMAL(10,6),
    treatment_metric_value DECIMAL(10,6),
    statistical_significance DECIMAL(5,4),
    winner VARCHAR(20), -- 'control', 'treatment', 'inconclusive'
    
    -- Timing
    started_at TIMESTAMP WITH TIME ZONE,
    ended_at TIMESTAMP WITH TIME ZONE,
    planned_duration_days INTEGER,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- A/B test assignments
CREATE TABLE ab_test_assignments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    test_id UUID NOT NULL REFERENCES ab_tests(id) ON DELETE CASCADE,
    video_id UUID NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
    
    -- Assignment details
    assigned_variant VARCHAR(20) NOT NULL, -- 'control', 'treatment'
    assigned_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Results
    outcome_value DECIMAL(10,6),
    outcome_measured_at TIMESTAMP WITH TIME ZONE,
    
    UNIQUE(test_id, video_id)
);

-- ============================================================================
-- INDEXES FOR ML TABLES
-- ============================================================================

-- Model registry indexes
CREATE INDEX idx_ml_models_type ON ml_models(model_type);
CREATE INDEX idx_ml_models_category ON ml_models(task_category);
CREATE INDEX idx_ml_models_active ON ml_models(is_active);
CREATE INDEX idx_ml_models_production ON ml_models(is_production);

-- Dataset indexes
CREATE INDEX idx_training_datasets_type ON training_datasets(dataset_type);
CREATE INDEX idx_training_datasets_task ON training_datasets(task_type);
CREATE INDEX idx_training_datasets_active ON training_datasets(is_active);

-- Experiment indexes
CREATE INDEX idx_ml_experiments_model ON ml_experiments(model_id);
CREATE INDEX idx_ml_experiments_dataset ON ml_experiments(dataset_id);
CREATE INDEX idx_ml_experiments_status ON ml_experiments(status);
CREATE INDEX idx_ml_experiments_created ON ml_experiments(created_at);

-- RL indexes
CREATE INDEX idx_rl_agents_env ON rl_agents(environment_id);
CREATE INDEX idx_rl_episodes_agent ON rl_episodes(agent_id);
CREATE INDEX idx_rl_episodes_video ON rl_episodes(video_id);

-- Performance indexes
CREATE INDEX idx_model_performance_model ON model_performance(model_id);
CREATE INDEX idx_model_performance_service ON model_performance(service_id);
CREATE INDEX idx_model_performance_time ON model_performance(measured_at);

-- Drift detection indexes
CREATE INDEX idx_model_drift_model ON model_drift_metrics(model_id);
CREATE INDEX idx_model_drift_detected ON model_drift_metrics(drift_detected);
CREATE INDEX idx_model_drift_created ON model_drift_metrics(created_at);

-- A/B testing indexes
CREATE INDEX idx_ab_tests_control_model ON ab_tests(control_model_id);
CREATE INDEX idx_ab_tests_treatment_model ON ab_tests(treatment_model_id);
CREATE INDEX idx_ab_tests_active ON ab_tests(is_active);
CREATE INDEX idx_ab_test_assignments_test ON ab_test_assignments(test_id);
CREATE INDEX idx_ab_test_assignments_video ON ab_test_assignments(video_id);

-- Composite indexes for common queries
CREATE INDEX idx_model_performance_model_time ON model_performance(model_id, measured_at);
CREATE INDEX idx_rl_episodes_agent_episode ON rl_episodes(agent_id, episode_number);

-- JSONB indexes for metadata queries
CREATE INDEX idx_ml_models_config ON ml_models USING GIN (COALESCE(training_dataset_id::text, ''));
CREATE INDEX idx_experiments_hyperparams ON ml_experiments USING GIN (hyperparameters);
CREATE INDEX idx_experiments_metrics ON ml_experiments USING GIN (metrics);

-- ============================================================================
-- TRIGGERS FOR ML TABLES
-- ============================================================================

-- Apply update triggers
CREATE TRIGGER update_ml_models_updated_at
    BEFORE UPDATE ON ml_models
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_training_datasets_updated_at
    BEFORE UPDATE ON training_datasets
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_ml_experiments_updated_at
    BEFORE UPDATE ON ml_experiments
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_rl_environments_updated_at
    BEFORE UPDATE ON rl_environments
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_rl_agents_updated_at
    BEFORE UPDATE ON rl_agents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_ab_tests_updated_at
    BEFORE UPDATE ON ab_tests
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();