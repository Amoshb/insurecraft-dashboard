# insurecraft-dashboard


## PostgreSQL connection

Create a local `.env` in the repository root with these settings:

```dotenv
SOURCE_DB_URL=postgresql://USER:PASSWORD@HOST:5432/DATABASE?sslmode=require
TARGET_SCHEMA=w5_g3
DB_SOURCE=claims_summary
```

Set `SOURCE_DB_URL` to the database that contains the claims summary and use a
role with read access. The dashboard also accepts `DATABASE_URL` and
`TARGET_DB_URL` as connection fallbacks, and `DB_SCHEMA` as a schema fallback.
`DB_SOURCE` is the table or view name within the selected schema. Values in
the repository-root `.env` take precedence over process environment variables.
Keep `.env` private and out of Git. An app without a connection URL shows
labeled synthetic data.

Run from the repository root after installing the requirements:

```sh
.venv/bin/python -m streamlit run app/streamlit_app.py
```
