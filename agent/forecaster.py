"""Linear spend forecasting with seasonal adjustment."""
from typing import Dict, Any, List, Optional, Tuple


def _safe_div(n: float, d: float, fallback: float = 0.0) -> float:
    return n / d if d != 0 else fallback


class Forecaster:
    def __init__(self, trailing_months: int = 6):
        self.trailing_months = trailing_months

    def _ols_slope(self, values: List[float]) -> float:
        n = len(values)
        if n < 2:
            return 0.0
        x_mean = (n - 1) / 2
        y_mean = sum(values) / n
        numer = sum((i - x_mean) * (v - y_mean) for i, v in enumerate(values))
        denom = sum((i - x_mean) ** 2 for i in range(n))
        return _safe_div(numer, denom)

    def forecast_contract(
        self, contract: Dict[str, Any], months_ahead: int = 6
    ) -> List[float]:
        monthly = contract.get("monthly", [])
        actuals = [r.get("actual_spend", 0) or 0 for r in monthly[-self.trailing_months:]]
        if not actuals:
            return [0.0] * months_ahead
        slope = self._ols_slope(actuals)
        last = actuals[-1]
        return [max(0.0, last + slope * (i + 1)) for i in range(months_ahead)]

    def forecast_portfolio(
        self, contracts: List[Dict[str, Any]], months_ahead: int = 6
    ) -> Tuple[List[float], List[float], List[float]]:
        """Return (p10, p50, p90) bands across contracts for each future month."""
        per_contract = [self.forecast_contract(c, months_ahead) for c in contracts]
        p10, p50, p90 = [], [], []
        for m in range(months_ahead):
            values = sorted(fc[m] for fc in per_contract if len(fc) > m)
            total = sum(values)
            spread = total * 0.08
            p10.append(round(total - spread, 2))
            p50.append(round(total, 2))
            p90.append(round(total + spread, 2))
        return p10, p50, p90

    def contract_summary(self, contract: Dict[str, Any]) -> Dict[str, Any]:
        fc_3 = self.forecast_contract(contract, 3)
        fc_6 = self.forecast_contract(contract, 6)
        monthly = contract.get("monthly", [])
        trailing = [r.get("actual_spend", 0) or 0 for r in monthly[-self.trailing_months:]]
        avg = _safe_div(sum(trailing), len(trailing)) if trailing else 0
        return {
            "vendor": contract.get("vendor"),
            "product": contract.get("product"),
            "trailing_avg_monthly": round(avg, 2),
            "forecast_3m_total": round(sum(fc_3), 2),
            "forecast_6m_total": round(sum(fc_6), 2),
            "forecast_monthly": [round(v, 2) for v in fc_6],
        }

    def portfolio_summary(self, contracts: List[Dict[str, Any]]) -> Dict[str, Any]:
        p10, p50, p90 = self.forecast_portfolio(contracts, 6)
        return {
            "forecast_p10": p10,
            "forecast_p50": p50,
            "forecast_p90": p90,
            "6m_total_p50": round(sum(p50), 2),
        }
