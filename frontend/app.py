"""Contract Analytics & Benchmarking — Streamlit Frontend."""

import os

import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st
import streamlit.components.v1 as components

API_URL = os.environ.get(
    "CONTRACT_ANALYTICS_API_URL", "http://localhost:8000/api/v1"
)


def api_get(path: str, params: dict | None = None):
    """Make a GET request to the API."""
    try:
        resp = requests.get(f"{API_URL}{path}", params=params, timeout=120)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to the API. Is the server running?")
        return None
    except requests.exceptions.HTTPError as e:
        st.error(f"API error: {e.response.status_code} - {e.response.text}")
        return None


def api_post(path: str, **kwargs):
    """Make a POST request to the API."""
    try:
        resp = requests.post(f"{API_URL}{path}", timeout=300, **kwargs)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to the API. Is the server running?")
        return None
    except requests.exceptions.HTTPError as e:
        st.error(f"API error: {e.response.status_code} - {e.response.text}")
        return None


def api_patch(path: str, json_data: dict):
    """Make a PATCH request to the API."""
    try:
        resp = requests.patch(f"{API_URL}{path}", json=json_data, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        st.error(f"API error: {e.response.status_code} - {e.response.text}")
        return None


def api_delete(path: str):
    """Make a DELETE request to the API."""
    try:
        resp = requests.delete(f"{API_URL}{path}", timeout=30)
        resp.raise_for_status()
        return True
    except requests.exceptions.HTTPError as e:
        st.error(f"API error: {e.response.status_code} - {e.response.text}")
        return False


def api_put(path: str, json_data: dict):
    """Make a PUT request to the API."""
    try:
        resp = requests.put(f"{API_URL}{path}", json=json_data, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        st.error(f"API error: {e.response.status_code} - {e.response.text}")
        return None


# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Contract Analytics",
    page_icon="\U0001f4ca",
    layout="wide",
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Portfolio Dashboard",
        "Upload Contracts",
        "Contract Browser",
        "Term Distributions",
        "Trends",
        "Counterparty Comparison",
        "Playbook Compliance",
        "Playbook Settings",
        "Export Reports",
    ],
)

# Shutdown button at bottom of sidebar
st.sidebar.divider()
if st.sidebar.button("Shutdown", type="secondary", use_container_width=True):
    try:
        requests.post(f"{API_URL}/shutdown", timeout=5)
    except Exception:
        pass
    # Replace the entire page with a shutdown message and disable
    # Streamlit's reconnection attempts so the "connection error" toast
    # never appears.
    components.html(
        """
        <style>
            /* Hide everything Streamlit renders behind this overlay */
            :root { background: #0e1117; }
        </style>
        <script>
            // Take over the parent page
            const doc = window.parent.document;

            // Stop Streamlit's WebSocket reconnection loop
            try {
                const ws = doc.querySelector('iframe')
                    ?.contentWindow?.WebSocket;
                if (ws) { ws.prototype.send = function(){}; }
            } catch(e) {}

            // Replace the visible page content
            doc.body.style.cssText =
                'margin:0; display:flex; align-items:center; ' +
                'justify-content:center; height:100vh; ' +
                'background:#0e1117; font-family:Source Sans Pro,sans-serif;';
            doc.body.innerHTML = `
                <div style="text-align:center; color:#fafafa;">
                    <h1 style="font-size:2rem; margin-bottom:0.5rem;">
                        Contract Analytics has been shut down.
                    </h1>
                    <p style="color:#888; font-size:1.1rem;">
                        All services stopped. You can close this tab.
                    </p>
                </div>`;
        </script>
        """,
        height=0,
    )
    st.stop()


# ---------------------------------------------------------------------------
# Page 1: Portfolio Dashboard
# ---------------------------------------------------------------------------
def page_dashboard():
    st.title("Portfolio Dashboard")

    summary = api_get("/analytics/summary")
    if not summary:
        return

    # Metrics row
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Contracts", summary["total_contracts"])
    col2.metric("Extracted", summary["completed_extractions"])
    col3.metric("Pending", summary["pending_extractions"])
    col4.metric("Counterparties", summary["unique_counterparties"])
    col5.metric(
        "Total Value",
        f"${summary['total_contract_value']:,.0f}"
        if summary["total_contract_value"]
        else "N/A",
    )

    if summary["total_contracts"] == 0:
        st.info("No contracts uploaded yet. Go to 'Upload Contracts' to get started.")
        return

    st.divider()

    # Quick distribution charts
    st.subheader("Key Term Distributions")
    term_types = ["liability_cap", "payment_terms", "warranty", "sla"]
    cols = st.columns(len(term_types))

    for col, term_type in zip(cols, term_types):
        with col:
            dist = api_get(f"/analytics/distributions/{term_type}")
            if dist and dist["stats"]["count"] > 0:
                buckets = dist["buckets"]
                non_empty = [b for b in buckets if b["count"] > 0]
                if non_empty:
                    fig = px.bar(
                        x=[b["label"] for b in non_empty],
                        y=[b["count"] for b in non_empty],
                        labels={"x": "", "y": "Count"},
                        title=term_type.replace("_", " ").title(),
                    )
                    fig.update_layout(
                        height=250,
                        margin=dict(l=20, r=20, t=40, b=20),
                        showlegend=False,
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.caption(f"{term_type.replace('_', ' ').title()}: No data")
            else:
                st.caption(f"{term_type.replace('_', ' ').title()}: No data")

    # Recent contracts
    st.divider()
    st.subheader("Recent Contracts")
    contracts = api_get("/contracts/", params={"limit": 10})
    if contracts and contracts["items"]:
        for c in contracts["items"]:
            status_color = {
                "completed": "\u2705",
                "pending": "\u23f3",
                "extracting": "\u2699\ufe0f",
                "failed": "\u274c",
            }.get(c["status"], "")
            st.text(
                f"{status_color} {c['filename']} | "
                f"{c['counterparty_name'] or 'Unknown'} | "
                f"{c['status']}"
            )


# ---------------------------------------------------------------------------
# Page 2: Upload Contracts
# ---------------------------------------------------------------------------
def page_upload():
    st.title("Upload Contracts")

    uploaded_files = st.file_uploader(
        "Select contract files (PDF or DOCX)",
        type=["pdf", "docx"],
        accept_multiple_files=True,
    )

    if uploaded_files and st.button("Upload Selected Files"):
        with st.spinner("Uploading..."):
            files = [
                ("files", (f.name, f.getvalue(), f.type or "application/octet-stream"))
                for f in uploaded_files
            ]
            result = api_post("/contracts/upload", files=files)
            if result:
                st.success(f"Uploaded {len(result)} contract(s).")
                for c in result:
                    st.text(f"  - {c['filename']} ({c['file_type']})")

    st.divider()

    # Extract section
    st.subheader("Extract Terms")
    st.caption(
        "Extraction sends each contract to Claude for AI-powered term extraction. "
        "This typically takes 10-30 seconds per contract."
    )

    contracts = api_get("/contracts/", params={"status": "pending", "limit": 200})
    pending_count = contracts["total"] if contracts else 0

    if pending_count > 0:
        st.info(f"{pending_count} contract(s) pending extraction.")
        if st.button("Extract All Pending"):
            with st.spinner(
                f"Extracting terms from {pending_count} contracts... "
                "This may take a few minutes."
            ):
                result = api_post("/contracts/extract-all")
                if result:
                    st.success(
                        f"Extraction complete: {result.get('succeeded', 0)} succeeded, "
                        f"{result.get('failed', 0)} failed."
                    )
    else:
        st.info("No pending contracts. Upload contracts above to get started.")


# ---------------------------------------------------------------------------
# Page 3: Contract Browser
# ---------------------------------------------------------------------------
def page_browser():
    st.title("Contract Browser")

    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        filter_status = st.selectbox(
            "Status",
            [None, "pending", "extracting", "completed", "failed"],
            format_func=lambda x: "All" if x is None else x.title(),
        )
    with col2:
        filter_counterparty = st.text_input("Counterparty (search)")
    with col3:
        filter_limit = st.number_input("Results per page", 10, 200, 50)

    params = {"limit": filter_limit}
    if filter_status:
        params["status"] = filter_status
    if filter_counterparty:
        params["counterparty"] = filter_counterparty

    contracts = api_get("/contracts/", params=params)
    if not contracts or not contracts["items"]:
        st.info("No contracts found.")
        return

    st.caption(f"Showing {len(contracts['items'])} of {contracts['total']} contracts")

    for c in contracts["items"]:
        with st.expander(
            f"{c['filename']} | {c['counterparty_name'] or 'Unknown'} | "
            f"{c['status'].upper()} | {c['term_count']} terms"
        ):
            # Metadata
            mcol1, mcol2, mcol3 = st.columns(3)
            mcol1.text(f"Type: {c['contract_type'] or 'N/A'}")
            mcol2.text(
                f"Value: ${c['contract_value']:,.0f}" if c["contract_value"] else "Value: N/A"
            )
            mcol3.text(f"Effective: {c['effective_date'] or 'N/A'}")

            # Terms
            if c["status"] == "completed":
                detail = api_get(f"/contracts/{c['id']}")
                if detail and detail.get("terms"):
                    for term in detail["terms"]:
                        st.markdown(
                            f"**{term['term_type']}** "
                            f"({term['term_subtype'] or 'general'}): "
                            f"{term['value_text'] or 'N/A'}"
                        )
                        if term.get("source_clause"):
                            st.caption(f"> {term['source_clause'][:200]}...")

            # Actions
            acol1, acol2, acol3 = st.columns(3)
            with acol1:
                if c["status"] == "pending" and st.button(
                    "Extract", key=f"extract_{c['id']}"
                ):
                    with st.spinner("Extracting..."):
                        api_post(f"/contracts/{c['id']}/extract")
                        st.rerun()
            with acol2:
                if c["status"] in ("completed", "failed") and st.button(
                    "Re-extract", key=f"reextract_{c['id']}"
                ):
                    with st.spinner("Re-extracting..."):
                        api_post(f"/contracts/{c['id']}/extract")
                        st.rerun()
            with acol3:
                if st.button("Delete", key=f"delete_{c['id']}"):
                    api_delete(f"/contracts/{c['id']}")
                    st.rerun()


# ---------------------------------------------------------------------------
# Page 4: Term Distributions
# ---------------------------------------------------------------------------
def page_distributions():
    st.title("Term Distributions")

    term_types = api_get("/term-types")
    if not term_types:
        return

    col1, col2 = st.columns(2)
    with col1:
        selected_type = st.selectbox(
            "Term Type",
            list(term_types.keys()),
            format_func=lambda x: x.replace("_", " ").title(),
        )
    with col2:
        subtypes = ["All"] + term_types.get(selected_type, [])
        selected_subtype = st.selectbox(
            "Subtype",
            subtypes,
            format_func=lambda x: x.replace("_", " ").title() if x != "All" else "All",
        )

    params = {}
    if selected_subtype != "All":
        params["term_subtype"] = selected_subtype

    dist = api_get(f"/analytics/distributions/{selected_type}", params=params)
    if not dist:
        return

    stats = dist["stats"]

    # Stats row
    if stats["count"] > 0:
        scol1, scol2, scol3, scol4, scol5 = st.columns(5)
        scol1.metric("Count", stats["count"])
        scol2.metric("Min", f"{stats['min']:,.2f}" if stats["min"] is not None else "N/A")
        scol3.metric("Max", f"{stats['max']:,.2f}" if stats["max"] is not None else "N/A")
        scol4.metric("Mean", f"{stats['mean']:,.2f}" if stats["mean"] is not None else "N/A")
        scol5.metric("Median", f"{stats['median']:,.2f}" if stats["median"] is not None else "N/A")

        # Bar chart
        buckets = dist["buckets"]
        non_empty = [b for b in buckets if b["count"] > 0]
        if non_empty:
            fig = px.bar(
                x=[b["label"] for b in buckets],
                y=[b["count"] for b in buckets],
                labels={"x": "Range", "y": "Number of Contracts"},
                title=f"{selected_type.replace('_', ' ').title()} Distribution",
                color=[b["count"] for b in buckets],
                color_continuous_scale="Blues",
            )
            fig.update_layout(height=400, showlegend=False)
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info(f"No data found for {selected_type.replace('_', ' ')}.")


# ---------------------------------------------------------------------------
# Page 5: Trends
# ---------------------------------------------------------------------------
def page_trends():
    st.title("Term Trends Over Time")

    term_types = api_get("/term-types")
    if not term_types:
        return

    col1, col2, col3 = st.columns(3)
    with col1:
        selected_type = st.selectbox(
            "Term Type",
            list(term_types.keys()),
            format_func=lambda x: x.replace("_", " ").title(),
            key="trend_type",
        )
    with col2:
        subtypes = ["All"] + term_types.get(selected_type, [])
        selected_subtype = st.selectbox(
            "Subtype",
            subtypes,
            format_func=lambda x: x.replace("_", " ").title() if x != "All" else "All",
            key="trend_subtype",
        )
    with col3:
        granularity = st.selectbox(
            "Granularity",
            ["month", "quarter", "year"],
            index=1,
            format_func=str.title,
        )

    params = {"granularity": granularity}
    if selected_subtype != "All":
        params["term_subtype"] = selected_subtype

    trend = api_get(f"/analytics/trends/{selected_type}", params=params)
    if not trend or not trend["data_points"]:
        st.info("No trend data available for this term type.")
        return

    dps = trend["data_points"]
    periods = [dp["period"] for dp in dps]
    avg_values = [dp["avg_value"] for dp in dps]
    min_values = [dp["min_value"] for dp in dps]
    max_values = [dp["max_value"] for dp in dps]

    fig = go.Figure()

    # Min-max band
    fig.add_trace(
        go.Scatter(
            x=periods + periods[::-1],
            y=max_values + min_values[::-1],
            fill="toself",
            fillcolor="rgba(68, 68, 255, 0.1)",
            line=dict(color="rgba(255,255,255,0)"),
            name="Min-Max Range",
        )
    )

    # Average line
    fig.add_trace(
        go.Scatter(
            x=periods,
            y=avg_values,
            mode="lines+markers",
            name="Average",
            line=dict(color="rgb(68, 68, 255)", width=2),
        )
    )

    # Playbook target overlay
    targets = api_get("/playbook/")
    if targets:
        for t in targets:
            if (
                t["term_type"] == selected_type
                and t["target_value_numeric"] is not None
                and (
                    selected_subtype == "All"
                    or t.get("term_subtype") == selected_subtype
                )
            ):
                fig.add_hline(
                    y=t["target_value_numeric"],
                    line_dash="dash",
                    line_color="red",
                    annotation_text=f"Target: {t['target_value_text']}",
                )

    fig.update_layout(
        title=f"{selected_type.replace('_', ' ').title()} — Trend",
        xaxis_title="Period",
        yaxis_title="Value",
        height=450,
    )
    st.plotly_chart(fig, use_container_width=True)


# ---------------------------------------------------------------------------
# Page 6: Counterparty Comparison
# ---------------------------------------------------------------------------
def page_counterparty():
    st.title("Counterparty Comparison")

    term_types = api_get("/term-types")
    if not term_types:
        return

    col1, col2 = st.columns(2)
    with col1:
        selected_type = st.selectbox(
            "Term Type",
            list(term_types.keys()),
            format_func=lambda x: x.replace("_", " ").title(),
            key="cp_type",
        )
    with col2:
        subtypes = ["All"] + term_types.get(selected_type, [])
        selected_subtype = st.selectbox(
            "Subtype",
            subtypes,
            format_func=lambda x: x.replace("_", " ").title() if x != "All" else "All",
            key="cp_subtype",
        )

    params = {"term_type": selected_type}
    if selected_subtype != "All":
        params["term_subtype"] = selected_subtype

    data = api_get("/analytics/counterparty-comparison", params=params)
    if not data or not data["counterparties"]:
        st.info("No counterparty data available for this term type.")
        return

    cps = data["counterparties"]

    # Grouped bar chart
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=[cp["counterparty"] for cp in cps],
            y=[cp["avg_value"] for cp in cps],
            name="Average",
            marker_color="rgb(68, 68, 255)",
        )
    )
    fig.add_trace(
        go.Bar(
            x=[cp["counterparty"] for cp in cps],
            y=[cp["max_value"] for cp in cps],
            name="Max",
            marker_color="rgba(68, 68, 255, 0.4)",
        )
    )

    fig.update_layout(
        title=f"{selected_type.replace('_', ' ').title()} by Counterparty",
        xaxis_title="Counterparty",
        yaxis_title="Value",
        barmode="group",
        height=400,
    )
    st.plotly_chart(fig, use_container_width=True)

    # Box plot
    all_values = []
    all_names = []
    for cp in cps:
        for v in cp["values"]:
            all_values.append(v)
            all_names.append(cp["counterparty"])

    if all_values:
        fig2 = px.box(
            x=all_names,
            y=all_values,
            labels={"x": "Counterparty", "y": "Value"},
            title="Value Distribution by Counterparty",
        )
        fig2.update_layout(height=400)
        st.plotly_chart(fig2, use_container_width=True)

    # Stats table
    st.subheader("Detailed Statistics")
    for cp in cps:
        st.text(
            f"{cp['counterparty']}: "
            f"Avg={cp['avg_value']:,.2f} | "
            f"Min={cp['min_value']:,.2f} | "
            f"Max={cp['max_value']:,.2f} | "
            f"Count={cp['count']}"
        )


# ---------------------------------------------------------------------------
# Page 7: Playbook Compliance
# ---------------------------------------------------------------------------
def page_compliance():
    st.title("Playbook Compliance")

    data = api_get("/analytics/playbook-deviation")
    if not data:
        return

    if data["total_terms_evaluated"] == 0:
        st.info(
            "No compliance data available. "
            "Make sure playbook targets are configured and contracts are extracted."
        )
        return

    # Summary metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Compliance Rate", f"{data['compliance_rate']}%")
    col2.metric("In Compliance", data["in_compliance_count"])
    col3.metric("Out of Compliance", data["out_of_compliance_count"])

    # Compliance by term type
    st.divider()
    st.subheader("Compliance by Term Type")

    # Group deviations by term type
    by_type: dict[str, list] = {}
    for d in data["deviations"]:
        key = d["term_type"]
        by_type.setdefault(key, []).append(d)

    for term_type, devs in sorted(by_type.items()):
        compliant = sum(1 for d in devs if d["in_compliance"])
        total = len(devs)
        rate = round(compliant / total * 100, 1) if total else 0

        color = (
            "\U0001f7e2" if rate >= 80 else "\U0001f7e1" if rate >= 50 else "\U0001f534"
        )

        with st.expander(
            f"{color} {term_type.replace('_', ' ').title()} — "
            f"{rate}% compliant ({compliant}/{total})"
        ):
            for d in devs:
                status = "\u2705" if d["in_compliance"] else "\u274c"
                deviation_str = (
                    f" ({d['deviation_pct']:+.1f}%)"
                    if d["deviation_pct"] is not None
                    else ""
                )
                st.text(
                    f"  {status} {d['counterparty'] or 'Unknown'}: "
                    f"{d['actual_text'] or 'N/A'}{deviation_str} "
                    f"(target: {d['target_text']})"
                )


# ---------------------------------------------------------------------------
# Page 8: Playbook Settings
# ---------------------------------------------------------------------------
def page_playbook_settings():
    st.title("Playbook Settings")
    st.caption("Define your target positions for contract terms.")

    # Seed defaults button
    if st.button("Seed Default Targets"):
        result = api_post("/playbook/seed-defaults")
        if result:
            if result["created"] > 0:
                st.success(f"Created {result['created']} default targets.")
                st.rerun()
            else:
                st.info("Default targets already exist.")

    st.divider()

    # List existing targets
    targets = api_get("/playbook/")
    if not targets:
        return

    if not targets:
        st.info("No playbook targets defined. Click 'Seed Default Targets' above.")
        return

    for t in targets:
        with st.expander(
            f"{t['term_type'].replace('_', ' ').title()} "
            f"({t.get('term_subtype', 'general') or 'general'}): "
            f"{t['target_value_text']}"
        ):
            st.text(f"Direction: {t['direction']}")
            st.text(f"Numeric: {t['target_value_numeric']}")
            st.text(f"Unit: {t['target_value_unit'] or 'N/A'}")
            if t.get("description"):
                st.caption(t["description"])

            if st.button("Delete", key=f"del_target_{t['id']}"):
                api_delete(f"/playbook/{t['id']}")
                st.rerun()

    # Add new target
    st.divider()
    st.subheader("Add New Target")

    term_types = api_get("/term-types")
    if not term_types:
        return

    with st.form("new_target"):
        ncol1, ncol2 = st.columns(2)
        with ncol1:
            new_type = st.selectbox(
                "Term Type",
                list(term_types.keys()),
                format_func=lambda x: x.replace("_", " ").title(),
            )
        with ncol2:
            new_subtype = st.text_input("Subtype (optional)")

        ncol3, ncol4 = st.columns(2)
        with ncol3:
            new_text = st.text_input("Target Value (text)")
        with ncol4:
            new_numeric = st.number_input("Target Value (numeric)", value=0.0)

        ncol5, ncol6 = st.columns(2)
        with ncol5:
            new_unit = st.selectbox(
                "Unit", ["usd", "days", "months", "years", "percent", "other"]
            )
        with ncol6:
            new_direction = st.selectbox(
                "Direction",
                ["at_or_below", "at_or_above", "exact", "range"],
            )

        new_description = st.text_area("Description (optional)")

        if st.form_submit_button("Add Target"):
            payload = {
                "term_type": new_type,
                "target_value_text": new_text,
                "target_value_numeric": new_numeric if new_numeric else None,
                "target_value_unit": new_unit,
                "direction": new_direction,
            }
            if new_subtype:
                payload["term_subtype"] = new_subtype
            if new_description:
                payload["description"] = new_description

            result = api_post("/playbook/", json=payload)
            if result:
                st.success("Target created.")
                st.rerun()


# ---------------------------------------------------------------------------
# Page 9: Export Reports
# ---------------------------------------------------------------------------
def page_reports():
    st.title("Export Reports")

    report_type = st.radio(
        "Report Type",
        ["Portfolio Report", "Single Contract Report"],
    )

    if report_type == "Portfolio Report":
        col1, col2 = st.columns(2)
        with col1:
            fmt = st.selectbox("Format", ["json", "csv"])
        with col2:
            st.text("")  # spacer

        if st.button("Generate Portfolio Report"):
            with st.spinner("Generating report..."):
                try:
                    resp = requests.get(
                        f"{API_URL}/reports/portfolio",
                        params={"format": fmt},
                        timeout=60,
                    )
                    resp.raise_for_status()
                    if fmt == "csv":
                        st.download_button(
                            "Download CSV",
                            data=resp.text,
                            file_name="portfolio_report.csv",
                            mime="text/csv",
                        )
                    else:
                        st.download_button(
                            "Download JSON",
                            data=resp.text,
                            file_name="portfolio_report.json",
                            mime="application/json",
                        )
                except Exception as e:
                    st.error(f"Error generating report: {e}")

    else:
        # Single contract
        contracts = api_get("/contracts/", params={"status": "completed", "limit": 200})
        if not contracts or not contracts["items"]:
            st.info("No completed contracts available for reporting.")
            return

        options = {
            f"{c['filename']} ({c['counterparty_name'] or 'Unknown'})": c["id"]
            for c in contracts["items"]
        }
        selected = st.selectbox("Select Contract", list(options.keys()))
        contract_id = options[selected]

        if st.button("Generate Contract Report"):
            with st.spinner("Generating report..."):
                try:
                    resp = requests.get(
                        f"{API_URL}/reports/contract/{contract_id}",
                        timeout=60,
                    )
                    resp.raise_for_status()
                    st.download_button(
                        "Download JSON",
                        data=resp.text,
                        file_name=f"contract_{contract_id}_report.json",
                        mime="application/json",
                    )
                except Exception as e:
                    st.error(f"Error generating report: {e}")


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------
PAGE_MAP = {
    "Portfolio Dashboard": page_dashboard,
    "Upload Contracts": page_upload,
    "Contract Browser": page_browser,
    "Term Distributions": page_distributions,
    "Trends": page_trends,
    "Counterparty Comparison": page_counterparty,
    "Playbook Compliance": page_compliance,
    "Playbook Settings": page_playbook_settings,
    "Export Reports": page_reports,
}

PAGE_MAP[page]()
