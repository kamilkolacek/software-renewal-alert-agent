"""Renewal window detection and auto-renew risk assessment."""
from datetime import date
from typing import Dict, Any, Optional

from data_loader import parse_flag


WINDOWS = {
    "CRITICAL": 7,
    "HIGH": 30,
    "MEDIUM": 60,
    "LOW": 90,
}


class RenewalChecker:
    def __init__(self, reference_date: Optional[date] = None):
        self.ref_date = reference_date or date(2026, 6, 1)

    def days_to_renewal(self, contract: Dict[str, Any]) -> Optional[int]:
        renewal = contract.get("renewal_date")
        if not renewal:
            return None
        if isinstance(renewal, str):
            from datetime import datetime
            renewal = datetime.strptime(renewal, "%Y-%m-%d").date()
        return (renewal - self.ref_date).days

    def renewal_severity(self, contract: Dict[str, Any]) -> Optional[str]:
        days = self.days_to_renewal(contract)
        if days is None or days < 0:
            return None
        for severity, threshold in WINDOWS.items():
            if days <= threshold:
                return severity
        return None

    def is_in_window(self, contract: Dict[str, Any], days: int = 90) -> bool:
        d = self.days_to_renewal(contract)
        return d is not None and 0 <= d <= days

    def auto_renew_risk(self, contract: Dict[str, Any]) -> bool:
        """True if auto-renew is active and renewal is within notice period."""
        if not parse_flag(contract.get("auto_renew")):
            return False
        days = self.days_to_renewal(contract)
        notice = contract.get("notice_days", 30)
        return days is not None and 0 <= days <= notice

    def enrich(self, contract: Dict[str, Any]) -> Dict[str, Any]:
        """Add days_to_renewal, renewal_severity, auto_renew_risk to contract dict."""
        contract = dict(contract)
        contract["days_to_renewal"] = self.days_to_renewal(contract)
        contract["renewal_severity"] = self.renewal_severity(contract)
        contract["auto_renew_risk"] = self.auto_renew_risk(contract)
        return contract

    def upcoming(self, contracts: list, days: int = 90) -> list:
        """Return contracts with renewals within the given window, sorted by urgency."""
        enriched = [self.enrich(c) for c in contracts if self.is_in_window(c, days)]
        return sorted(enriched, key=lambda c: c.get("days_to_renewal") or 999)
