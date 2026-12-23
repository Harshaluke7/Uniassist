
"""Streamlit analytics dashboard (Plotly + Pandas)."""

import pandas as pd
import plotly.express as px
import streamlit as st

import config
import storage


PRIORITY_COLORS = {
    "High": "#d9534f",
    "Medium": "#f0ad4e",
    "Low": "#5cb85c",
}

STATUS_COLORS = {
    "Pending": "#ef4444",
    "In Progress": "#f59e0b",
    "Resolved": "#10b981",
}


def render():
    st.header("Analytics Dashboard")

    # Initialize data editor version
    if "editor_version" not in st.session_state:
        st.session_state["editor_version"] = 0

    editor_key = f"editor_{st.session_state['editor_version']}"

    # Real-time automatic status synchronization
    if editor_key in st.session_state:
        changes = st.session_state[editor_key].get("edited_rows", {})

        if changes:
            row_ids = st.session_state.get("editor_row_ids", [])
            to_update = {}

            for row_idx, diff in changes.items():
                if "status" in diff:
                    idx = int(row_idx)

                    if 0 <= idx < len(row_ids):
                        cid = row_ids[idx]
                        to_update[cid] = diff["status"]

            if to_update:
                storage.update_statuses(to_update)

                # Reset editor safely using a new widget key
                st.session_state["editor_version"] += 1
                st.rerun()

    df = storage.load()

    if df.empty:
        st.info(
            "No complaints yet. Submit one on the Report Issue page, "
            "or load demo data to preview the dashboard."
        )

    else:
        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total complaints", len(df))
        c2.metric("Pending", int((df["status"] == "Pending").sum()))
        c3.metric("In Progress", int((df["status"] == "In Progress").sum()))
        c4.metric("Resolved", int((df["status"] == "Resolved").sum()))

        c_left, c_right = st.columns(2)

        # Complaints by category
        cat = df["category"].value_counts().reset_index()
        cat.columns = ["category", "count"]

        c_left.plotly_chart(
            px.pie(
                cat,
                names="category",
                values="count",
                hole=0.45,
                title="Complaints by category",
            ),
            width="stretch",
        )

        # Complaints by status
        st_df = (
            df["status"]
            .value_counts()
            .reindex(["Pending", "In Progress", "Resolved"])
            .fillna(0)
            .reset_index()
        )

        st_df.columns = ["status", "count"]

        c_right.plotly_chart(
            px.bar(
                st_df,
                x="status",
                y="count",
                color="status",
                color_discrete_map=STATUS_COLORS,
                title="Resolved vs pending",
            ),
            width="stretch",
        )

        b_left, b_right = st.columns(2)

        # Most reported locations
        loc = (
            df[df["location"] != "Not specified"]["location"]
            .value_counts()
            .head(10)
            .reset_index()
        )

        loc.columns = ["location", "count"]

        b_left.plotly_chart(
            px.bar(
                loc,
                x="count",
                y="location",
                orientation="h",
                title="Most reported locations",
            ).update_yaxes(autorange="reversed"),
            width="stretch",
        )

        # Complaints over time
        daily = (
            df.groupby(df["timestamp"].dt.date)
            .size()
            .reset_index(name="count")
            .sort_values("timestamp")
        )

        daily.columns = ["date", "count"]

        daily["date"] = pd.to_datetime(
            daily["date"]
        ).dt.strftime("%d %b %Y")

        fig_daily = px.bar(
            daily,
            x="date",
            y="count",
            title="Complaints over time",
            text="count",
            labels={
                "date": "Date",
                "count": "Number of complaints",
            },
        )

        fig_daily.update_xaxes(type="category")

        fig_daily.update_yaxes(
            dtick=1,
            rangemode="tozero",
        )

        fig_daily.update_traces(
            textposition="outside",
            width=0.4,
            cliponaxis=False,
        )

        b_right.plotly_chart(
            fig_daily,
            width="stretch",
        )

        # Manage complaints
        st.subheader("Manage complaints")

        view = df[
            [
                "id",
                "timestamp",
                "category",
                "issue_type",
                "location",
                "status",
                "source",
            ]
        ].sort_values(
            "timestamp",
            ascending=False,
        ).reset_index(drop=True)

        # Track complaint IDs corresponding to editor rows
        st.session_state["editor_row_ids"] = view["id"].tolist()

        edited = st.data_editor(
            view,
            hide_index=True,
            width="stretch",
            key=editor_key,
            disabled=[c for c in view.columns if c != "status"],
            column_config={
                "status": st.column_config.SelectboxColumn(
                    "status",
                    options=config.STATUSES,
                    required=True,
                )
            },
        )

        # Manual save option
        if st.button("Save status changes"):
            storage.update_statuses(
                dict(zip(edited["id"], edited["status"]))
            )

            st.session_state["editor_version"] += 1
            st.rerun()
