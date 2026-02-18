.PHONY: install demo run validate inspect history serve test clean

install:
	pip install -e ".[dev]" --break-system-packages

demo: install
	python generate_demo_data.py
	cd pipelines && duckpipe run ecommerce_analytics.yaml

run:
	cd pipelines && duckpipe run ecommerce_analytics.yaml

run-full-refresh:
	cd pipelines && duckpipe run ecommerce_analytics.yaml --full-refresh

validate:
	cd pipelines && duckpipe validate ecommerce_analytics.yaml

inspect:
	cd pipelines && duckpipe inspect ecommerce_analytics.yaml

history:
	cd pipelines && duckpipe history ecommerce_analytics.yaml

dry-run:
	cd pipelines && duckpipe run ecommerce_analytics.yaml --dry-run

serve:
	DUCKPIPE_PIPELINE_DIR=./pipelines uvicorn duckpipe.api:app --reload --port 8000

test:
	pytest tests/ -v

clean:
	rm -f pipelines/*.duckdb
	rm -f data/*.csv
