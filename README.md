# insurecraft-dashboard


## PostgreSQL connection

Create a local `.env` in the repository root with these settings:

```dotenv
DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/DATABASE?sslmode=require
DB_SCHEMA=public
DB_SOURCE=claim_summary
```

Use your provider's connection URL and a role with read access to the schema
and source. `DB_SOURCE` is the table or view name within `DB_SCHEMA`. Process
environment variables take precedence over the local file. Keep `.env` private
and out of Git. Without a database URL, the app shows labeled synthetic data.

Run from the repository root after installing the requirements:

```sh
.venv/bin/python -m streamlit run app/streamlit_app.py
```
