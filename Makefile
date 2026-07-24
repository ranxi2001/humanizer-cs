PYTHON ?= python3
CODEX_HOME ?= $(HOME)/.codex
SKILL_VALIDATOR ?= $(CODEX_HOME)/skills/.system/skill-creator/scripts/quick_validate.py

.PHONY: test validate validate-skill check

test:
	$(PYTHON) -m unittest discover -s tests -v

validate:
	$(PYTHON) scripts/validate.py

validate-skill:
	$(PYTHON) $(SKILL_VALIDATOR) skills/humanizer-cs

check: test validate
