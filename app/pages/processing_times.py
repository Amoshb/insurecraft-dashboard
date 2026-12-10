import plotly.express as px
import streamlit as st


COLORS = ["#2563EB", "#0F766E", "#B45309", "#7C3AED", "#BE185D"]

st.header("Processing times")
filtered = st.session_state["filtered_claims"]

st.subheader("Claim timing by status")
st.caption("The 90th percentile is the time at or below which 90% of measured claims fall.")
measure = st.segmented_control(
    "Duration", ["Days open", "Days to report"], default="Days open", selection_mode="single",
)
measure = measure or "Days open"
field = "days_to_report" if measure == "Days to report" else "days_open"
measured = filtered.dropna(subset=[field])
if measured.empty:
    st.info("No timing data for the selected claims and duration.")
else:
    summary = measured.groupby("status")[field].agg(
        Median="median", p90=lambda days: days.quantile(0.9), Measured="size",
    ).reset_index()
    timing = summary.rename(columns={"p90": "90th percentile"}).melt(
        id_vars=["status", "Measured"], var_name="Statistic", value_name="Days",
    )
    chart = px.bar(
        timing, x="Days", y="status", color="Statistic", barmode="group",
        labels={"status": "Status", "Days": measure}, color_discrete_sequence=COLORS,
        hover_data={"Measured": ":,", "Days": ":.1f"},
    )
    st.plotly_chart(chart)
