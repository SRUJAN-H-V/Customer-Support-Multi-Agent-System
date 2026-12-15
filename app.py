
"""ProductCare AI - Local supervisor workspace."""

import os
import re
import json

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from html import escape
from pathlib import Path
from urllib.parse import quote

import requests
import streamlit as st
import altair as alt
import pandas as pd

from dotenv import load_dotenv


load_dotenv()


# ============================================================
# CONFIGURATION
# ============================================================

API = os.getenv(
    "PRODUCTCARE_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

N8N = os.getenv(
    "PRODUCTCARE_N8N_URL",
    "http://localhost:5678/webhook"
).rstrip("/")

TIMEOUT = 900

PAGES = [
    "Overview",
    "New Enquiry",
    "All Enquiries",
    "Review Queue",
    "System Status"
]

ICONS = [
    "dashboard",
    "add_comment",
    "inbox",
    "fact_check",
    "monitor_heart"
]

SERVICES = {
    "FastAPI": API + "/health",

    "n8n": N8N.split("/webhook")[0] + "/healthz",

    "Ollama": os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434"
    ).rstrip("/") + "/api/tags",

    "A2A specialist": (
        f"http://{os.getenv('A2A_HOST', '127.0.0.1')}:"
        f"{os.getenv('A2A_PORT', '8001')}"
        "/.well-known/agent-card.json"
    )
}

COLORS = {
    "PASS": "#087F5B",
    "APPROVED": "#087F5B",
    "SENT": "#087F5B",
    "PENDING": "#A16207",
    "ESCALATE": "#A16207",
    "REJECTED": "#B42318",
    "FAILED": "#B42318",
    "SENDING": "#3454D1",
    "NOT_SENT": "#64748B"
}

LABELS = {
    "PASS": "Validated",
    "ESCALATE": "Escalated",
    "APPROVED": "Approved",
    "PENDING": "Pending",
    "REJECTED": "Rejected",
    "SENT": "Sent",
    "FAILED": "Failed",
    "SENDING": "Sending",
    "NOT_SENT": "Not sent"
}


# ============================================================
# API CLIENT
# ============================================================

def call(method, url, payload=None, timeout=20):

    try:

        response = requests.request(
            method,
            url,
            json=payload,
            timeout=timeout
        )

        if not response.ok:

            try:
                body = response.json()

                detail = (
                    body.get(
                        "detail",
                        body.get("message", body)
                    )
                    if isinstance(body, dict)
                    else body
                )

            except ValueError:
                detail = response.text

            raise RuntimeError(
                f"HTTP {response.status_code}: {detail}"
            )

        return response.json()

    except requests.exceptions.Timeout as exc:

        raise RuntimeError(
            "Request timed out. Check stored enquiries "
            "and n8n executions before retrying; "
            "the operation may still complete."
        ) from exc

    except requests.exceptions.RequestException as exc:

        raise RuntimeError(
            f"Connection error: {exc}"
        ) from exc

    except ValueError as exc:

        raise RuntimeError(
            "Service returned an invalid JSON response."
        ) from exc


def records():

    data = call("GET", API + "/enquiries")

    if isinstance(data, list):
        return data

    if isinstance(data, dict):

        for key in (
            "enquiries", "data", "items", "value"
        ):

            if isinstance(data.get(key), list):
                return data[key]

    raise RuntimeError(
        "Unexpected enquiry list format."
    )


def fetch_item(enquiry_id):

    return call(
        "GET",
        API + "/enquiries/" +
        quote(str(enquiry_id), safe="")
    )


def snapshot(item):

    value = item.get("workflow_result", {})

    if isinstance(value, str):

        try:
            value = json.loads(value)

        except ValueError:
            return {}

    return value if isinstance(value, dict) else {}


# ============================================================
# SYSTEM HEALTH
# ============================================================

def probe(pair):

    name, url = pair

    try:

        response = requests.get(url, timeout=3)

        if not response.ok:

            return name, (
                "Warning",
                f"HTTP {response.status_code}"
            )

        try:
            data = response.json()

        except ValueError:

            return name, (
                "Warning",
                "Endpoint returned non-JSON content"
            )

        if not isinstance(data, dict):

            return name, (
                "Warning",
                "Unexpected health response"
            )

        if name == "FastAPI":

            if data.get("status") != "healthy":

                return name, (
                    "Warning",
                    "Health response not healthy"
                )

        if name == "Ollama":

            models = {
                model.get("name") or model.get("model")
                for model in data.get("models", [])
                if isinstance(model, dict)
            }

            required_models = [
                os.getenv("OLLAMA_MODEL", "gemma3:4b"),
                os.getenv(
                    "EMBEDDING_MODEL",
                    "nomic-embed-text"
                )
            ]

            missing = [
                model for model in required_models
                if model not in models
                and model + ":latest" not in models
            ]

            if missing:

                return name, (
                    "Warning",
                    "Missing configured model(s): "
                    + ", ".join(missing)
                )

        if name == "A2A specialist":

            if not data.get("name"):

                return name, (
                    "Warning",
                    "Agent Card missing name"
                )

        if name == "n8n":

            if data.get("status") != "ok":

                return name, (
                    "Warning",
                    "Unexpected health status"
                )

        return name, (
            "Connected",
            "Health endpoint responded"
        )

    except requests.RequestException:

        return name, (
            "Unavailable",
            "Connection failed or timed out"
        )


@st.cache_data(ttl=20, show_spinner=False)
def health():

    with ThreadPoolExecutor(max_workers=4) as pool:

        return dict(
            pool.map(probe, SERVICES.items())
        )


# ============================================================
# REUSABLE UI COMPONENTS
# ============================================================

def esc(value):

    return escape(
        str(value if value is not None else "—")
    )


def icon(name):

    paths = {

        "inbox": (
            '<rect x="3" y="4" width="18" '
            'height="16" rx="3"/>'
            '<path d="M3 13h5l2 3h4l2-3h5"/>'
        ),

        "clock": (
            '<circle cx="12" cy="12" r="9"/>'
            '<path d="M12 7v5l3 2"/>'
        ),

        "check": (
            '<circle cx="12" cy="12" r="9"/>'
            '<path d="m8 12 3 3 5-6"/>'
        ),

        "shield": (
            '<path d="m12 3 8 3v6c0 5-8 9-8 9'
            's-8-4-8-9V6z"/>'
            '<path d="M12 8v5m0 3h.01"/>'
        ),

        "brand": (
            '<path d="M4 14v-3a8 8 0 0 1 16 0v3'
            'M4 13h3v6H4zm13 0h3v6h-3z'
            'M17 19c0 2-2 2-5 2"/>'
        )
    }

    return (
        '<svg width="22" height="22" '
        'viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.7" '
        'stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true">'
        + paths.get(name, paths["inbox"])
        + "</svg>"
    )


def badge(value):

    color = COLORS.get(value, "#64748B")

    return (
        f'<span class="pc-badge" '
        f'style="color:{color};background:{color}12">'
        '<span class="pc-dot"></span>'
        f'{esc(LABELS.get(value, value or "Unknown"))}'
        '</span>'
    )


def heading(title, subtitle):

    left, right = st.columns(
        [5, 1],
        vertical_alignment="center"
    )

    with left:

        st.markdown(
            f'<div class="pc-kicker">'
            f'WORKSPACE / {esc(title.upper())}</div>'
            f'<h1 class="pc-title">{esc(title)}</h1>'
            f'<p class="pc-sub">{esc(subtitle)}</p>',
            unsafe_allow_html=True
        )

    with right:

        st.caption(
            datetime.now().strftime("%d %b %Y")
        )

        if st.button(
            "Refresh",
            icon=":material/refresh:",
            key="refresh_" + title,
            use_container_width=True
        ):

            health.clear()
            st.rerun()


def empty(title, message):

    st.markdown(
        f'<div class="pc-empty">'
        f'{icon("inbox")}'
        f'<h3>{esc(title)}</h3>'
        f'<p>{esc(message)}</p>'
        '</div>',
        unsafe_allow_html=True
    )


def text_block(title, value):

    st.markdown(
        f'<div class="pc-label">{esc(title)}</div>'
        f'<div class="pc-text">'
        f'{esc(value or "Not recorded")}</div>',
        unsafe_allow_html=True
    )


def table(rows):

    if not rows:

        empty(
            "No enquiries",
            "New customer requests will appear here."
        )

        return

    headers = [
        "Customer",
        "Enquiry",
        "Category",
        "AI decision",
        "Approval",
        "Email"
    ]

    html = (
        '<div class="pc-table-wrap">'
        '<table class="pc-table">'
        '<thead><tr>'
        + "".join(f"<th>{x}</th>" for x in headers)
        + "</tr></thead><tbody>"
    )

    for item in rows:

        html += (
            "<tr>"
            "<td><strong>"
            + esc(item.get("customer_name"))
            + "</strong></td>"
            '<td class="pc-query">'
            + esc(item.get("query"))
            + "</td><td>"
            + esc(item.get("category"))
            + "</td>"
            + "".join(
                "<td>" + badge(item.get(key)) + "</td>"
                for key in (
                    "ai_status",
                    "approval_status",
                    "email_status"
                )
            )
            + "</tr>"
        )

    st.markdown(
        html + "</tbody></table></div>",
        unsafe_allow_html=True
    )


# ============================================================
# ANALYTICS CHARTS
# ============================================================

def chart(rows, field, donut=False):

    counts = Counter(
        str(row.get(field) or "UNKNOWN")
        for row in rows
    )

    if not counts:

        empty(
            "No activity yet",
            "Charts update when enquiries are stored."
        )

        return

    df = pd.DataFrame([
        {
            "Status": LABELS.get(key, key.title()),
            "Count": value
        }
        for key, value in counts.items()
    ])

    base = alt.Chart(df).encode(
        tooltip=["Status:N", "Count:Q"]
    )

    if donut:

        graph = base.mark_arc(
            innerRadius=55,
            outerRadius=85,
            cornerRadius=4
        ).encode(

            theta="Count:Q",

            color=alt.Color(
                "Status:N",

                scale=alt.Scale(
                    range=[
                        "#4F46E5",
                        "#0D9488",
                        "#EAB308",
                        "#94A3B8",
                        "#E05252"
                    ]
                ),

                legend=alt.Legend(
                    orient="bottom",
                    title=None
                )
            )
        )

    else:

        graph = base.mark_bar(
            cornerRadiusEnd=5,
            size=22,
            color="#6366F1"
        ).encode(

            x=alt.X(
                "Count:Q",
                title=None,
                axis=alt.Axis(tickMinStep=1)
            ),

            y=alt.Y(
                "Status:N",
                sort="-x",
                title=None
            )
        )

    st.altair_chart(
        graph.properties(height=220)
        .configure_view(strokeWidth=0),
        use_container_width=True
    )


def activity(rows):

    counts = Counter()

    for row in rows:

        try:

            day = datetime.fromisoformat(
                row["created_at"].replace(
                    "Z", "+00:00"
                )
            ).astimezone().date().isoformat()

            counts[day] += 1

        except (
            KeyError,
            ValueError,
            TypeError,
            AttributeError
        ):

            continue

    if not counts:

        empty(
            "No dated activity",
            "Recorded creation dates will appear here."
        )

        return

    df = pd.DataFrame([
        {
            "Date": day,
            "Enquiries": count
        }
        for day, count in sorted(counts.items())
    ])

    graph = alt.Chart(df).mark_line(
        point=True,
        color="#4F46E5",
        strokeWidth=3
    ).encode(

        x=alt.X("Date:T", title=None),

        y=alt.Y(
            "Enquiries:Q",
            axis=alt.Axis(tickMinStep=1),
            title=None
        ),

        tooltip=["Date:T", "Enquiries:Q"]

    ).properties(
        height=220

    ).configure_view(
        strokeWidth=0
    )

    st.altair_chart(
        graph,
        use_container_width=True
    )


# ============================================================
# PAGE 1 - OVERVIEW
# ============================================================

def overview(rows):

    heading(
        "Welcome to ProductCare AI",
        "Monitor your support operations, "
        "review decisions and email activity."
    )

    metrics = [

        (
            "Total enquiries",
            len(rows),
            "All stored requests",
            "inbox"
        ),

        (
            "Pending review",
            sum(
                x.get("approval_status") == "PENDING"
                for x in rows
            ),
            "Awaiting supervisor action",
            "clock"
        ),

        (
            "Approved enquiries",
            sum(
                x.get("approval_status") == "APPROVED"
                for x in rows
            ),
            "Human-approved responses",
            "check"
        ),

        (
            "Escalated enquiries",
            sum(
                x.get("ai_status") == "ESCALATE"
                for x in rows
            ),
            "Flagged by AI validation",
            "shield"
        )
    ]

    for col, metric in zip(st.columns(4), metrics):

        label, value, desc, symbol = metric

        with col:

            st.markdown(
                '<div class="pc-metric">'
                '<div class="pc-metric-icon">'
                f'{icon(symbol)}</div>'
                f'<div class="pc-label">{label}</div>'
                f'<div class="pc-number">{value}</div>'
                f'<div class="pc-muted">{desc}</div>'
                '</div>',
                unsafe_allow_html=True
            )

    st.markdown("### Operations analytics")

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.markdown("**Enquiry categories**")

            chart(rows, "category")

        with st.container(border=True):

            st.markdown("**Approval distribution**")

            chart(
                rows,
                "approval_status",
                donut=True
            )

    with right:

        with st.container(border=True):

            st.markdown("**Email submission status**")

            chart(
                rows,
                "email_status",
                donut=True
            )

            st.caption(
                "Sent means SMTP submission recorded, "
                "not verified inbox receipt."
            )

        with st.container(border=True):

            st.markdown("**Enquiry activity**")

            activity(rows)

    st.markdown("### Recent enquiries")

    recent = sorted(
        rows,
        key=lambda x: x.get("created_at") or "",
        reverse=True
    )[:10]

    table(recent)


# ============================================================
# ENQUIRY DETAILS
# ============================================================

def diagnostic_report(state):

    triage = state.get("triage") or {}
    diagnosis = state.get("diagnosis") or {}

    if not isinstance(triage, dict):
        triage = {}

    if not isinstance(diagnosis, dict):
        diagnosis = {}

    if not triage and not diagnosis:

        st.caption(
            "No structured diagnostic report is available "
            "for this enquiry."
        )

        return

    st.markdown("### Product diagnostic report")

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:

            st.caption("Product")
            st.write(
                triage.get("product", "Not specified")
            )

            st.caption("Issue type")
            st.write(
                str(
                    triage.get("issue_type", "Unknown")
                ).replace("_", " ").title()
            )

        with col2:

            st.caption("Severity")
            severity = triage.get("severity", "UNKNOWN")

            if severity == "HIGH":
                st.error("HIGH")
            elif severity == "MEDIUM":
                st.warning("MEDIUM")
            elif severity == "LOW":
                st.success("LOW")
            else:
                st.info(str(severity))

            st.caption("Resolution status")

            st.write(
                str(
                    diagnosis.get(
                        "resolution_status",
                        "Not available"
                    )
                ).replace("_", " ").title()
            )

        st.markdown("**Reported symptoms**")

        symptoms = triage.get("symptoms") or []

        if symptoms:

            for symptom in symptoms:
                st.text(str(symptom))

        else:

            st.caption("No physical or functional symptoms reported.")

        col1, col2 = st.columns(2)

        with col1:

            st.caption("Warranty requested")

            st.write(
                "Yes" if triage.get(
                    "warranty_requested"
                ) else "No"
            )

        with col2:

            st.caption("Replacement requested")

            st.write(
                "Yes" if triage.get(
                    "replacement_requested"
                ) else "No"
            )

    if not diagnosis:
        return

    with st.expander(
        "Troubleshooting and warranty assessment",
        expanded=True
    ):

        text_block(
            "Issue summary",
            diagnosis.get("issue_summary")
        )

        st.markdown("**Possible causes**")

        causes = diagnosis.get("possible_causes") or []

        if causes:

            for cause in causes:
                st.text(str(cause))

        else:

            st.caption("No supported technical cause established.")

        st.markdown("**Recommended troubleshooting steps**")

        steps = diagnosis.get(
            "troubleshooting_steps"
        ) or []

        if steps:

            for index, step in enumerate(steps, 1):
                st.text(f"{index}. {step}")

        else:

            st.caption("No troubleshooting steps recorded.")

        text_block(
            "Warranty assessment",
            diagnosis.get("warranty_assessment")
        )

        if diagnosis.get("inspection_required"):

            st.warning(
                "Inspection indicated by the AI diagnostic report. "
                "Check policy findings for applicable conditions."
            )

        st.markdown("**Diagnostic citations**")

        citations = diagnosis.get("citations") or []

        if citations:

            for citation in citations:
                st.text(str(citation))

        else:

            st.caption("No diagnostic citations recorded.")

        st.caption(
            "This is the initial AI diagnostic report. "
            "It may contain inaccuracies and is not the "
            "approved customer response."
        )


def response_comparison(state):

    review = state.get("review") or {}

    if not isinstance(review, dict):
        review = {}

    draft = state.get("draft_response")
    corrected = review.get("final_response")

    if not draft and not corrected:
        return

    st.markdown("### Response verification")

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.markdown("**Original AI draft**")

            st.text(
                str(draft or "Not available")
            )

            st.caption("Before policy review")

    with right:

        with st.container(border=True):

            st.markdown("**Policy-reviewed response**")

            st.text(
                str(corrected or "Not available")
            )

            st.caption(
                "Reviewer output, subject to final validation"
            )

    violations = review.get("violations") or []

    if violations:

        st.markdown("**Policy violations and reviewer findings**")

        for violation in violations:

            st.warning(str(violation))

    else:

        st.caption("No policy violations recorded.")

    st.caption(
        "The prepared response displayed above is the final "
        "workflow output. Reviewer output is not automatically "
        "approved for email delivery."
    )


def details(item):

    state = snapshot(item)

    review = state.get("review") or {}
    a2a = state.get("a2a_analysis") or {}

    if not isinstance(review, dict):
        review = {}

    if not isinstance(a2a, dict):
        a2a = {}

    st.markdown(
        '<div class="pc-status-row">'
        + "".join(
            badge(item.get(key))
            for key in (
                "ai_status",
                "approval_status",
                "email_status"
            )
        )
        + "</div>",
        unsafe_allow_html=True
    )

    st.caption(
        f"{item.get('customer_name', '—')} · "
        f"{item.get('customer_email', '—')} · "
        f"{item.get('category', '—')}"
    )

    st.caption(
        "Enquiry ID: "
        + str(item.get("enquiry_id", "—"))
    )

    if item.get("created_at"):

        st.caption(
            "Created: " + item["created_at"]
        )

    with st.container(border=True):

        text_block(
            "Customer enquiry",
            item.get("query")
        )

        text_block(
            "Prepared response — "
            "subject to supervisor decision",
            item.get("final_response")
        )

    if item.get("email_status") == "SENT":

        st.caption(
            "SMTP submission recorded; inbox delivery "
            "is not independently verified."
        )

    if item.get("reviewer_name"):

        with st.container(border=True):

            text_block(
                "Recorded reviewer",
                item.get("reviewer_name")
            )

            text_block(
                "Decision comments",
                item.get("reviewer_comments")
            )

            st.caption(
                str(item.get("reviewed_at") or "")
            )

    conflicts = state.get("conflicts") or []
    errors = state.get("validation_errors") or []

    if (
        conflicts
        or errors
        or item.get("ai_status") == "ESCALATE"
    ):

        st.warning(
            "Escalated enquiry: inspect all findings "
            "before deciding whether to release "
            "the prepared response."
        )

    diagnostic_report(state)

    response_comparison(state)

    tabs = st.tabs([
        "Evidence & citations",
        "Policy & A2A",
        "Execution path",
        "Validation"
    ])

    with tabs[0]:

        sources = [

            (
                "Retrieved sources",
                state.get("sources")
            ),

            (
                "Reviewer citations",
                review.get("citations")
            ),

            (
                "A2A citations",
                a2a.get("citations")
            )
        ]

        for label, values in sources:

            st.markdown("**" + label + "**")

            if values:

                for value in values:
                    st.text(str(value))

            else:

                st.caption("None recorded.")

        text_block(
            "Retrieved evidence",
            state.get("evidence")
        )

    with tabs[1]:

        text_block(
            "Troubleshooting Agent draft",
            state.get("draft_response")
        )

        st.markdown("**Policy reviewer findings**")

        st.json(review, expanded=True)

        st.markdown("**Independent A2A analysis**")

        st.json(a2a, expanded=True)

    with tabs[2]:

        path = state.get("execution_path") or []

        if not path:

            st.caption("No execution path recorded.")

        for index, step in enumerate(path, 1):

            st.markdown(
                '<div class="pc-step">'
                f'<span>{index:02d}</span>'
                f'{esc(step)}</div>',
                unsafe_allow_html=True
            )

        st.caption(
            "Recorded historical workflow path, "
            "not live progress."
        )

    with tabs[3]:

        for label, values in [
            ("Detected conflicts", conflicts),
            ("Validation errors", errors)
        ]:

            st.markdown("**" + label + "**")

            if values:

                for value in values:
                    st.warning(str(value))

            else:

                st.caption("None recorded.")

        st.caption(
            "Validation is not a guarantee "
            "of semantic accuracy."
        )


# ============================================================
# PAGE 2 - NEW ENQUIRY
# ============================================================

def new_enquiry():

    heading(
        "New enquiry",
        "Create a customer request and submit it "
        "to the AI support pipeline."
    )

    left, right = st.columns([3, 2])

    with left:

        with st.container(border=True):

            st.markdown("### Customer information")

            with st.form(
                "new",
                clear_on_submit=False
            ):

                name = st.text_input(
                    "Full name",
                    max_chars=100,
                    placeholder="Customer name"
                )

                email = st.text_input(
                    "Email address",
                    placeholder="customer@example.com"
                )

                st.caption(
                    "Category is assigned automatically "
                    "by the Triage Agent."
                )

                query = st.text_area(
                    "Customer enquiry",
                    height=180,
                    max_chars=2000,
                    placeholder=(
                        "Describe the issue or question..."
                    )
                )

                submit = st.form_submit_button(
                    "Process enquiry",
                    type="primary",
                    use_container_width=True
                )

            if submit:

                if (
                    not name.strip()
                    or len(query.strip()) < 3
                    or not re.fullmatch(
                        r"[^@\s]+@[^@\s]+\.[^@\s]+",
                        email.strip()
                    )
                ):

                    st.error(
                        "Enter a customer name, valid email "
                        "and enquiry of at least "
                        "three characters."
                    )

                else:

                    try:

                        with st.spinner(
                            "Processing enquiry through n8n "
                            "and AI agents. Waiting for "
                            "backend response..."
                        ):

                            result = call(

                                "POST",

                                N8N + "/productcare-enquiry",

                                {
                                    "customer_name": name.strip(),
                                    "customer_email": email.strip(),
                                    "query": query.strip()
                                },

                                TIMEOUT
                            )

                        st.session_state["last_id"] = (
                            result["enquiry_id"]
                        )

                        st.success(
                            "Enquiry created. Check the "
                            "recorded status below."
                        )

                    except (
                        RuntimeError,
                        KeyError,
                        TypeError
                    ) as exc:

                        st.error(str(exc))

        if st.session_state.get("last_id"):

            st.markdown("### Last submitted enquiry")

            try:

                details(
                    fetch_item(
                        st.session_state["last_id"]
                    )
                )

            except RuntimeError as exc:

                st.error(str(exc))

    with right:

        with st.container(border=True):

            st.markdown("### AI processing pipeline")

            st.caption(
                "Workflow stages · "
                "not a live progress tracker"
            )

            stages = [

                (
                    "Product triage",
                    "Identify product, symptoms and severity"
                ),

                (
                    "RAG knowledge retrieval",
                    "Find relevant document passages"
                ),

                (
                    "Troubleshooting Agent",
                    "Generate diagnosis and troubleshooting steps"
                ),

                (
                    "Independent A2A specialist",
                    "Independent policy assessment"
                ),

                (
                    "Policy review",
                    "Validate citations and flag conflicts"
                ),

                (
                    "Human approval",
                    "Supervisor reviews the response"
                ),

                (
                    "Email delivery",
                    "Release only after approval"
                )
            ]

            for index, (name, desc) in enumerate(
                stages, 1
            ):

                st.markdown(
                    '<div class="pc-step">'
                    f'<span>{index:02d}</span>'
                    '<div>'
                    f'<strong>{name}</strong>'
                    f'<small>{desc}</small>'
                    '</div></div>',
                    unsafe_allow_html=True
                )

            st.info(
                "No email is sent during enquiry creation."
            )


# ============================================================
# SUPERVISOR ACTIONS
# ============================================================

def actions(item):

    selected = item["enquiry_id"]

    if item.get("approval_status") == "PENDING":

        with st.container(border=True):

            st.markdown("### Supervisor decision")

            st.caption(
                "Approval releases the prepared response "
                "via n8n. Rejection prevents email delivery."
            )

            with st.form("decision_" + selected):

                reviewer = st.text_input(
                    "Reviewer name",
                    max_chars=100
                )

                comments = st.text_area(
                    "Decision comments",
                    placeholder=(
                        "Record the reason for your decision"
                    )
                )

                confirm = st.checkbox(
                    "I have reviewed the prepared response "
                    "and evidence and confirm my decision."
                )

                left, right = st.columns(2)

                approve = left.form_submit_button(
                    "Approve & Send Email",
                    type="primary",
                    use_container_width=True
                )

                reject = right.form_submit_button(
                    "Reject",
                    use_container_width=True
                )

            if approve or reject:

                if not reviewer.strip() or not confirm:

                    st.error(
                        "Reviewer name and confirmation "
                        "are required."
                    )

                else:

                    try:

                        with st.spinner(
                            "Recording decision and "
                            "awaiting n8n response..."
                        ):

                            result = call(

                                "POST",

                                N8N + "/productcare-approval",

                                {
                                    "enquiry_id": selected,

                                    "decision": (
                                        "APPROVED"
                                        if approve
                                        else "REJECTED"
                                    ),

                                    "reviewer_name": (
                                        reviewer.strip()
                                    ),

                                    "reviewer_comments": (
                                        comments.strip()
                                    )
                                },

                                TIMEOUT
                            )

                        st.session_state["notice"] = (
                            "Decision webhook returned. "
                            "Email status: "
                            + str(
                                result.get(
                                    "email_status",
                                    "Check record"
                                )
                            )
                        )

                        st.rerun()

                    except RuntimeError as exc:

                        st.error(str(exc))

                        st.info(
                            "A decision may already be "
                            "recorded. Refresh before "
                            "repeating any action."
                        )

    elif (
        item.get("approval_status") == "APPROVED"

        and item.get("email_status") in (
            "FAILED",
            "NOT_SENT"
        )
    ):

        with st.container(border=True):

            st.markdown("### Email recovery")

            st.caption(
                "Retry the existing approved response "
                "without repeating AI processing."
            )

            if st.button(
                "Retry email delivery",
                type="primary",
                key="retry_" + selected,
                icon=":material/refresh:"
            ):

                try:

                    with st.spinner(
                        "Waiting for email retry response..."
                    ):

                        result = call(

                            "POST",

                            N8N + "/productcare-email-retry",

                            {
                                "enquiry_id": selected
                            },

                            TIMEOUT
                        )

                    st.session_state["notice"] = (
                        "Retry webhook returned. "
                        "Email status: "
                        + str(
                            result.get(
                                "email_status",
                                "Check record"
                            )
                        )
                    )

                    st.rerun()

                except RuntimeError as exc:

                    st.error(str(exc))

                    st.info(
                        "Refresh the record before "
                        "retrying again."
                    )


# ============================================================
# PAGES 3 & 4 - ALL ENQUIRIES AND REVIEW QUEUE
# ============================================================

def manage(rows, queue=False):

    heading(

        "Review queue" if queue else "All enquiries",

        (
            "Inspect evidence and make human decisions."
            if queue
            else
            "Search, filter and track every support request."
        )
    )

    if queue:

        rows = [
            item for item in rows
            if item.get("approval_status") == "PENDING"
        ]

    prefix = "queue" if queue else "all"

    left, middle, right = st.columns([3, 2, 2])

    search = left.text_input(
        "Search enquiries",
        placeholder="Name, email, question or ID",
        key=prefix + "_search"
    )

    status = middle.selectbox(
        "Approval status",
        ["All", "PENDING", "APPROVED", "REJECTED"],
        disabled=queue,
        key=prefix + "_status"
    )

    category = right.selectbox(

        "Category",

        ["All"] + sorted({

            str(item.get("category") or "UNKNOWN")

            for item in rows
        }),

        key=prefix + "_category"
    )

    candidates = [

        item for item in rows

        if (
            queue
            or status == "All"
            or item.get("approval_status") == status
        )

        and (
            category == "All"

            or str(
                item.get("category") or "UNKNOWN"
            ) == category
        )

        and search.lower() in " ".join(

            str(item.get(key, ""))

            for key in (
                "query",
                "customer_name",
                "customer_email",
                "enquiry_id",
                "category"
            )

        ).lower()
    ]

    st.caption(
        f"{len(candidates)} matching enquiries"
    )

    if not candidates:

        empty(

            (
                "Queue is clear"
                if queue and not rows
                else "No matching enquiries"
            ),

            "Try adjusting your filters "
            "or submit a new enquiry."
        )

        return

    lookup = {
        item["enquiry_id"]: item
        for item in candidates
    }

    if not queue:

        table(candidates[:25])

        st.caption(
            "Showing up to 25 rows above; "
            "the selector includes all matching records."
        )

    left, right = st.columns([1, 3])

    with left:

        with st.container(border=True):

            st.markdown("**Select a request**")

            selected = st.selectbox(

                "Enquiry",

                list(lookup),

                format_func=lambda key: (
                    f"{lookup[key].get('customer_name', '')}"
                    " · "
                    f"{str(lookup[key].get('query', ''))[:80]}"
                    " · "
                    f"{key[:8]}"
                ),

                key=prefix + "_selected"
            )

            st.markdown(

                badge(
                    lookup[selected].get("ai_status")
                )

                + " "

                + badge(
                    lookup[selected].get("approval_status")
                ),

                unsafe_allow_html=True
            )

    with right:

        try:

            item = fetch_item(selected)

        except RuntimeError as exc:

            st.error(str(exc))

            return

        details(item)

        actions(item)


# ============================================================
# PAGE 5 - SYSTEM STATUS
# ============================================================

def system_status(statuses):

    heading(
        "System status",
        "Live connectivity diagnostics "
        "for the local service stack."
    )

    columns = (
        list(st.columns(2))
        + list(st.columns(2))
    )

    for column, entry in zip(
        columns, statuses.items()
    ):

        name, (status, desc) = entry

        with column:

            with st.container(border=True):

                st.markdown("**" + name + "**")

                color = {

                    "Connected": "#087F5B",

                    "Warning": "#A16207",

                    "Unavailable": "#B42318"

                }[status]

                st.markdown(
                    f'<div class="pc-health" '
                    f'style="color:{color}">'
                    '<span class="pc-dot"></span>'
                    f'{status}</div>',
                    unsafe_allow_html=True
                )

                st.caption(desc)

    with st.expander(
        "Service endpoints",
        expanded=True
    ):

        for name, url in SERVICES.items():

            st.markdown("**" + name + "**")

            st.code(url, language=None)

    st.info(
        "Connected means the health endpoint responded. "
        "It does not prove AI inference, workflow "
        "publication, database integrity or SMTP delivery. "
        "Ollama model presence is checked separately."
    )


# ============================================================
# MAIN APPLICATION AND SIDEBAR
# ============================================================

def main():

    st.set_page_config(

        page_title="ProductCare AI",

        layout="wide",

        initial_sidebar_state="expanded"
    )

    css = Path(__file__).with_name(
        "productcare.css"
    )

    if css.exists():

        st.markdown(
            "<style>"
            + css.read_text(encoding="utf-8")
            + "</style>",
            unsafe_allow_html=True
        )

    statuses = health()

    with st.sidebar:

        st.markdown(
            '<div class="pc-brand">'
            '<div class="pc-logo">'
            + icon("brand")
            + '</div><div>'
            '<strong>ProductCare AI</strong>'
            '<small>SUPPORT OPERATIONS</small>'
            '</div></div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="pc-sidebar-label">'
            'WORKSPACE</div>',
            unsafe_allow_html=True
        )

        if "page" not in st.session_state:

            st.session_state["page"] = "Overview"

        for page, symbol in zip(PAGES, ICONS):

            if st.button(

                page,

                icon=f":material/{symbol}:",

                key="nav_" + page,

                type=(
                    "primary"
                    if st.session_state["page"] == page
                    else "secondary"
                ),

                use_container_width=True
            ):

                st.session_state["page"] = page

                st.rerun()

        st.divider()

        st.markdown(
            '<div class="pc-sidebar-label">'
            'SERVICE CONNECTIVITY</div>',
            unsafe_allow_html=True
        )

        for name in (
            "FastAPI",
            "n8n",
            "Ollama"
        ):

            status, _ = statuses[name]

            color = {

                "Connected": "#34D399",

                "Warning": "#FBBF24",

                "Unavailable": "#FB7185"

            }[status]

            st.markdown(
                '<div class="pc-side-health">'
                f'<span>{name}</span>'
                f'<span style="color:{color}">'
                '<i class="pc-dot"></i>'
                f'{status}</span></div>',
                unsafe_allow_html=True
            )

        st.divider()

        st.markdown(
            '<div class="pc-profile">'
            '<div class="pc-avatar">S</div>'
            '<div><strong>Supervisor</strong>'
            '<small>Local workspace · No login</small>'
            '</div></div>',
            unsafe_allow_html=True
        )

    if "notice" in st.session_state:

        st.info(
            st.session_state.pop("notice")
        )

    page = st.session_state["page"]

    if page == "New Enquiry":

        new_enquiry()

        return

    if page == "System Status":

        system_status(statuses)

        return

    try:

        rows = records()

    except RuntimeError as exc:

        heading(page, "Live workspace data")

        st.error(str(exc))

        empty(
            "Data unavailable",
            "Start FastAPI or check the configured "
            "API URL, then refresh."
        )

        return

    if page == "Overview":

        overview(rows)

    else:

        manage(
            rows,
            page == "Review Queue"
        )


if __name__ == "__main__":

    main()
