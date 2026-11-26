CREATE TABLE applications (
    app_id SERIAL PRIMARY KEY,
    app_name VARCHAR(150) UNIQUE NOT NULL,
    environment VARCHAR(50) DEFAULT 'Development',
    status VARCHAR(30) DEFAULT 'UNKNOWN',
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE application_logs (
    log_id BIGSERIAL PRIMARY KEY,

    line_id BIGINT UNIQUE,
    app_id INTEGER REFERENCES applications(app_id),

    log_record TEXT,
    event_timestamp TIMESTAMP,
    pid BIGINT,

    level VARCHAR(20),
    component VARCHAR(150),
    addr TEXT,
    content TEXT,

    event_id VARCHAR(100),
    event_template TEXT,

    source VARCHAR(100) DEFAULT 'OpenStack',

    inserted_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE incidents (
    incident_id BIGSERIAL PRIMARY KEY,

    incident_number VARCHAR(30) UNIQUE NOT NULL,

    app_id INTEGER REFERENCES applications(app_id),

    source_log_id BIGINT REFERENCES application_logs(log_id),

    title VARCHAR(255) NOT NULL,
    description TEXT,

    severity VARCHAR(10) NOT NULL
        CHECK (severity IN ('P1', 'P2', 'P3', 'P4')),

    status VARCHAR(30) DEFAULT 'OPEN'
        CHECK (status IN (
            'OPEN',
            'ACKNOWLEDGED',
            'INVESTIGATING',
            'RESOLVED',
            'CLOSED'
        )),

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    acknowledged_at TIMESTAMPTZ,
    resolved_at TIMESTAMPTZ,
    closed_at TIMESTAMPTZ
);
CREATE TABLE incident_events (
    event_id BIGSERIAL PRIMARY KEY,

    incident_id BIGINT REFERENCES incidents(incident_id),

    event_type VARCHAR(100),
    description TEXT,

    event_timestamp TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    performed_by VARCHAR(100)
);
CREATE TABLE sla_policies (
    policy_id SERIAL PRIMARY KEY,

    severity VARCHAR(10) UNIQUE NOT NULL
        CHECK (severity IN ('P1', 'P2', 'P3', 'P4')),

    response_target_minutes INTEGER NOT NULL,
    resolution_target_minutes INTEGER NOT NULL,

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE incident_sla (
    incident_sla_id BIGSERIAL PRIMARY KEY,

    incident_id BIGINT UNIQUE
        REFERENCES incidents(incident_id),

    policy_id INTEGER REFERENCES sla_policies(policy_id),

    response_due TIMESTAMPTZ,
    resolution_due TIMESTAMPTZ,

    response_breached BOOLEAN DEFAULT FALSE,
    resolution_breached BOOLEAN DEFAULT FALSE,

    response_completed_at TIMESTAMPTZ,

    last_checked_at TIMESTAMPTZ
);
CREATE TABLE root_cause_reports (
    report_id BIGSERIAL PRIMARY KEY,

    incident_id BIGINT UNIQUE
        REFERENCES incidents(incident_id),

    root_cause TEXT,
    investigation_notes TEXT,
    corrective_action TEXT,
    preventive_action TEXT,

    resolution_summary TEXT,

    investigated_by VARCHAR(100),

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_logs_timestamp
ON application_logs(event_timestamp);

CREATE INDEX idx_logs_level
ON application_logs(level);

CREATE INDEX idx_logs_component
ON application_logs(component);

CREATE INDEX idx_logs_eventid
ON application_logs(event_id);

CREATE INDEX idx_incidents_severity
ON incidents(severity);

CREATE INDEX idx_incidents_status
ON incidents(status);

CREATE INDEX idx_incidents_created
ON incidents(created_at);

CREATE INDEX idx_incident_events
ON incident_events(incident_id);
INSERT INTO sla_policies
(severity, response_target_minutes, resolution_target_minutes)
VALUES
('P1', 5, 60),
('P2', 15, 240),
('P3', 60, 480),
('P4', 240, 1440);
SELECT * FROM sla_policies
ORDER BY severity;