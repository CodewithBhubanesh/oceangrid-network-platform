.PHONY: up check failover test demo status restore down

up:
	python3 lab/og.py up

check:
	python3 lab/check.py

failover:
	python3 lab/incident.py

test:
	python3 -m unittest discover -s lab -p 'test_*.py'

demo:
	bash lab/demo.sh

status restore down:
	python3 lab/og.py $@
