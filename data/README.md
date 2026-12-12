# Data Directory

This directory stores local datasets used by STRATOS.

- `raw/`: Immutable raw data from ingestion pipelines (gitignored).
- `processed/`: Cleaned, normalized, and feature-engineered datasets (gitignored).
- `samples/`: Small, non-sensitive sample schemas or fixtures safe for version control.

> **Note:** Never commit raw datasets, large binary files, or user-specific data to Git.
