import streamlit as st

st.set_page_config(
    page_title="InsureCraft Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("InsureCraft Claims Dashboard")
st.caption("Claims Performance and Bottleneck Analysis")

with st.sidebar:
    st.header("Filters")
    st.info("Dashboard filters will appear here.")

st.header("Claims Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Claims", "N/A")
col2.metric("Total Claim Value", "N/A")
col3.metric("Average Processing Time", "N/A")
col4.metric("Outstanding Claims", "N/A")

st.divider()

st.header("Where Claims Get Stuck")
st.info("Bottleneck analysis will appear here.")

st.divider()

st.header("Claims Over Time")
st.info("Claims trend analysis will appear here.")

st.divider()

st.header("Geographical Distribution")
st.info("Claims map will appear here.")