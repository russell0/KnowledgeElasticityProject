-- Initial PostgreSQL schema for KEO. Loaded by docker-compose on first boot.

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE SCHEMA IF NOT EXISTS keo;

CREATE TABLE IF NOT EXISTS keo.ingestion_checkpoints (
    id BIGSERIAL PRIMARY KEY,
    source TEXT NOT NULL,
    entity TEXT NOT NULL,
    bucket TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending', 'running', 'success', 'failed')),
    start_time TIMESTAMPTZ,
    end_time TIMESTAMPTZ,
    records_count BIGINT,
    output_path TEXT,
    error_message TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (source, entity, bucket)
);

CREATE INDEX IF NOT EXISTS idx_checkpoints_source_status
    ON keo.ingestion_checkpoints (source, status);

CREATE TABLE IF NOT EXISTS keo.expert_assessments (
    id BIGSERIAL PRIMARY KEY,
    domain_id TEXT NOT NULL,
    quarter TEXT NOT NULL,
    expert_id_hash TEXT NOT NULL,
    fraction_replaceable NUMERIC(4,3) NOT NULL CHECK (fraction_replaceable BETWEEN 0 AND 1),
    submitted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (domain_id, quarter, expert_id_hash)
);

CREATE TABLE IF NOT EXISTS keo.mart_estimates (
    estimate_id TEXT PRIMARY KEY,
    domain_id TEXT NOT NULL,
    specification_id TEXT NOT NULL,
    beta_hat DOUBLE PRECISION NOT NULL,
    beta_se DOUBLE PRECISION NOT NULL,
    epsilon_hat DOUBLE PRECISION NOT NULL,
    epsilon_ci_lower DOUBLE PRECISION NOT NULL,
    epsilon_ci_upper DOUBLE PRECISION NOT NULL,
    n_observations INTEGER NOT NULL,
    n_clusters INTEGER NOT NULL,
    n_periods INTEGER NOT NULL,
    f_statistic DOUBLE PRECISION,
    placebo_pvalue DOUBLE PRECISION,
    input_data_hash TEXT NOT NULL,
    input_data_version TEXT NOT NULL,
    code_commit_sha TEXT NOT NULL,
    config_hash TEXT NOT NULL,
    mlflow_run_id TEXT NOT NULL,
    container_digest TEXT NOT NULL,
    estimated_at TIMESTAMPTZ NOT NULL,
    estimator_name TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    bootstrap_distribution_path TEXT,
    data_provenance TEXT NOT NULL DEFAULT 'synthetic'
        CHECK (data_provenance IN ('synthetic', 'real')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_estimates_domain
    ON keo.mart_estimates (domain_id, estimated_at DESC);

CREATE TABLE IF NOT EXISTS keo.mart_monthly_panel (
    domain_id TEXT NOT NULL,
    month DATE NOT NULL,
    effort_primary DOUBLE PRECISION NOT NULL,
    effort_indexed DOUBLE PRECISION NOT NULL,
    effort_secondary_a DOUBLE PRECISION,
    effort_secondary_b DOUBLE PRECISION,
    capability_index DOUBLE PRECISION NOT NULL CHECK (capability_index BETWEEN 0 AND 1),
    capability_benchmark DOUBLE PRECISION CHECK (capability_benchmark BETWEEN 0 AND 1),
    capability_adoption DOUBLE PRECISION CHECK (capability_adoption BETWEEN 0 AND 1),
    capability_expert DOUBLE PRECISION CHECK (capability_expert BETWEEN 0 AND 1),
    is_post_ai BOOLEAN NOT NULL,
    PRIMARY KEY (domain_id, month)
);

CREATE TABLE IF NOT EXISTS keo.dim_domain (
    domain_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    primary_effort_proxy TEXT NOT NULL,
    capability_anchor TEXT NOT NULL,
    sort_order INTEGER NOT NULL UNIQUE
);

INSERT INTO keo.dim_domain (domain_id, name, description, primary_effort_proxy, capability_anchor, sort_order) VALUES
    ('swe',  'Software Engineering',     'Software-engineering effort and AI tools.',                        'Stack Overflow Q&A volume',     'HumanEval, SWE-bench',     1),
    ('math', 'Mathematics',              'Mathematics research and learning.',                                'Math.SE posts; arXiv math',     'MATH, AIME',               2),
    ('stats','Statistics & Data Science','Statistics and data-science effort.',                               'CrossValidated posts',           'DSEval, MMLU stats',       3),
    ('med',  'Medicine',                 'Clinical and biomedical knowledge production.',                     'PubMed publication rate',        'MedQA, MultiMedQA',        4),
    ('law',  'Law',                      'Legal opinion production and citation patterns.',                   'CourtListener opinions',         'LegalBench, Bar Exam',     5),
    ('acad', 'Academic Research',        'Cross-discipline academic publishing and citation effort.',          'OpenAlex publications',          'HELM, GPQA',               6),
    ('enc',  'Encyclopedic Knowledge',   'General-purpose encyclopedic editing.',                              'Wikipedia editor counts',        'MMLU, TriviaQA',           7),
    ('cs',   'Customer Support',         'Customer-support knowledge in product communities.',                 'Reddit subreddit activity',      'Custom CX benchmarks',     8)
ON CONFLICT (domain_id) DO NOTHING;
