# 🦆 duckpipe

**Local-first data pipeline engine powered by DuckDB.**

Orchestration + incremental processing + data quality — all configured in YAML, all running on a single DuckDB file.

```
pip install duckpipe
duckpipe init my_pipeline
duckpipe run my_pipeline.yaml
```

---

## Why duckpipe?

DuckDB is an incredible analytical engine. But building production data pipelines around it means duct-taping together orchestrators, quality frameworks, incremental logic, and monitoring tools. **duckpipe** gives you all of that in a single lightweight package:

| What you need | Before duckpipe | With duckpipe |
|---|---|---|
| Orchestration | Airflow / Dagster / cron | Built-in DAG resolution |
| Incremental processing | Custom watermark tracking | `materialization: incremental` |
| Data quality | Soda / Great Expectations / custom SQL | Inline YAML checks |
| Pipeline config | Python code + YAML + SQL scattered everywhere | Single YAML file |
| Execution history | External database + custom logging | Stored in same DuckDB file |
| API access | Build your own Flask/FastAPI wrapper | Built-in REST API |

## Quickstart

### 1. Install

```bash
pip install duckpipe
```

### 2. Create a pipeline

```bash
duckpipe init my_pipeline
```

This creates `my_pipeline.yaml` — a complete pipeline definition:

```yaml
name: my_pipeline
database: "my_pipeline.duckdb"

sources:
  - name: raw_data
    type: file
    path: "data/input.csv"

steps:
  - name: staged
    sql: |
      SELECT *, now() AS _loaded_at
      FROM raw_data
      WHERE id IS NOT NULL
    materialization: table
    quality_checks:
      - name: id_not_null
        type: not_null
        column: id
        severity: error

  - name: aggregated
    depends_on: [staged]
    sql: |
      SELECT category, COUNT(*) AS cnt
      FROM main.staged
      GROUP BY category
    materialization: table
```

### 3. Run it

```bash
duckpipe run my_pipeline.yaml
```

```
┌───────────┬────────┬──────┬──────────┬─────────┐
│ Step      │ Status │ Rows │ Duration │ Quality │
├───────────┼────────┼──────┼──────────┼─────────┤
│ staged    │  ✓     │  200 │    12ms  │   2/2   │
│ aggregated│  ✓     │    5 │     3ms  │   —     │
└───────────┴────────┴──────┴──────────┴─────────┘
✅ Pipeline my_pipeline completed in 18ms
```

## Features

### DAG Orchestration

Steps declare dependencies with `depends_on`. duckpipe resolves the execution order automatically and skips downstream steps if an upstream step fails.

### Incremental Processing

```yaml
steps:
  - name: events
    sql: SELECT * FROM raw_events
    materialization: incremental
    incremental:
      watermark_column: event_time
      lookback: "2 hours"
      strategy: append    # or "merge" for upserts
      unique_key: [event_id]
```

Watermarks are stored in `_duckpipe_watermarks` inside the same DuckDB file. First run does a full load; subsequent runs only process new data.

### Built-in Data Quality

Eight check types out of the box:

| Check | What it does |
|---|---|
| `not_null` | Assert no NULLs in a column |
| `unique` | Assert no duplicates |
| `accepted_values` | Assert values are in an allowed set |
| `row_count_min` | Minimum row count threshold |
| `row_count_max` | Maximum row count threshold |
| `freshness` | Assert data is recent enough |
| `schema_check` | Validate column names and types |
| `custom_sql` | Any SQL returning count of failures |

Checks run after each step. Severity levels (`warn`, `error`, `critical`) control whether failures stop the pipeline.

### Jinja2 Templating

Use variables in your SQL:

```yaml
vars:
  min_amount: 100
  active_only: true

steps:
  - name: filtered
    sql: |
      SELECT * FROM orders
      WHERE amount >= {{ min_amount }}
      {% if active_only %}AND status = 'active'{% endif %}
```

### REST API

```bash
duckpipe serve  # or: uvicorn duckpipe.api:app
```

Endpoints:
- `GET  /pipelines` — list all pipelines
- `GET  /pipelines/{name}` — pipeline details
- `POST /pipelines/{name}/run` — execute a pipeline
- `POST /pipelines/{name}/validate` — validate without running
- `GET  /pipelines/{name}/history` — execution history

### CLI Commands

```bash
duckpipe run <file.yaml>           # Run a pipeline
duckpipe run <file.yaml> --dry-run # Show SQL without executing
duckpipe run <file.yaml> --full-refresh  # Force full reload
duckpipe run <file.yaml> -s step_name    # Run specific steps
duckpipe run <file.yaml> -t staging      # Run steps by tag
duckpipe validate <file.yaml>      # Validate config
duckpipe inspect <file.yaml>       # Show DAG and step details
duckpipe history <file.yaml>       # Show execution history
duckpipe init <name>               # Scaffold a new pipeline
```

## Architecture

```
YAML Pipeline Config
        │
        ▼
┌─────────────────┐
│  DAG Resolver   │  ← Topological sort with cycle detection
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────────┐
│  Step Executor  │────▶│  DuckDB Engine   │
│                 │     │  (single file)   │
│  • Jinja render │     │                  │
│  • Materialize  │     │  • Data tables   │
│  • Incremental  │     │  • _watermarks   │
│  • Quality      │     │  • _runs log     │
└─────────────────┘     └──────────────────┘
         │
         ▼
┌─────────────────┐
│  Run Results    │  → CLI pretty print / JSON / API response
└─────────────────┘
```

Everything lives in one DuckDB file: your data, watermarks, and execution history.

## Development

```bash
git clone https://github.com/yourorg/duckpipe
cd duckpipe
make install        # pip install -e .[dev]
make demo           # Generate data + run example pipeline
make test           # Run tests
make serve          # Start API server
```

## License

MIT
