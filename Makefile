.PHONY: setup test demo-data services backend frontend
setup:
	pip install -r services/requirements-dev.txt
	cd backend && npm ci
	cd frontend && npm ci
test:
	cd services && python3 -m pytest -q && ruff check . ../eval
	cd backend && npm test
	python3 eval/evaluate.py
demo-data:
	rm -f out/store.json
	cd services && python3 -m zelentrace.pipeline ../data/synthetic -o ../out/package.json
services:
	cd services && uvicorn zelentrace.api:app --host 127.0.0.1 --port 8001
backend:
	cd backend && DEV_AUTH=1 npm start
frontend:
	cd frontend && npm run dev
