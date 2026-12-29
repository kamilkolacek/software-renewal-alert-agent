"""Loads software contract and monthly spend data from Excel."""
import os
from datetime import date
from typing import List, Dict, Any


_TRUE_FLAGS = {"yes", "y", "true", "t", "1", "on"}
_FALSE_FLAGS = {"no", "n", "false", "f", "0", "off", ""}


def parse_flag(value: Any) -> bool:
    """Read a Yes/No flag from the register as a real bool.

    The workbook stores flags such as ``auto_renew`` as the text "Yes" or "No".
    Any non-empty string is truthy in Python, so ``if contract["auto_renew"]``
    treated "No" as yes. This accepts bools, numbers, None and the common text
    forms ("Yes"/"No", "Y"/"N", "True"/"False", "1"/"0", any case or padding)
    and raises ValueError on anything else, so bad data is caught, not guessed.
    """
    if value is None:
        return False
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        text = value.strip().lower()
        if text in _TRUE_FLAGS:
            return True
        if text in _FALSE_FLAGS:
            return False
    raise ValueError(f"Unrecognised yes/no value: {value!r}")


class DataLoader:
    def __init__(self, path: str = "data/software_contracts.xlsx"):
        self.path = path
        self._contracts: List[Dict[str, Any]] = []
        self._monthly: List[Dict[str, Any]] = []

    def load(self) -> List[Dict[str, Any]]:
        """Load and merge contract + monthly data. Returns enriched contract records."""
        import openpyxl
        wb = openpyxl.load_workbook(self.path, data_only=True)

        self._contracts = self._load_sheet(wb["Contracts"])
        self._monthly = self._load_sheet(wb["Monthly_Spend"])

        # Normalize date fields
        for c in self._contracts:
            for field in ("contract_start", "contract_end", "renewal_date"):
                if isinstance(c.get(field), str):
                    from datetime import datetime
                    c[field] = datetime.strptime(c[field], "%Y-%m-%d").date()
            if "auto_renew" in c:
                c["auto_renew"] = parse_flag(c["auto_renew"])

        # Build monthly index keyed by contract_id
        monthly_index: Dict[str, List[Dict]] = {}
        for row in self._monthly:
            cid = row["contract_id"]
            monthly_index.setdefault(cid, []).append(row)

        # Attach monthly history to each contract
        for c in self._contracts:
            c["monthly"] = sorted(
                monthly_index.get(c["contract_id"], []),
                key=lambda r: (r["year"], r["month"])
            )

        return self._contracts

    def _load_sheet(self, ws) -> List[Dict[str, Any]]:
        headers = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
        rows = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if all(v is None for v in row):
                continue
            record = dict(zip(headers, row))
            rows.append(record)
        return rows

    @property
    def contracts(self) -> List[Dict[str, Any]]:
        if not self._contracts:
            self.load()
        return self._contracts

    @property
    def monthly(self) -> List[Dict[str, Any]]:
        if not self._monthly:
            self.load()
        return self._monthly
