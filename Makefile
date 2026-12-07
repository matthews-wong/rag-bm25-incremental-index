.PHONY: test check validate

test:
	python3 -m unittest discover -s tests -t . -q

check:
	PYTHONPATH=. python3 scripts/check.py

validate: test check
