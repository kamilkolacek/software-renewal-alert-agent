"""License utilization analysis — paid seats vs active seats."""
from typing import Dict, Any, List, Optional


def _safe_div(num: float, denom: float, fallback: float = 0.0) -> float:
    return num / denom if denom != 0 else fallback


class UtilizationTracker:

    def utilization_rate(self, contract: Dict[str, Any]) -> Optional[float]:
        monthly = contract.get("monthly", [])
        if not monthly:
            return None
        row = monthly[-1]
        seats_purchased = contract.get("seats_purchased", 0) or 0
        seats_active = row.get("seats_active", 0) or 0
        if seats_purchased <= 0:
            return None
        return _safe_div(seats_active, seats_purchased)

    def utilization_severity(self, contract: Dict[str, Any]) -> Optional[str]:
        rate = self.utilization_rate(contract)
        if rate is None:
            return None
        if rate < 0.30:
            return "CRITICAL"
        if rate < 0.50:
            return "HIGH"
        if rate < 0.70:
            return "MEDIUM"
        if rate < 0.80:
            return "LOW"
        return None

    def wasted_seats(self, contract: Dict[str, Any]) -> int:
        monthly = contract.get("monthly", [])
        if not monthly:
            return 0
        row = monthly[-1]
        purchased = contract.get("seats_purchased", 0) or 0
        active = row.get("seats_active", 0) or 0
        return max(0, purchased - active)

    def monthly_waste_cost(self, contract: Dict[str, Any]) -> float:
        wasted = self.wasted_seats(contract)
        seat_cost = contract.get("seat_cost_monthly", 0) or 0
        return wasted * seat_cost

    def annual_waste_cost(self, contract: Dict[str, Any]) -> float:
        return self.monthly_waste_cost(contract) * 12

    def enrich(self, contract: Dict[str, Any]) -> Dict[str, Any]:
        contract = dict(contract)
        contract["current_utilization_rate"] = self.utilization_rate(contract)
        contract["utilization_severity"] = self.utilization_severity(contract)
        contract["wasted_seats"] = self.wasted_seats(contract)
        contract["monthly_waste_cost"] = self.monthly_waste_cost(contract)
        contract["annual_waste_cost"] = self.annual_waste_cost(contract)
        return contract

    def underutilized(self, contracts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
        enriched = [self.enrich(c) for c in contracts]
        flagged = [c for c in enriched if c.get("utilization_severity")]
        return sorted(flagged, key=lambda c: severity_order.get(c["utilization_severity"], 99))

    def total_annual_waste(self, contracts: List[Dict[str, Any]]) -> float:
        return sum(self.annual_waste_cost(c) for c in contracts)
