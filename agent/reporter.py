"""Plain-English narrative generation for alerts and monthly summaries."""
from typing import List, Dict, Any, Optional
from datetime import date

from data_loader import parse_flag


def renewal_narrative(contract: Dict[str, Any], days: Optional[int] = None) -> str:
    vendor = contract.get("vendor", "Unknown")
    product = contract.get("product", "")
    value = contract.get("annual_value", 0) or 0
    auto = parse_flag(contract.get("auto_renew", False))
    notice = contract.get("notice_days", 30)
    d = days if days is not None else contract.get("days_to_renewal")

    if d is None:
        return f"{vendor} {product}: renewal date unknown."

    urgency = "immediately" if d <= 7 else f"within {d} days"
    auto_note = (
        f" Note: contract auto-renews — you must cancel at least {notice} days before renewal."
        if auto else ""
    )
    return (
        f"{vendor} {product} (${value:,.0f}/yr) is up for renewal {urgency}.{auto_note} "
        f"Review contract terms and confirm whether to renew, renegotiate, or cancel."
    )


def spend_narrative(contract: Dict[str, Any], variance_pct: Optional[float] = None) -> str:
    vendor = contract.get("vendor", "Unknown")
    product = contract.get("product", "")
    pct = variance_pct if variance_pct is not None else contract.get("latest_variance_pct", 0)
    trend = contract.get("spend_trend", "flat")
    ytd = contract.get("ytd_variance", 0) or 0

    direction = "over" if (pct or 0) > 0 else "under"
    pct_str = f"{abs((pct or 0) * 100):.1f}%"
    ytd_str = f"${abs(ytd):,.0f} {'over' if ytd > 0 else 'under'} budget YTD"
    trend_str = {"up": "and trending higher", "down": "but trending down", "flat": "and flat"}.get(trend, "")

    return (
        f"{vendor} {product} is running {pct_str} {direction} its monthly budget {trend_str}. "
        f"Total position: {ytd_str}. Review usage levels and consider a contract renegotiation if trend continues."
    )


def utilization_narrative(contract: Dict[str, Any]) -> str:
    vendor = contract.get("vendor", "Unknown")
    product = contract.get("product", "")
    rate = contract.get("current_utilization_rate") or 0
    wasted = contract.get("wasted_seats", 0) or 0
    annual_waste = contract.get("annual_waste_cost", 0) or 0

    rate_str = f"{rate * 100:.0f}%"
    return (
        f"{vendor} {product} has {rate_str} license utilization — {wasted} paid seat(s) unused. "
        f"Estimated annual waste: ${annual_waste:,.0f}. "
        f"Consider downsizing the license tier or reclaiming unused seats before next renewal."
    )


def monthly_summary(contracts: List[Dict[str, Any]], ref_date: Optional[date] = None) -> Dict[str, Any]:
    if not contracts:
        return {}

    ref = ref_date or date(2026, 6, 1)
    total_annual = sum(c.get("annual_value", 0) or 0 for c in contracts)
    total_monthly_forecast = sum(
        (c.get("monthly", [{}])[-1].get("budget_forecast", 0) or 0)
        for c in contracts if c.get("monthly")
    )
    total_monthly_actual = sum(
        (c.get("monthly", [{}])[-1].get("actual_spend", 0) or 0)
        for c in contracts if c.get("monthly")
    )
    total_variance = total_monthly_actual - total_monthly_forecast

    renewals_30 = sum(1 for c in contracts if 0 <= (c.get("days_to_renewal") or 999) <= 30)
    renewals_90 = sum(1 for c in contracts if 0 <= (c.get("days_to_renewal") or 999) <= 90)

    avg_utilization = 0.0
    util_count = 0
    for c in contracts:
        rate = c.get("current_utilization_rate")
        if rate is not None:
            avg_utilization += rate
            util_count += 1
    if util_count:
        avg_utilization /= util_count

    return {
        "month": ref.strftime("%Y-%m"),
        "total_vendors": len(contracts),
        "total_annual_spend": total_annual,
        "monthly_forecast": total_monthly_forecast,
        "monthly_actual": total_monthly_actual,
        "monthly_variance": total_variance,
        "renewals_in_30_days": renewals_30,
        "renewals_in_90_days": renewals_90,
        "avg_utilization_rate": avg_utilization,
        "narrative": _portfolio_narrative(
            total_annual, total_variance, renewals_30, avg_utilization
        ),
    }


def _portfolio_narrative(
    total_annual: float,
    variance: float,
    renewals_30: int,
    avg_util: float,
) -> str:
    spend_status = (
        f"${abs(variance):,.0f} {'over' if variance > 0 else 'under'} budget this month"
    )
    renewal_note = (
        f"{renewals_30} contract{'s' if renewals_30 != 1 else ''} renewing within 30 days"
        if renewals_30 else "no contracts renewing in the next 30 days"
    )
    util_note = f"Portfolio-wide license utilization is at {avg_util * 100:.0f}%."

    return (
        f"Your SaaS portfolio totals ${total_annual:,.0f}/yr. "
        f"This month you are {spend_status}. "
        f"There are {renewal_note}. "
        f"{util_note}"
    )
