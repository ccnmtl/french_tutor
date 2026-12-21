VE ?= ./ve
REQUIREMENTS ?= requirements.txt
SYS_PYTHON ?= python3
PY_SENTINAL ?= $(VE)/sentinal
PIP ?= $(VE)/bin/pip
PYTHON ?= $(VE)/bin/python
FLAKE8 ?= $(VE)/bin/flake8

FLAKE8_VERSION ?= 7.5.0

APP_PORT ?= 8000

$(PY_SENTINAL): $(REQUIREMENTS)
	rm -rf $(VE)
	$(SYS_PYTHON) -m venv $(VE)
	$(PIP) install --upgrade pip
	$(PIP) install --requirement $(REQUIREMENTS)
	$(PIP) install flake8==$(FLAKE8_VERSION)
	touch $@

runserver: $(PY_SENTINAL)
	$(VE)/bin/flask --app app run --debug --port $(APP_PORT)

flake8: $(PY_SENTINAL)
	$(FLAKE8)

docker:
	docker compose up --build

clean:
	rm -rf $(VE)
	find . -name '*.pyc' -delete

.PHONY: runserver flake8 docker clean
