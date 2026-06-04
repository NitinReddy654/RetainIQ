# RetainIQ dbt Guide

Author: Nitin Reddy Bommidi

## Project Location

`include/dbt_retention/`

## Model Layers

- `models/staging/` - source normalization
- `models/transform/` - dimensions and facts
- `models/features/` - feature mart / reusable analytics features
- `models/marts/` - executive and operational outputs

## Common Commands

```bash
cd include/dbt_retention
dbt deps --profiles-dir .
dbt run --select path:models/staging --profiles-dir .
dbt test --profiles-dir .
dbt docs generate --profiles-dir .
dbt docs serve --profiles-dir .
```

## Packages

- `dbt-labs/dbt_utils` for surrogate keys and date spine
