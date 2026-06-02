"""Monthly spend variance analysis: actuals vs forecast."""
from typing import Dict, Any, List, Optional


def _safe_div(num: float, denom: float, fallback: float = 0.0) -> float:
    return num / denom if denom != 0 else fallback


class SpendAnalyzer:
    def __init__(self, trailing_months: int = 6):
        self.trailing_months = trailing_months

    def latest_month(self, contract: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        monthly = contract.get("monthly", [])
        return monthly[-1] if monthly else None

    def variance_pct(self, contract: Dict[str, Any]) -> Optional[float]:
        row = self.latest_month(contract)
        if not row:
            return None
        forecast = row.get("budget_forecast", 0) or 0
        actual = row.get("actual_spend", 0) or 0
        return _safe_div(actual - forecast, forecast)

    def variance_severity(self, contract: Dict[str, Any]) -> Optional[str]:
        pct = self.variance_pct(contract)
        if pct is None:
            return None
        if pct > 0.30:
            return "CRITICAL"
        if pct > 0.20:
            return "HIGH"
        if pct > 0.10:
            return "MEDIUM"
        if pct > 0.05:
            return "LOW"
        return None

    def ytd_variance(self, contract: Dict[str, Any]) -> float:
        """Total cumulative variance across all months."""
        monthly = contract.get("monthly", [])
        total_forecast = sum(r.get("budget_forecast", 0) or 0 for r in monthly)
        total_actual = sum(r.get("actual_spend", 0) or 0 for r in monthly)
        return total_actual - total_forecast

    def trailing_avg_actual(self, contract: Dict[str, Any]) -> float:
        monthly = contract.get("monthly", [])
        recent = monthly[-self.trailing_months:]
        values = [r.get("actual_spend", 0) or 0 for r in recent]
        return _safe_div(sum(values), len(values)) if values else 0.0

    def trend_direction(self, contract: Dict[str, Any]) -> str:
        """'up', 'down', or 'flat' based on trailing months."""
        monthly = contract.get("monthly", [])
        if len(monthly) < 3:
            return "flat"
        recent = [r.get("actual_spend", 0) or 0 for r in monthly[-3:]]
        delta = recent[-1] - recent[0]
        threshold = abs(recent[0]) * 0.05
        if delta > threshold:
            return "up"
        if delta < -threshold:
            return "down"
        return "flat"

    def enrich(self, contract: Dict[str, Any]) -> Dict[str, Any]:
        contract = dict(contract)
        contract["latest_variance_pct"] = self.variance_pct(contract)
        contract["variance_severity"] = self.variance_severity(contract)
        contract["ytd_variance"] = self.ytd_variance(contract)
        contract["trailing_avg_actual"] = self.trailing_avg_actual(contract)
        contract["spend_trend"] = self.trend_direction(contract)
        return contract

    def overspend(self, contracts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Return contracts with spend variance alerts, sorted by severity."""
        severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
        enriched = [self.enrich(c) for c in contracts]
        flagged = [c for c in enriched if c.get("variance_severity")]
        return sorted(flagged, key=lambda c: severity_order.get(c["variance_severity"], 99))
