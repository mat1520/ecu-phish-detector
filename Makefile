.PHONY: install train test lint run-api run-dashboard

install:
	pip install -e ".[api,dashboard,dev]"

train:
	python scripts/train.py

test:
	pytest -v

lint:
	ruff check .

run-api:
	uvicorn api.main:app --reload

run-dashboard:
	streamlit run dashboard/app.py
