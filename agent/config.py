"""Centralized configuration for the Software Renewal Alert Agent."""
import os
from dataclasses import dataclass, field
from typing import List


@dataclass
class AlertThresholds:
    renewal_critical_days: int = 7
    renewal_high_days: int = 30
    renewal_medium_days: int = 60
    renewal_low_days: int = 90

    spend_critical_pct: float = 0.30
    spend_high_pct: float = 0.20
    spend_medium_pct: float = 0.10
    spend_low_pct: float = 0.05

    utilization_critical_pct: float = 0.30
    utilization_high_pct: float = 0.50
    utilization_medium_pct: float = 0.70
    utilization_low_pct: float = 0.80


@dataclass
class AgentConfig:
    data_path: str = "data/software_contracts.xlsx"
    output_dir: str = "outputs"
    log_dir: str = "logs"
    log_level: str = "INFO"
    reference_date: str = "2026-06-01"
    forecast_months: int = 6
    trailing_months: int = 6
    thresholds: AlertThresholds = field(default_factory=AlertThresholds)

    @classmethod
    def from_env(cls) -> "AgentConfig":
        cfg = cls()
        cfg.data_path = os.getenv("RENEWAL_DATA_PATH", cfg.data_path)
        cfg.output_dir = os.getenv("RENEWAL_OUTPUT_DIR", cfg.output_dir)
        cfg.log_dir = os.getenv("RENEWAL_LOG_DIR", cfg.log_dir)
        cfg.log_level = os.getenv("LOG_LEVEL", cfg.log_level)
        cfg.reference_date = os.getenv("RENEWAL_REF_DATE", cfg.reference_date)
        cfg.forecast_months = int(os.getenv("RENEWAL_FORECAST_MONTHS", cfg.forecast_months))
        return cfg

    def validate(self) -> List[str]:
        errors = []
        if not os.path.exists(self.data_path):
            errors.append(f"data_path not found: {self.data_path}")
        if self.forecast_months < 1 or self.forecast_months > 24:
            errors.append(f"forecast_months must be 1–24, got {self.forecast_months}")
        if self.trailing_months < 3:
            errors.append(f"trailing_months must be ≥3, got {self.trailing_months}")
        return errors
