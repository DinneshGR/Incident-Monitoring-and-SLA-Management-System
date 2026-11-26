
import streamlit as st
import pandas as pd
import plotly.express as px

from dashboard.dashboard_queries import (
    get_incidents,
    get_sla_data,
    get_rca_data
)


st.set_page_config(
    page_title="Application Incident Monitor",
    page_icon="🚨",
    layout="wide"
)


# -----------------------------
# Dashboard Header
# -----------------------------

st.title("🚨 Application Incident & SLA Monitoring")
st.caption("Application health, incident tracking and SLA performance")

if st.button("Refresh Dashboard"):
    st.rerun()


# -----------------------------
# Load Data
# -----------------------------

try:
    incidents = get_incidents()
    sla = get_sla_data()
    rca = get_rca_data()

except Exception as error:
    st.error(f"Database connection failed: {error}")
    st.stop()


if incidents.empty:
    st.info("No incidents available.")
    st.stop()


# -----------------------------
# KPI Metrics
# -----------------------------

total_incidents = len(incidents)

open_incidents = len(
    incidents[incidents["status"] == "OPEN"]
)

resolved_incidents = len(
    incidents[incidents["status"] == "RESOLVED"]
)

closed_incidents = len(
    incidents[incidents["status"] == "CLOSED"]
)

response_breaches = (
    int(sla["response_breached"].fillna(False).sum())
    if not sla.empty else 0
)

resolution_breaches = (
    int(sla["resolution_breached"].fillna(False).sum())
    if not sla.empty else 0
)


col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Incidents", total_incidents)
col2.metric("Open Incidents", open_incidents)
col3.metric("Resolved Incidents", resolved_incidents)
col4.metric("Closed Incidents", closed_incidents)


st.divider()


# -----------------------------
# SLA Metrics
# -----------------------------

st.subheader("SLA Performance")

col1, col2 = st.columns(2)

col1.metric("Response SLA Breaches", response_breaches)
col2.metric("Resolution SLA Breaches", resolution_breaches)


# -----------------------------
# Severity Distribution
# -----------------------------

st.divider()
st.subheader("Incident Severity Distribution")

severity_counts = (
    incidents["severity"]
    .value_counts()
    .rename_axis("Severity")
    .reset_index(name="Count")
)

fig_severity = px.pie(
    severity_counts,
    names="Severity",
    values="Count",
    hole=0.45,
    title="Incidents by Severity"
)

st.plotly_chart(
    fig_severity,
    use_container_width=True
)


# -----------------------------
# Incident Status Distribution
# -----------------------------

status_counts = (
    incidents["status"]
    .fillna("UNKNOWN")
    .value_counts()
    .rename_axis("Status")
    .reset_index(name="Count")
)

fig_status = px.bar(
    status_counts,
    x="Status",
    y="Count",
    title="Incident Status Overview",
    text="Count"
)

st.plotly_chart(
    fig_status,
    use_container_width=True
)


# -----------------------------
# Incident Table
# -----------------------------

st.divider()
st.subheader("Incident Records")

severity_filter = st.multiselect(
    "Filter by severity",
    options=sorted(
        incidents["severity"].dropna().unique()
    ),
    default=sorted(
        incidents["severity"].dropna().unique()
    )
)

status_filter = st.multiselect(
    "Filter by status",
    options=sorted(
        incidents["status"].dropna().unique()
    ),
    default=sorted(
        incidents["status"].dropna().unique()
    )
)

filtered = incidents[
    incidents["severity"].isin(severity_filter)
    & incidents["status"].isin(status_filter)
]

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)


# -----------------------------
# SLA Records
# -----------------------------

st.divider()
st.subheader("SLA Monitoring Records")

if not sla.empty:
    st.dataframe(
        sla,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No SLA records available.")


# -----------------------------
# RCA Reports
# -----------------------------

st.divider()
st.subheader("Root Cause Analysis Reports")

if not rca.empty:
    st.dataframe(
        rca,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No RCA reports available.")


# -----------------------------
# Footer
# -----------------------------

st.divider()
st.caption(
    "Application Incident & SLA Monitoring System | "
    "Python | PostgreSQL | Streamlit | Plotly"
)
