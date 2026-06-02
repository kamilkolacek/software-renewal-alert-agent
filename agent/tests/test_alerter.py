"""Tests for alerter.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from datetime import date, timedelta
from alerter import Alerter, FiredAlert

REF = date(2026, 6, 1)


def _contract(vendor, days_out=30, auto=False, variance_pct=0.0, utilization=0.9,
              seats=10, seat_cost=50, annual=12000):
    renewal = REF + timedelta(days=days_out)
    monthly = [{
        "budget_forecast": 1000,
        "actual_spend": round(1000 * (1 + variance_pct), 2),
        "variance": round(1000 * variance_pct, 2),
        "variance_pct": variance_pct,
        "seats_active": round(seats * utilization),
        "utilization_rate": utilization,
    }]
    return {
        "contract_id": f"T{vendor[:3].upper()}",
        "vendor": vendor, "product": "Platform",
        "category": "SaaS", "department": "Eng", "owner": "alice@co.com",
        "renewal_date": renewal, "auto_renew": auto, "notice_days": 30,
        "annual_value": annual, "seats_purchased": seats,
        "seat_cost_monthly": seat_cost, "contract_type": "annual",
        "monthly": monthly,
    }


def test_renewal_alert_fired():
    alerter = Alerter([_contract("Salesforce", days_out=5)], REF)
    alerts = alerter.evaluate()
    assert any(a.alert_type == "RENEWAL" for a in alerts)


def test_renewal_alert_severity_critical():
    alerter = Alerter([_contract("Salesforce", days_out=3)], REF)
    alerts = alerter.evaluate()
    renewal_alerts = [a for a in alerts if a.alert_type == "RENEWAL"]
    assert renewal_alerts[0].severity == "CRITICAL"


def test_spend_alert_fired():
    alerter = Alerter([_contract("Datadog", days_out=200, variance_pct=0.25)], REF)
    alerts = alerter.evaluate()
    assert any(a.alert_type == "SPEND_VARIANCE" for a in alerts)


def test_utilization_alert_fired():
    alerter = Alerter([_contract("Slack", days_out=200, utilization=0.35)], REF)
    alerts = alerter.evaluate()
    assert any(a.alert_type == "UTILIZATION" for a in alerts)


def test_no_alert_healthy_contract():
    alerter = Alerter([_contract("GitHub", days_out=180, variance_pct=0.01, utilization=0.95)], REF)
    alerts = alerter.evaluate()
    assert len(alerts) == 0


def test_alerts_sorted_by_severity():
    contracts = [
        _contract("A", days_out=80, variance_pct=0.06),  # LOW
        _contract("B", days_out=3),                       # CRITICAL
        _contract("C", days_out=200, utilization=0.25),   # CRITICAL util
    ]
    alerter = Alerter(contracts, REF)
    alerts = alerter.evaluate()
    order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    severities = [order[a.severity] for a in alerts]
    assert severities == sorted(severities)


def test_auto_renew_risk_flagged():
    alerter = Alerter([_contract("Okta", days_out=10, auto=True)], REF)
    alerts = alerter.evaluate()
    renewal = [a for a in alerts if a.alert_type == "RENEWAL"]
    assert renewal[0].auto_renew_risk is True


def test_summary_counts():
    contracts = [
        _contract("A", days_out=3),       # CRITICAL renewal
        _contract("B", days_out=200, variance_pct=0.35),  # CRITICAL spend
        _contract("C", days_out=20),      # HIGH renewal
    ]
    alerter = Alerter(contracts, REF)
    s = alerter.summary()
    assert s["critical"] == 2
    assert s["high"] == 1
    assert s["total"] == 3


def test_real_data():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from data_loader import DataLoader
    data_path = os.path.join(os.path.dirname(__file__), "../../data/software_contracts.xlsx")
    loader = DataLoader(data_path)
    contracts = loader.load()
    alerter = Alerter(contracts, REF)
    s = alerter.summary()
    assert s["total"] > 0, "Real data should produce alerts"
    assert s["critical"] >= 3, f"Expected ≥3 CRITICAL alerts, got {s['critical']}"


if __name__ == "__main__":
    tests = [test_renewal_alert_fired, test_renewal_alert_severity_critical,
             test_spend_alert_fired, test_utilization_alert_fired,
             test_no_alert_healthy_contract, test_alerts_sorted_by_severity,
             test_auto_renew_risk_flagged, test_summary_counts, test_real_data]
    passed = 0
    for t in tests:
        try:
            t(); print(f"  ✓ {t.__name__}"); passed += 1
        except AssertionError as e:
            print(f"  ✗ {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed")
