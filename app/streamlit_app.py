import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy.exc import ArgumentError, DBAPIError, OperationalError

from config import get_settings
from db import COLUMNS, load_claims


st.set_page_config(page_title="InsureCraft Claims Dashboard", page_icon="📊", layout="wide")


@st.cache_data(ttl=300, show_spinner="Loading claims…")
def load_data(source_db_url: str, schema: str, source: str) -> pd.DataFrame:
    return load_claims(source_db_url, schema, source)


def demo_claims():
    return pd.DataFrame(
        [
            ("London", "Flood", "Closed", "2025-02-14", 2, 22, 2600, 51.51, -0.12),
            ("North West", "Storm", "Closed", "2025-11-08", 4, 36, 7200, 53.48, -2.24),
            ("London", "Storm", "Open", "2026-01-19", 1, 56, 800, 51.49, -0.08),
            ("North West", "Flood", "Open", "2026-04-21", 5, 18, 0, 53.45, -2.28),
            ("South West", "Storm", "Closed", "2026-06-10", 2, 13, 3700, 51.45, -2.58),
            (None, "Flood", "Open", "2026-07-01", 3, 9, 0, None, None),
        ],
        columns=COLUMNS,
    )


st.title("InsureCraft Claims Dashboard")
settings = get_settings()
if settings.source_db_url:
    try:
        claims = load_data(settings.source_db_url, settings.target_schema, settings.claims_table)
    except (ArgumentError, ValueError):
        st.error("Check that the database setting contains a valid PostgreSQL connection URL.")
        st.stop()
    except DBAPIError as error:
        code = getattr(error.orig, "pgcode", None)
        if isinstance(error, OperationalError) and not code:
            st.error("Could not connect to PostgreSQL. Check your connection URL against DBeaver.")
        else:
            messages = {
                "42P01": "PostgreSQL could not find the configured table or view.",
                "3F000": "PostgreSQL could not find the configured schema.",
                "42703": "The source is missing a column required by the dashboard.",
                "42501": "The database user lacks permission to read the source.",
            }
            st.error(messages.get(code, f"PostgreSQL could not load claims (SQLSTATE {code or 'unavailable'})."))
            st.text(f"Configured source: {settings.target_schema}.{settings.claims_table}")
        st.stop()
else:
    st.info("Demo data · Synthetic claims for reviewing the dashboard.")
    claims = demo_claims()

if claims.empty:
    st.info("No claims are available.")
    st.stop()

claims["reported_date"] = pd.to_datetime(claims["reported_date"], errors="coerce")
claims["year"] = claims["reported_date"].dt.year.astype("Int64")
for column in ("region", "peril", "status"):
    claims[column] = claims[column].astype("string").str.strip().replace("", pd.NA).fillna("Unknown")
for column in ("days_to_report", "days_open", "total_paid", "latitude", "longitude"):
    claims[column] = pd.to_numeric(claims[column], errors="coerce")

for column in ("days_to_report", "days_open"):
    claims[column] = claims[column].where(claims[column].ge(0))

st.sidebar.header("Dashboard Filters")
st.sidebar.caption("Choose any values to include. Leave a filter empty to include all values.")
filtered = claims
for column, label, plural in (
    ("region", "Region", "regions"), ("peril", "Peril", "perils"),
    ("status", "Status", "statuses"), ("year", "Year", "years"),
):
    options = sorted(claims[column].dropna().unique())
    selected = st.sidebar.multiselect(label, options, placeholder=f"All {plural}")
    if selected:
        filtered = filtered[filtered[column].isin(selected)]

st.subheader("Claims Performance Overview")
if filtered.empty:
    st.info("No claims match the selected filters.")
    st.stop()

median_days = filtered["days_open"].median()
count, paid, duration, regions = st.columns(4)
count.metric("Total claims", f"{len(filtered):,}")
paid.metric("Total paid", f"{filtered['total_paid'].sum():,.2f}")
duration.metric("Median days open", f"{median_days:,.1f}" if pd.notna(median_days) else "N/A")
regions.metric("Regions covered", filtered.loc[filtered["region"] != "Unknown", "region"].nunique())

st.subheader("Claim timing by status")
st.caption("Days open runs from report to closure or the model’s cut-off date. "
           "Days to report runs from loss to report.")
timing = (
    filtered.groupby("status", as_index=False)[["days_open", "days_to_report"]]
    .median()
    .rename(columns={"days_open": "Days open", "days_to_report": "Days to report"})
    .melt(id_vars="status", var_name="Measure", value_name="Median days")
    .dropna(subset=["Median days"])
)
if timing.empty:
    st.info("No timing data for the selected claims.")
else:
    st.plotly_chart(px.bar(timing, x="Median days", y="status", color="Measure",
                           barmode="group", labels={"status": "Status"}))

st.subheader("Claims over time")
st.caption("Grouped by report year. Claims without a valid report date are excluded from this chart.")
per_year = filtered.groupby("year").size().rename("Claims").reset_index()
if per_year.empty:
    st.info("No report dates for the selected claims.")
else:
    st.line_chart(per_year, x="year", y="Claims", x_label="Report year")

st.subheader("Claim duration by region")
located = filtered[
    filtered["latitude"].between(-90, 90)
    & filtered["longitude"].between(-180, 180)
    & (filtered["region"] != "Unknown")
]
regional = located.groupby("region", as_index=False).agg(
    latitude=("latitude", "mean"),
    longitude=("longitude", "mean"),
    claims=("region", "size"),
    median_days=("days_open", "median"),
).dropna(subset=["median_days"])
if regional.empty:
    st.info("No regional locations with duration data match the selected filters.")
else:
    st.caption("Each marker shows the average location and median days open for claims with coordinates in that region.")
    st.plotly_chart(px.scatter_map(
        regional, lat="latitude", lon="longitude", color="median_days", size="claims",
        hover_name="region", hover_data={"latitude": False, "longitude": False},
        labels={"claims": "Claims", "median_days": "Median days open"},
        map_style="carto-positron", zoom=4.5,
    ))

with st.expander("Show regional data"):
    st.dataframe(
        filtered.groupby("region", as_index=False).agg(
            Claims=("region", "size"), Total_paid=("total_paid", "sum"),
            Median_days_open=("days_open", "median"),
        ),
        hide_index=True,
    )
