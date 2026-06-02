"""Loads software contract and monthly spend data from Excel."""
import os
from datetime import date
from typing import List, Dict, Any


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
