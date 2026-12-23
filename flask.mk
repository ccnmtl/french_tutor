# Flask counterpart of ccnmtl/makefiles django.mk (VERSION 1.10.0): same
# targets and pins, without manage.py.

VE ?= ./ve
REQUIREMENTS ?= requirements.txt
SYS_PYTHON ?= python3
PY_SENTINAL ?= $(VE)/sentinal
WHEEL_VERSION ?= 0.48.0
PIP_VERSION ?= 26.3
SETUPTOOLS_VERSION ?= 84.2.1
MAX_COMPLEXITY ?= 10
INTERFACE ?= localhost
RUNSERVER_PORT ?= 8000
PY_DIRS ?= $(APP)
BANDIT ?= $(VE)/bin/bandit
FLAKE8 ?= $(VE)/bin/flake8
PIP ?= $(VE)/bin/pip
PYTHON ?= $(VE)/bin/python
FLASK ?= $(VE)/bin/flask

jenkins: flake8 test bandit

$(PY_SENTINAL): $(REQUIREMENTS)
	rm -rf $(VE)
	$(SYS_PYTHON) -m venv $(VE)
	$(PIP) install pip==$(PIP_VERSION)
	$(PIP) install setuptools==$(SETUPTOOLS_VERSION)
	$(PIP) install wheel==$(WHEEL_VERSION)
	$(PIP) install --no-deps --requirement $(REQUIREMENTS)
	touch $@

test: $(PY_SENTINAL)
	$(PYTHON) -m unittest discover -s $(PY_DIRS) -t .

bandit: $(PY_SENTINAL)
	$(BANDIT) --ini ./.bandit -r $(PY_DIRS)

flake8: $(PY_SENTINAL)
	$(FLAKE8) $(PY_DIRS) --max-complexity=$(MAX_COMPLEXITY) --extend-ignore=$(FLAKE8_IGNORE)

migrate: $(PY_SENTINAL)
	$(PYTHON) -m french_tutor.migrate

runserver: $(PY_SENTINAL)
	$(FLASK) --app $(APP) run --debug --host $(INTERFACE) --port $(RUNSERVER_PORT)

docker:
	docker compose up --build

docker-shell:
	docker compose run --rm web bash

clean:
	rm -rf $(VE)
	find . -name '*.pyc' -delete

.PHONY: jenkins test bandit flake8 migrate runserver docker docker-shell clean
