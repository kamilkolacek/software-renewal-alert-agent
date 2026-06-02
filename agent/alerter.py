"""Unified alert engine — aggregates renewal, spend, and utilization signals."""
from dataclasses import dataclass, field
from datetime import date
from typing import List, Dict, Any, Optional

from renewal_checker import RenewalChecker
from spend_analyzer import SpendAnalyzer
from utilization_tracker import UtilizationTracker


SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}


@dataclass
class FiredAlert:
    alert_id: str
    contract_id: str
    vendor: str
    product: str
    severity: str
    alert_type: str
    message: str
    days_to_renewal: Optional[int] = None
    annual_value: float = 0.0
    variance_pct: Optional[float] = None
    utilization_rate: Optional[float] = None
    auto_renew_risk: bool = False
    annual_waste: float = 0.0
    department: str = ""
    owner: str = ""


class Alerter:
    def __init__(
        self,
        contracts: List[Dict[str, Any]],
        reference_date: Optional[date] = None,
    ):
        self.contracts = contracts
        self.ref_date = reference_date or date(2026, 6, 1)
        self._renewal = RenewalChecker(self.ref_date)
        self._spend = SpendAnalyzer()
        self._util = UtilizationTracker()
        self._counter = 0

    def _next_id(self, prefix: str) -> str:
        self._counter += 1
        return f"{prefix}{self._counter:04d}"

    def _renewal_alerts(self) -> List[FiredAlert]:
        alerts = []
        for c in self.contracts:
            severity = self._renewal.renewal_severity(c)
            if not severity:
                continue
            days = self._renewal.days_to_renewal(c)
            auto_risk = self._renewal.auto_renew_risk(c)
            msg = self._renewal_message(c, days, auto_risk)
            alerts.append(FiredAlert(
                alert_id=self._next_id("R"),
                contract_id=c["contract_id"],
                vendor=c["vendor"],
                product=c["product"],
                severity=severity,
                alert_type="RENEWAL",
                message=msg,
                days_to_renewal=days,
                annual_value=c.get("annual_value", 0) or 0,
                auto_renew_risk=auto_risk,
                department=c.get("department", ""),
                owner=c.get("owner", ""),
            ))
        return alerts

    def _spend_alerts(self) -> List[FiredAlert]:
        alerts = []
        for c in self.contracts:
            severity = self._spend.variance_severity(c)
            if not severity:
                continue
            pct = self._spend.variance_pct(c)
            msg = self._spend_message(c, pct)
            alerts.append(FiredAlert(
                alert_id=self._next_id("S"),
                contract_id=c["contract_id"],
                vendor=c["vendor"],
                product=c["product"],
                severity=severity,
                alert_type="SPEND_VARIANCE",
                message=msg,
                annual_value=c.get("annual_value", 0) or 0,
                variance_pct=pct,
                department=c.get("department", ""),
                owner=c.get("owner", ""),
            ))
        return alerts

    def _utilization_alerts(self) -> List[FiredAlert]:
        alerts = []
        for c in self.contracts:
            severity = self._util.utilization_severity(c)
            if not severity:
                continue
            rate = self._util.utilization_rate(c)
            waste = self._util.annual_waste_cost(c)
            msg = self._util_message(c, rate, waste)
            alerts.append(FiredAlert(
                alert_id=self._next_id("U"),
                contract_id=c["contract_id"],
                vendor=c["vendor"],
                product=c["product"],
                severity=severity,
                alert_type="UTILIZATION",
                message=msg,
                annual_value=c.get("annual_value", 0) or 0,
                utilization_rate=rate,
                annual_waste=waste,
                department=c.get("department", ""),
                owner=c.get("owner", ""),
            ))
        return alerts

    def evaluate(self) -> List[FiredAlert]:
        all_alerts = self._renewal_alerts() + self._spend_alerts() + self._utilization_alerts()
        return sorted(all_alerts, key=lambda a: SEVERITY_ORDER.get(a.severity, 99))

    def summary(self) -> Dict[str, Any]:
        alerts = self.evaluate()
        by_severity = {}
        for a in alerts:
            by_severity.setdefault(a.severity, []).append(a)
        return {
            "total": len(alerts),
            "critical": len(by_severity.get("CRITICAL", [])),
            "high": len(by_severity.get("HIGH", [])),
            "medium": len(by_severity.get("MEDIUM", [])),
            "low": len(by_severity.get("LOW", [])),
            "alerts": alerts,
        }

    # --- Message templates ---

    @staticmethod
    def _renewal_message(c: Dict, days: Optional[int], auto_risk: bool) -> str:
        vendor = c["vendor"]
        product = c["product"]
        value = c.get("annual_value", 0) or 0
        auto_note = " ⚠ AUTO-RENEW LOCKED" if auto_risk else ""
        if days is not None and days <= 0:
            return f"{vendor} {product} has already renewed (${value:,.0f}/yr){auto_note}"
        return f"{vendor} {product} renews in {days} day{'s' if days != 1 else ''} (${value:,.0f}/yr){auto_note}"

    @staticmethod
    def _spend_message(c: Dict, pct: Optional[float]) -> str:
        vendor = c["vendor"]
        product = c["product"]
        direction = "over" if (pct or 0) > 0 else "under"
        pct_str = f"{abs((pct or 0) * 100):.1f}%"
        return f"{vendor} {product} is {pct_str} {direction} budget this month"

    @staticmethod
    def _util_message(c: Dict, rate: Optional[float], waste: float) -> str:
        vendor = c["vendor"]
        product = c["product"]
        rate_str = f"{(rate or 0) * 100:.0f}%"
        return f"{vendor} {product} utilization at {rate_str} — ${waste:,.0f}/yr in unused seats"
