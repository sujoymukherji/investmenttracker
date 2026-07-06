CREATE SEQUENCE IF NOT EXISTS job_run_number START 1;

CREATE TABLE IF NOT EXISTS users (
    id VARCHAR PRIMARY KEY,
    email VARCHAR NOT NULL UNIQUE,
    password_hash VARCHAR,
    timezone VARCHAR NOT NULL DEFAULT 'Asia/Kolkata',
    base_currency VARCHAR NOT NULL DEFAULT 'INR',
    status VARCHAR NOT NULL DEFAULT 'active',
    preferences_json JSON,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS investors (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    pan_fingerprint VARCHAR,
    pan_ciphertext VARCHAR,
    pan_last4 VARCHAR,
    legal_name VARCHAR NOT NULL,
    relationship VARCHAR NOT NULL,
    date_of_birth DATE,
    residency VARCHAR NOT NULL DEFAULT 'IN',
    tax_profile VARCHAR NOT NULL DEFAULT 'individual',
    status VARCHAR NOT NULL DEFAULT 'active',
    metadata_json JSON,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    UNIQUE (user_id, pan_fingerprint)
);

CREATE TABLE IF NOT EXISTS accounts (
    id VARCHAR PRIMARY KEY,
    investor_id VARCHAR NOT NULL,
    account_type VARCHAR NOT NULL,
    provider_name VARCHAR,
    masked_reference VARCHAR,
    currency VARCHAR NOT NULL DEFAULT 'INR',
    status VARCHAR NOT NULL DEFAULT 'active',
    metadata_json JSON,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS instruments (
    id VARCHAR PRIMARY KEY,
    asset_class VARCHAR NOT NULL,
    name VARCHAR NOT NULL,
    isin VARCHAR,
    symbol VARCHAR,
    exchange VARCHAR,
    scheme_code VARCHAR,
    sfin VARCHAR,
    issuer VARCHAR,
    status VARCHAR NOT NULL DEFAULT 'active',
    metadata_json JSON,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS instrument_aliases (
    id VARCHAR PRIMARY KEY,
    instrument_id VARCHAR NOT NULL,
    source VARCHAR NOT NULL,
    alias_type VARCHAR NOT NULL,
    alias_value VARCHAR NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    UNIQUE (source, alias_type, alias_value)
);

CREATE TABLE IF NOT EXISTS documents (
    id VARCHAR PRIMARY KEY,
    owner_type VARCHAR NOT NULL,
    owner_id VARCHAR,
    category VARCHAR NOT NULL,
    filename VARCHAR NOT NULL,
    mime_type VARCHAR NOT NULL,
    size_bytes BIGINT NOT NULL,
    checksum VARCHAR NOT NULL,
    object_path VARCHAR NOT NULL,
    encrypted BOOLEAN NOT NULL DEFAULT false,
    status VARCHAR NOT NULL DEFAULT 'stored',
    retention_until DATE,
    metadata_json JSON,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS import_batches (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    source_type VARCHAR NOT NULL,
    document_id VARCHAR,
    parser_key VARCHAR,
    parser_version VARCHAR,
    status VARCHAR NOT NULL DEFAULT 'created',
    totals_json JSON,
    error_message VARCHAR,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS raw_records (
    id VARCHAR PRIMARY KEY,
    batch_id VARCHAR NOT NULL,
    row_number INTEGER NOT NULL,
    raw_json JSON,
    raw_text VARCHAR,
    source_locator VARCHAR,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    UNIQUE (batch_id, row_number)
);

CREATE TABLE IF NOT EXISTS normalized_records (
    id VARCHAR PRIMARY KEY,
    raw_record_id VARCHAR NOT NULL,
    record_type VARCHAR NOT NULL,
    canonical_json JSON NOT NULL,
    confidence DECIMAL(8, 6),
    status VARCHAR NOT NULL DEFAULT 'pending_review',
    committed_entity_type VARCHAR,
    committed_entity_id VARCHAR,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS validation_issues (
    id VARCHAR PRIMARY KEY,
    normalized_record_id VARCHAR NOT NULL,
    severity VARCHAR NOT NULL,
    code VARCHAR NOT NULL,
    field VARCHAR,
    message VARCHAR NOT NULL,
    resolution VARCHAR,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS transactions (
    id VARCHAR PRIMARY KEY,
    investor_id VARCHAR NOT NULL,
    account_id VARCHAR NOT NULL,
    instrument_id VARCHAR NOT NULL,
    transaction_type VARCHAR NOT NULL,
    trade_date DATE NOT NULL,
    settle_date DATE,
    quantity DECIMAL(28, 10) NOT NULL DEFAULT 0,
    unit_price DECIMAL(28, 10) NOT NULL DEFAULT 0,
    gross_amount DECIMAL(28, 6) NOT NULL DEFAULT 0,
    net_amount DECIMAL(28, 6) NOT NULL DEFAULT 0,
    currency VARCHAR NOT NULL DEFAULT 'INR',
    source_record_id VARCHAR,
    status VARCHAR NOT NULL DEFAULT 'committed',
    metadata_json JSON,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    UNIQUE (source_record_id)
);

CREATE TABLE IF NOT EXISTS transaction_charges (
    id VARCHAR PRIMARY KEY,
    transaction_id VARCHAR NOT NULL,
    charge_type VARCHAR NOT NULL,
    amount DECIMAL(28, 6) NOT NULL,
    tax_deductible BOOLEAN NOT NULL DEFAULT false,
    metadata_json JSON,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS calculation_runs (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    run_type VARCHAR NOT NULL,
    as_of_date DATE NOT NULL,
    calculation_version VARCHAR NOT NULL,
    status VARCHAR NOT NULL DEFAULT 'running',
    reason VARCHAR,
    inputs_json JSON,
    started_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    completed_at TIMESTAMP,
    error_message VARCHAR
);

CREATE TABLE IF NOT EXISTS holdings (
    id VARCHAR PRIMARY KEY,
    investor_id VARCHAR NOT NULL,
    account_id VARCHAR NOT NULL,
    instrument_id VARCHAR NOT NULL,
    quantity DECIMAL(28, 10) NOT NULL DEFAULT 0,
    cost_basis DECIMAL(28, 6) NOT NULL DEFAULT 0,
    market_value DECIMAL(28, 6) NOT NULL DEFAULT 0,
    price_date DATE,
    realized_pnl DECIMAL(28, 6) NOT NULL DEFAULT 0,
    unrealized_pnl DECIMAL(28, 6) NOT NULL DEFAULT 0,
    calculation_run_id VARCHAR,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    UNIQUE (investor_id, account_id, instrument_id)
);

CREATE TABLE IF NOT EXISTS tax_lots (
    id VARCHAR PRIMARY KEY,
    acquisition_transaction_id VARCHAR NOT NULL,
    investor_id VARCHAR NOT NULL,
    instrument_id VARCHAR NOT NULL,
    open_quantity DECIMAL(28, 10) NOT NULL,
    unit_cost DECIMAL(28, 10) NOT NULL,
    acquisition_date DATE NOT NULL,
    rule_version VARCHAR NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS disposal_allocations (
    id VARCHAR PRIMARY KEY,
    disposal_transaction_id VARCHAR NOT NULL,
    tax_lot_id VARCHAR NOT NULL,
    quantity DECIMAL(28, 10) NOT NULL,
    proceeds DECIMAL(28, 6) NOT NULL,
    allocated_cost DECIMAL(28, 6) NOT NULL,
    gain DECIMAL(28, 6) NOT NULL,
    term_class VARCHAR NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    UNIQUE (disposal_transaction_id, tax_lot_id)
);

CREATE TABLE IF NOT EXISTS providers (
    id VARCHAR PRIMARY KEY,
    provider_key VARCHAR NOT NULL UNIQUE,
    domain VARCHAR NOT NULL,
    priority INTEGER NOT NULL DEFAULT 100,
    enabled BOOLEAN NOT NULL DEFAULT true,
    config_json JSON,
    terms_note VARCHAR,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS provider_runs (
    id VARCHAR PRIMARY KEY,
    provider_id VARCHAR NOT NULL,
    job_type VARCHAR NOT NULL,
    status VARCHAR NOT NULL,
    requested_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    completed_at TIMESTAMP,
    counters_json JSON,
    error_message VARCHAR
);

CREATE TABLE IF NOT EXISTS price_observations (
    id VARCHAR PRIMARY KEY,
    instrument_id VARCHAR NOT NULL,
    provider_id VARCHAR,
    provider_key VARCHAR NOT NULL,
    price_type VARCHAR NOT NULL,
    price_date DATE NOT NULL,
    value DECIMAL(28, 10) NOT NULL,
    currency VARCHAR NOT NULL DEFAULT 'INR',
    retrieved_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    quality_status VARCHAR NOT NULL DEFAULT 'ok',
    raw_ref VARCHAR,
    metadata_json JSON,
    UNIQUE (instrument_id, provider_key, price_type, price_date)
);

CREATE TABLE IF NOT EXISTS payment_schedules (
    id VARCHAR PRIMARY KEY,
    investor_id VARCHAR NOT NULL,
    account_id VARCHAR,
    instrument_id VARCHAR,
    schedule_type VARCHAR NOT NULL,
    amount DECIMAL(28, 6) NOT NULL,
    frequency VARCHAR NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    next_due_date DATE,
    grace_days INTEGER NOT NULL DEFAULT 0,
    status VARCHAR NOT NULL DEFAULT 'active',
    reminder_config_json JSON,
    metadata_json JSON,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS payment_events (
    id VARCHAR PRIMARY KEY,
    schedule_id VARCHAR NOT NULL,
    expected_date DATE NOT NULL,
    expected_amount DECIMAL(28, 6) NOT NULL,
    paid_date DATE,
    paid_amount DECIMAL(28, 6),
    status VARCHAR NOT NULL DEFAULT 'upcoming',
    linked_transaction_id VARCHAR,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    UNIQUE (schedule_id, expected_date)
);

CREATE TABLE IF NOT EXISTS notifications (
    id VARCHAR PRIMARY KEY,
    event_type VARCHAR NOT NULL,
    entity_type VARCHAR NOT NULL,
    entity_id VARCHAR NOT NULL,
    channel VARCHAR NOT NULL,
    idempotency_key VARCHAR NOT NULL UNIQUE,
    scheduled_at TIMESTAMP NOT NULL,
    sent_at TIMESTAMP,
    status VARCHAR NOT NULL DEFAULT 'scheduled',
    payload_json JSON,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS email_ingestion_state (
    id VARCHAR PRIMARY KEY,
    mailbox_key VARCHAR NOT NULL UNIQUE,
    last_cursor VARCHAR,
    last_scanned_at TIMESTAMP,
    query VARCHAR,
    status VARCHAR NOT NULL DEFAULT 'active',
    metadata_json JSON,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS email_messages (
    id VARCHAR PRIMARY KEY,
    external_message_id VARCHAR NOT NULL UNIQUE,
    thread_id VARCHAR,
    sent_at TIMESTAMP,
    sender VARCHAR,
    subject VARCHAR,
    metadata_json JSON,
    processed_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS research_sources (
    id VARCHAR PRIMARY KEY,
    source_key VARCHAR NOT NULL UNIQUE,
    source_type VARCHAR NOT NULL,
    base_url VARCHAR,
    enabled BOOLEAN NOT NULL DEFAULT true,
    usage_note VARCHAR,
    config_json JSON,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS research_observations (
    id VARCHAR PRIMARY KEY,
    source_id VARCHAR,
    source_key VARCHAR NOT NULL,
    subject_type VARCHAR NOT NULL,
    subject_id VARCHAR NOT NULL,
    metric_key VARCHAR NOT NULL,
    value_json JSON NOT NULL,
    observed_at TIMESTAMP NOT NULL,
    retrieved_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    confidence DECIMAL(8, 6) NOT NULL DEFAULT 1,
    source_url VARCHAR,
    raw_ref VARCHAR,
    usage_note VARCHAR,
    UNIQUE (source_key, subject_type, subject_id, metric_key, observed_at)
);

CREATE TABLE IF NOT EXISTS research_features (
    id VARCHAR PRIMARY KEY,
    subject_type VARCHAR NOT NULL,
    subject_id VARCHAR NOT NULL,
    feature_key VARCHAR NOT NULL,
    feature_value_json JSON NOT NULL,
    as_of_date DATE NOT NULL,
    confidence DECIMAL(8, 6) NOT NULL DEFAULT 1,
    source_observation_ids JSON,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    UNIQUE (subject_type, subject_id, feature_key, as_of_date)
);

CREATE TABLE IF NOT EXISTS recommendation_runs (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    mode VARCHAR NOT NULL,
    as_of_date DATE NOT NULL,
    inputs_json JSON,
    assumptions_json JSON,
    confidence DECIMAL(8, 6),
    status VARCHAR NOT NULL DEFAULT 'completed',
    calculation_version VARCHAR NOT NULL DEFAULT 'recommendation-0.1',
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS recommendation_items (
    id VARCHAR PRIMARY KEY,
    run_id VARCHAR NOT NULL,
    subject_type VARCHAR,
    subject_id VARCHAR,
    action VARCHAR NOT NULL,
    rationale VARCHAR,
    evidence_json JSON,
    priority INTEGER,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS report_requests (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    report_type VARCHAR NOT NULL,
    filters_json JSON,
    as_of_date DATE,
    status VARCHAR NOT NULL DEFAULT 'queued',
    output_path VARCHAR,
    template_version VARCHAR NOT NULL DEFAULT 'report-0.1',
    calculation_run_id VARCHAR,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    completed_at TIMESTAMP,
    error_message VARCHAR
);

CREATE TABLE IF NOT EXISTS background_jobs (
    id VARCHAR PRIMARY KEY,
    run_number BIGINT NOT NULL DEFAULT nextval('job_run_number'),
    job_type VARCHAR NOT NULL,
    status VARCHAR NOT NULL DEFAULT 'queued',
    idempotency_key VARCHAR NOT NULL UNIQUE,
    payload_json JSON,
    attempts INTEGER NOT NULL DEFAULT 0,
    max_attempts INTEGER NOT NULL DEFAULT 3,
    scheduled_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message VARCHAR,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp,
    updated_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS audit_events (
    id VARCHAR PRIMARY KEY,
    user_id VARCHAR,
    event_type VARCHAR NOT NULL,
    entity_type VARCHAR,
    entity_id VARCHAR,
    details_json JSON,
    created_at TIMESTAMP NOT NULL DEFAULT current_timestamp
);

CREATE INDEX IF NOT EXISTS idx_investors_user ON investors(user_id);
CREATE INDEX IF NOT EXISTS idx_accounts_investor ON accounts(investor_id);
CREATE INDEX IF NOT EXISTS idx_instruments_asset ON instruments(asset_class);
CREATE INDEX IF NOT EXISTS idx_transactions_investor_date ON transactions(investor_id, trade_date);
CREATE INDEX IF NOT EXISTS idx_transactions_instrument_date ON transactions(instrument_id, trade_date);
CREATE INDEX IF NOT EXISTS idx_holdings_investor ON holdings(investor_id);
CREATE INDEX IF NOT EXISTS idx_tax_lots_instrument_date ON tax_lots(instrument_id, acquisition_date);
CREATE INDEX IF NOT EXISTS idx_price_instrument_date ON price_observations(instrument_id, price_date);
CREATE INDEX IF NOT EXISTS idx_payment_schedules_due ON payment_schedules(next_due_date, status);
CREATE INDEX IF NOT EXISTS idx_payment_events_status ON payment_events(status, expected_date);
CREATE INDEX IF NOT EXISTS idx_import_batches_status ON import_batches(status, created_at);
CREATE INDEX IF NOT EXISTS idx_background_jobs_status ON background_jobs(status, scheduled_at);
CREATE INDEX IF NOT EXISTS idx_research_subject_metric ON research_observations(subject_type, subject_id, metric_key);
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_events(created_at);
