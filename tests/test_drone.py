"""Tests: generator schema/physics, cleaning, risk, compliance, battery."""
import pandas as pd
import pytest

from battery import c_rate, discharge_rate_pct_per_min, health_flag, voltage_sag_v
from cleaning import TELEMETRY_COLUMNS, clean_telemetry, flag_anomalies, mission_summary
from generate_data import generate, ocv_voltage, usable_capacity_mah
from risk import compliance_checks, preflight_risk_score


@pytest.fixture(scope="module")
def data():
    return generate(n_missions=6, seed=42)


def test_generator_schema(data):
    missions, telemetry, batteries = data
    assert list(telemetry.columns) == TELEMETRY_COLUMNS
    assert len(missions) == 6 and len(batteries) == 4
    assert telemetry["mission_id"].nunique() == 6
    assert (missions["data_source"] == "synthetic_generator_seed42").all()


def test_generator_reproducible(data):
    _, telemetry2, _ = generate(n_missions=6, seed=42)
    pd.testing.assert_frame_equal(data[1], telemetry2)


def test_generator_physics_ranges(data):
    _, tel, _ = data
    assert tel["battery_pct"].between(0, 100).all()
    assert tel["voltage_v"].between(11, 17).all()
    assert (tel["altitude_agl_m"] >= 0).all()
    assert tel["gps_satellites"].between(4, 20).all()
    # Battery drains over each mission
    for _, grp in tel.groupby("mission_id"):
        assert grp["battery_pct"].iloc[-1] < grp["battery_pct"].iloc[0]


def test_ocv_curve():
    assert ocv_voltage(100) == pytest.approx(16.8, abs=0.01)
    assert ocv_voltage(0) == pytest.approx(13.2, abs=0.01)
    assert ocv_voltage(50) > ocv_voltage(20)


def test_capacity_fade():
    assert usable_capacity_mah(0) == 8000
    assert usable_capacity_mah(200) < usable_capacity_mah(50)
    assert usable_capacity_mah(10000) == pytest.approx(8000 * 0.78)


def test_cleaning_dedupes_and_flags(data):
    missions, tel, _ = data
    dirty = pd.concat([tel, tel.head(10)], ignore_index=True)
    clean, report = clean_telemetry(dirty)
    assert report["duplicates_dropped"] == 10
    assert report["rows_out"] == len(tel)
    assert "anomaly_flags" in clean.columns
    summary = mission_summary(clean, missions)
    assert len(summary) == 6
    assert (summary["drain_pct_per_min"] > 0).all()
    assert (summary["efficiency_m_per_battery_pct"] >= 0).all()


def test_cleaning_rejects_missing_column(data):
    with pytest.raises(ValueError):
        clean_telemetry(data[1].drop(columns=["voltage_v"]))


def test_anomaly_flags():
    df = pd.DataFrame({
        "altitude_agl_m": [50, 130], "distance_from_home_m": [100, 600],
        "gps_satellites": [16, 6], "wind_ms": [3, 12],
        "battery_pct": [80, 20], "voltage_v": [15.5, 13.5]})
    out = flag_anomalies(df)
    assert out["anomaly_flags"].iloc[0] == ""
    for flag in ["altitude_above_120m", "beyond_geofence_500m", "gps_low",
                 "wind_high", "battery_below_30pct", "voltage_sag"]:
        assert flag in out["anomaly_flags"].iloc[1]


def test_risk_score_bands():
    calm, band, _ = preflight_risk_score(2, 98, 17, 100, 40)
    assert band == "LOW" and calm < 25
    wild, band, factors = preflight_risk_score(11, 72, 6, 600, 130)
    assert band == "NO-GO" and wild >= 75
    assert set(factors) == {"wind", "battery_health", "gps", "distance",
                            "altitude"}
    mid, _, _ = preflight_risk_score(6, 88, 11, 300, 90)
    assert calm < mid < wild


def test_compliance_checks():
    ok = compliance_checks(90, 300, 45, 15, 5)
    assert all(c["status"] == "PASS" for c in ok)
    bad = compliance_checks(130, 620, 15, 6, 13)
    assert all(c["status"] == "FAIL" for c in bad)
    warn = compliance_checks(118, 480, 25, 8, 11)
    assert any(c["status"] == "WARN" for c in warn)


def test_battery_math():
    assert discharge_rate_pct_per_min(100, 40, 600) == pytest.approx(6.0)
    assert discharge_rate_pct_per_min(100, 40, 0) == 0.0
    assert c_rate(5.2, 5200) == pytest.approx(1.0)
    assert voltage_sag_v(100, 16.0) == pytest.approx(0.8, abs=0.01)
    assert health_flag(95, 0.5) == "GOOD"
    assert health_flag(85, 1.0) == "WATCH"
    assert health_flag(78, 1.5) == "RETIRE_SOON"
