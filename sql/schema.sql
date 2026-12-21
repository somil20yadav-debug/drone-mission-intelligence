-- Drone Mission Intelligence — SQLite schema
-- Telemetry is SYNTHETIC sample data (seeded generator); schema is designed
-- so real DJI/RPTO logs converted to the same columns drop in unchanged.

DROP TABLE IF EXISTS telemetry;
DROP TABLE IF EXISTS mission_summary;
DROP TABLE IF EXISTS missions;
DROP TABLE IF EXISTS batteries;

CREATE TABLE batteries (
    battery_id              TEXT PRIMARY KEY,
    cycles_at_start         INTEGER,
    internal_resistance_ohm REAL,
    nameplate_capacity_mah  INTEGER,
    usable_capacity_mah     INTEGER,
    cells                   INTEGER,
    chemistry               TEXT
);

CREATE TABLE missions (
    mission_id         TEXT PRIMARY KEY,
    mission_type       TEXT,
    battery_id         TEXT REFERENCES batteries(battery_id),
    start_time         TEXT,
    planned_altitude_m REAL,
    planned_radius_m   REAL,
    base_wind_ms       REAL,
    data_source        TEXT
);

CREATE TABLE telemetry (
    mission_id           TEXT REFERENCES missions(mission_id),
    timestamp            TEXT,
    elapsed_s            INTEGER,
    latitude             REAL,
    longitude            REAL,
    altitude_agl_m       REAL,
    speed_ms             REAL,
    heading_deg          REAL,
    distance_from_home_m REAL,
    battery_pct          REAL,
    voltage_v            REAL,
    current_a            REAL,
    wind_ms              REAL,
    gps_satellites       INTEGER,
    signal_dbm           REAL,
    flight_mode          TEXT,
    anomaly_flags        TEXT
);
CREATE INDEX idx_telemetry_mission ON telemetry(mission_id, elapsed_s);

CREATE TABLE mission_summary (
    mission_id                     TEXT PRIMARY KEY,
    duration_s                     INTEGER,
    duration_min                   REAL,
    distance_flown_m               REAL,
    max_altitude_m                 REAL,
    max_distance_home_m            REAL,
    battery_start_pct              REAL,
    battery_end_pct                REAL,
    battery_used_pct               REAL,
    drain_pct_per_min              REAL,
    efficiency_m_per_battery_pct   REAL,
    avg_wind_ms                    REAL,
    max_wind_ms                    REAL,
    avg_current_a                  REAL,
    min_voltage_v                  REAL,
    min_gps_satellites             INTEGER,
    min_signal_dbm                 REAL,
    anomaly_seconds                INTEGER,
    mission_type                   TEXT,
    battery_id                     TEXT,
    start_time                     TEXT,
    planned_altitude_m             REAL,
    planned_radius_m               REAL,
    base_wind_ms                   REAL,
    data_source                    TEXT
);
