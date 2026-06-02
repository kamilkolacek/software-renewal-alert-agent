.PHONY: all data validate outputs test dashboard deck serve clean

PYTHON := python3
AGENT  := agent

all: data validate outputs test

data:
	$(PYTHON) data/synthetic_contracts.py

validate:
	$(PYTHON) $(AGENT)/schema.py data/software_contracts.xlsx

outputs:
	$(PYTHON) $(AGENT)/report_generator.py

test:
	@echo "Running all tests..."
	@$(PYTHON) $(AGENT)/tests/test_data_loader.py
	@$(PYTHON) $(AGENT)/tests/test_renewal_checker.py
	@$(PYTHON) $(AGENT)/tests/test_spend_analyzer.py
	@$(PYTHON) $(AGENT)/tests/test_utilization_tracker.py
	@$(PYTHON) $(AGENT)/tests/test_alerter.py
	@$(PYTHON) $(AGENT)/tests/test_reporter.py
	@$(PYTHON) $(AGENT)/tests/test_forecaster.py
	@echo "All test suites complete."

dashboard:
	open dashboard/index.html

deck:
	open docs/executive_deck.html

serve:
	$(PYTHON) -m http.server 8080

alerts:
	$(PYTHON) -c "\
import sys; sys.path.insert(0, '$(AGENT)'); \
from data_loader import DataLoader; \
from alerter import Alerter; \
contracts = DataLoader('data/software_contracts.xlsx').load(); \
alerts = Alerter(contracts).evaluate(); \
[print(f'[{a.severity}] {a.vendor} — {a.message}') for a in alerts[:10]]"

clean:
	find . -name '__pycache__' -exec rm -rf {} + 2>/dev/null; \
	find . -name '*.pyc' -delete 2>/dev/null; \
	find . -name '*.pyo' -delete 2>/dev/null; true
