PYTHON ?= python3
CODEX_HOME ?= $(HOME)/.codex
SKILL_VALIDATOR ?= $(CODEX_HOME)/skills/.system/skill-creator/scripts/quick_validate.py

.PHONY: test manifest validate validate-skill evaluate-model corpus check

test:
	$(PYTHON) -m unittest discover -s tests -v

manifest:
	$(PYTHON) scripts/build_runtime_manifest.py

validate:
	$(PYTHON) scripts/validate.py

validate-skill:
	$(PYTHON) $(SKILL_VALIDATOR) skills/humanizer-cs

evaluate-model:
	test -n "$(MODEL_OUTPUTS)" || (echo "set MODEL_OUTPUTS=/path/to/recorded-outputs.json" >&2; exit 2)
	$(PYTHON) scripts/evaluate_model.py --outputs "$(MODEL_OUTPUTS)"

corpus:
	$(PYTHON) scripts/build_corpus.py

check: test validate
