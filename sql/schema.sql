-- TelemetryFlow database schema (Day 5)
-- Run with: psql -d telemetryflow -f sql/schema.sql
-- Safe to re-run: tables are dropped and rebuilt.

DROP TABLE IF EXISTS processed_telemetry;
DROP TABLE IF EXISTS raw_telemetry;
DROP TABLE IF EXISTS satellites;

-- Reference table: one row per satellite we monitor.
CREATE TABLE satellites (
    satellite_id  VARCHAR(20)  PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    orbit_type    VARCHAR(10)  NOT NULL CHECK (orbit_type IN ('LEO', 'MEO', 'GEO')),
    launch_date   DATE,
    is_active     BOOLEAN      NOT NULL DEFAULT TRUE
);

-- Raw layer: exactly what arrived, stored as text. No rules, no rejections.
CREATE TABLE raw_telemetry (
    raw_id               BIGSERIAL   PRIMARY KEY,
    satellite_id         TEXT,
    measured_at          TEXT,
    battery_voltage      TEXT,
    solar_output_w       TEXT,
    temperature_c        TEXT,
    signal_strength_dbm  TEXT,
    altitude_km          TEXT,
    status               TEXT,
    received_at          TEXT,
    source_file          TEXT        NOT NULL,
    loaded_at            TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Processed layer: cleaned, typed, and protected by constraints.
CREATE TABLE processed_telemetry (
    satellite_id         VARCHAR(20)  NOT NULL REFERENCES satellites (satellite_id),
    measured_at          TIMESTAMPTZ  NOT NULL,
    battery_voltage      NUMERIC(5,2),
    solar_output_w       NUMERIC(7,1),
    temperature_c        NUMERIC(5,1),
    signal_strength_dbm  NUMERIC(5,1),
    altitude_km          NUMERIC(7,2),
    status               VARCHAR(20)  NOT NULL,
    received_at          TIMESTAMPTZ  NOT NULL,
    latency_seconds      NUMERIC(8,1),
    is_late              BOOLEAN      NOT NULL,
    PRIMARY KEY (satellite_id, measured_at)
);

CREATE INDEX idx_processed_measured_at ON processed_telemetry (measured_at);

-- Fictional satellites for the simulation.
INSERT INTO satellites (satellite_id, name, orbit_type, launch_date) VALUES
    ('SAT-001', 'Aurora-1',   'LEO', '2024-03-15'),
    ('SAT-002', 'Borealis-2', 'LEO', '2024-09-02'),
    ('SAT-003', 'Cygnus-3',   'LEO', '2025-05-20');