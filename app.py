# app.py — SQLPulse Full Interactive Web Dashboard (KPIs, Filters, Charts & CSV Download)

from datetime import datetime
import pandas as pd
import streamlit as st
from live_audit import fetch_live_databases
from subtask_2_1 import safe_evaluate_database

st.set_page_config(page_title="SQLPulse DBA Auditor", page_icon="🛡️", layout="wide")

DEMO_DATABASES = [
    {"name": "master", "recovery_model": "SIMPLE", "size_mb": 64, "hours_since_backup": 4, "is_online": True},
    {"name": "SalesDB", "recovery_model": "FULL", "size_mb": 4096, "hours_since_backup": 26, "is_online": True},
    {"name": "FinanceDB", "recovery_model": "FULL", "size_mb": 8192, "hours_since_backup": 2, "is_online": True},
    {
        "name": "LegacyArchive",
        "recovery_model": "SIMPLE",
        "size_mb": 1200,
        "hours_since_backup": 96,
        "is_online": False,
    },
    {"name": "ReportingDB", "recovery_model": "FULL", "size_mb": 2048, "hours_since_backup": 18, "is_online": True},
]


def load_databases():
    """Tries live SQL Server first; falls back automatically to Demo Data if unreachable."""
    try:
        dbs = fetch_live_databases()
        return dbs, "🟢 Live SQL Server Connected"
    except Exception:
        return DEMO_DATABASES, "🟡 Cloud / Offline Demo Mode (SQL Server unreachable)"


def main():
    st.title("🛡️ SQLPulse — SQL Server Health & Backup Auditor")
    st.caption("Real-time database availability, recovery model, and backup SLA monitoring.")

    # 1. Sidebar Controls
    st.sidebar.header("⚙️ Audit SLA Settings")
    sla_hours = st.sidebar.slider("Critical SLA Threshold (Hours)", min_value=1, max_value=72, value=24)
    warn_hours = st.sidebar.slider("Warning Threshold (Hours)", min_value=1, max_value=48, value=12)

    status_filter = st.sidebar.multiselect(
        "Filter by Audit Status",
        options=["CRITICAL", "WARNING", "HEALTHY", "ERROR"],
        default=["CRITICAL", "WARNING", "HEALTHY", "ERROR"],
    )

    if st.sidebar.button("🔄 Refresh Audit Now"):
        st.rerun()

    # 2. Load & Evaluate Databases
    raw_dbs, source_badge = load_databases()
    st.info(f"**Data Source:** {source_badge}")

    results = [safe_evaluate_database(db, sla_hours=sla_hours, warn_hours=warn_hours) for db in raw_dbs]
    df = pd.DataFrame(results)

    # 3. Top KPI Metric Cards (4 side-by-side columns)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Databases", len(df))
    col2.metric("🔴 Critical", int((df["status"] == "CRITICAL").sum()))
    col3.metric("🟡 Warning", int((df["status"] == "WARNING").sum()))
    col4.metric("🟢 Healthy", int((df["status"] == "HEALTHY").sum()))

    st.divider()

    # 4. Apply Sidebar Status Filter to the DataFrame
    filtered_df = df[df["status"].isin(status_filter)]

    # 5. Interactive Table + One-Click CSV Download
    st.subheader("📋 Filtered Database Audit Results")
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

    csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
    filename = f"sqlpulse_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    st.download_button(
        label="⬇️ Download Filtered Report (CSV)",
        data=csv_bytes,
        file_name=filename,
        mime="text/csv",
    )

    # 6. Storage Footprint Bar Chart
    st.subheader("📊 Database Size Footprint (MB)")
    chart_df = filtered_df.set_index("name")[["size_mb"]]
    st.bar_chart(chart_df)


if __name__ == "__main__":
    main()
