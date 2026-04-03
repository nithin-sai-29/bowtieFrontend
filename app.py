import streamlit as st
from dataclasses import dataclass, asdict
from typing import List
import uuid

st.set_page_config(page_title="Bowtie Diagram Builder", layout="wide")


# -----------------------------
# Data Models
# -----------------------------
@dataclass
class Recommendation:
    rec_id: str
    linked_type: str
    linked_name: str
    category: str
    text: str
    priority: str
    confidence: int
    state: str  # Pending, Applied, Rejected, Deferred, Finalized
    source: str = "AI/Pattern Mining"
    edited_text: str = ""
    rejection_reason: str = ""


# -----------------------------
# Session State Initialization
# -----------------------------
def init_state():
    defaults = {
        "hazard": "Chemical Leak",
        "top_event": "Release of Hazardous Chemical",
        "threats": ["Equipment Failure", "Human Error", "Pipeline Corrosion"],
        "consequences": ["Worker Injury", "Environmental Pollution", "Production Shutdown"],
        "preventive_barriers": ["Regular Equipment Inspection", "Operator Training"],
        "recovery_barriers": ["Emergency Shutdown System", "Spill Containment Plan"],
        "recommendations": [],
        "selected_rec": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_state()


# -----------------------------
# Helpers
# -----------------------------
def add_item(state_key: str, value: str):
    if value.strip():
        st.session_state[state_key].append(value.strip())


def remove_item(state_key: str, idx: int):
    st.session_state[state_key].pop(idx)


def seed_recommendations():
    if st.session_state.recommendations:
        return

    sample = [
        Recommendation(
            rec_id=str(uuid.uuid4())[:8],
            linked_type="Threat",
            linked_name="Pipeline Corrosion",
            category="Preventive Recommendation",
            text="Install real-time corrosion monitoring sensors.",
            priority="High",
            confidence=88,
            state="Pending",
        ),
        Recommendation(
            rec_id=str(uuid.uuid4())[:8],
            linked_type="Threat",
            linked_name="Equipment Failure",
            category="Preventive Recommendation",
            text="Increase preventive maintenance frequency for critical equipment.",
            priority="Medium",
            confidence=81,
            state="Pending",
        ),
        Recommendation(
            rec_id=str(uuid.uuid4())[:8],
            linked_type="Consequence",
            linked_name="Worker Injury",
            category="Recovery Recommendation",
            text="Create and drill an emergency response SOP for toxic release events.",
            priority="High",
            confidence=85,
            state="Pending",
        ),
        Recommendation(
            rec_id=str(uuid.uuid4())[:8],
            linked_type="Consequence",
            linked_name="Environmental Pollution",
            category="Missing Barrier Suggestion",
            text="Add secondary containment and automatic leak isolation controls.",
            priority="High",
            confidence=83,
            state="Pending",
        ),
    ]
    st.session_state.recommendations = [asdict(r) for r in sample]


def apply_recommendation(rec_id: str):
    for rec in st.session_state.recommendations:
        if rec["rec_id"] == rec_id:
            text_to_apply = rec["edited_text"].strip() if rec["edited_text"].strip() else rec["text"]

            if rec["category"] == "Preventive Recommendation":
                st.session_state.preventive_barriers.append(text_to_apply)
            else:
                st.session_state.recovery_barriers.append(text_to_apply)

            rec["state"] = "Applied"
            break


def update_rec_state(rec_id: str, new_state: str):
    for rec in st.session_state.recommendations:
        if rec["rec_id"] == rec_id:
            rec["state"] = new_state
            break


def get_badge_color(state: str):
    return {
        "Pending": "#facc15",
        "Applied": "#22c55e",
        "Rejected": "#ef4444",
        "Deferred": "#94a3b8",
        "Finalized": "#15803d",
    }.get(state, "#cbd5e1")


def rec_group(category: str, state_filter: str = "All") -> List[dict]:
    items = [r for r in st.session_state.recommendations if r["category"] == category]
    if state_filter != "All":
        items = [r for r in items if r["state"] == state_filter]
    return items


# -----------------------------
# Styles
# -----------------------------
st.markdown(
    """
    <style>
    .section-card {
        border: 1px solid #e5e7eb;
        border-radius: 14px;
        padding: 16px;
        background: #ffffff;
        margin-bottom: 12px;
    }
    .mini-card {
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 10px 12px;
        background: #fafafa;
        margin-bottom: 8px;
    }
    .box {
        border: 2px solid #d1d5db;
        border-radius: 14px;
        padding: 16px;
        text-align: center;
        font-weight: 600;
        background: #ffffff;
        margin-bottom: 10px;
    }
    .hazard { border-color: #eab308; background: #fef9c3; }
    .top-event { border-color: #ef4444; background: #fee2e2; }
    .threat { border-color: #f87171; background: #fff1f2; }
    .consq { border-color: #a855f7; background: #faf5ff; }
    .pb { border-color: #22c55e; background: #f0fdf4; }
    .rb { border-color: #3b82f6; background: #eff6ff; }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# Header
# -----------------------------
col_a, col_b = st.columns([3, 2])
with col_a:
    st.title("Bowtie Diagram Builder")
    st.caption("Interactive risk visualization with human-reviewed recommendations")
with col_b:
    top_btn1, top_btn2, top_btn3 = st.columns(3)
    with top_btn1:
        if st.button("Generate AI Suggestions", use_container_width=True):
            seed_recommendations()
    with top_btn2:
        if st.button("Reset Recommendations", use_container_width=True):
            st.session_state.recommendations = []
    with top_btn3:
        st.download_button(
            "Export Data",
            data=str(
                {
                    "hazard": st.session_state.hazard,
                    "top_event": st.session_state.top_event,
                    "threats": st.session_state.threats,
                    "consequences": st.session_state.consequences,
                    "preventive_barriers": st.session_state.preventive_barriers,
                    "recovery_barriers": st.session_state.recovery_barriers,
                    "recommendations": st.session_state.recommendations,
                }
            ),
            file_name="bowtie_data.txt",
            use_container_width=True,
        )

st.divider()


# -----------------------------
# Main Layout
# -----------------------------
left, center, right = st.columns([1.2, 2.2, 1.3], gap="large")


# -----------------------------
# Left Panel: Inputs
# -----------------------------
with left:
    st.markdown("### Inputs")

    st.session_state.hazard = st.text_input("Hazard", value=st.session_state.hazard)
    st.session_state.top_event = st.text_input("Top Event", value=st.session_state.top_event)

    st.markdown("#### Threats")
    new_threat = st.text_input("Add Threat", key="new_threat")
    if st.button("Add Threat", use_container_width=True):
        add_item("threats", new_threat)

    for i, item in enumerate(st.session_state.threats):
        c1, c2 = st.columns([5, 1])
        c1.markdown(f"- {item}")
        if c2.button("✕", key=f"del_threat_{i}"):
            remove_item("threats", i)
            st.rerun()

    st.markdown("#### Consequences")
    new_consq = st.text_input("Add Consequence", key="new_consq")
    if st.button("Add Consequence", use_container_width=True):
        add_item("consequences", new_consq)

    for i, item in enumerate(st.session_state.consequences):
        c1, c2 = st.columns([5, 1])
        c1.markdown(f"- {item}")
        if c2.button("✕", key=f"del_consq_{i}"):
            remove_item("consequences", i)
            st.rerun()

    st.markdown("#### Preventive Barriers")
    new_pb = st.text_input("Add Preventive Barrier", key="new_pb")
    if st.button("Add Preventive Barrier", use_container_width=True):
        add_item("preventive_barriers", new_pb)

    for i, item in enumerate(st.session_state.preventive_barriers):
        c1, c2 = st.columns([5, 1])
        c1.markdown(f"- {item}")
        if c2.button("✕", key=f"del_pb_{i}"):
            remove_item("preventive_barriers", i)
            st.rerun()

    st.markdown("#### Recovery Barriers")
    new_rb = st.text_input("Add Recovery Barrier", key="new_rb")
    if st.button("Add Recovery Barrier", use_container_width=True):
        add_item("recovery_barriers", new_rb)

    for i, item in enumerate(st.session_state.recovery_barriers):
        c1, c2 = st.columns([5, 1])
        c1.markdown(f"- {item}")
        if c2.button("✕", key=f"del_rb_{i}"):
            remove_item("recovery_barriers", i)
            st.rerun()


# -----------------------------
# Center Panel: Diagram View
# -----------------------------
with center:
    st.markdown("### Bowtie Diagram (Live Preview)")

    d1, d2, d3, d4, d5 = st.columns([1.5, 1.5, 1.3, 1.5, 1.5], gap="medium")

    with d3:
        st.markdown(f'<div class="box hazard">HAZARD<br><br>{st.session_state.hazard}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="box top-event">TOP EVENT<br><br>{st.session_state.top_event}</div>', unsafe_allow_html=True)

    with d1:
        st.markdown("**Threats**")
        for t in st.session_state.threats:
            st.markdown(f'<div class="box threat">{t}</div>', unsafe_allow_html=True)

    with d2:
        st.markdown("**Preventive Barriers**")
        for pb in st.session_state.preventive_barriers:
            st.markdown(f'<div class="box pb">{pb}</div>', unsafe_allow_html=True)

    with d4:
        st.markdown("**Recovery Barriers**")
        for rb in st.session_state.recovery_barriers:
            st.markdown(f'<div class="box rb">{rb}</div>', unsafe_allow_html=True)

    with d5:
        st.markdown("**Consequences**")
        for c in st.session_state.consequences:
            st.markdown(f'<div class="box consq">{c}</div>', unsafe_allow_html=True)

    st.markdown("#### Summary")
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Threats", len(st.session_state.threats))
    s2.metric("Consequences", len(st.session_state.consequences))
    s3.metric("Preventive Barriers", len(st.session_state.preventive_barriers))
    s4.metric("Recovery Barriers", len(st.session_state.recovery_barriers))


# -----------------------------
# Right Panel: Recommendations
# -----------------------------
with right:
    st.markdown("### Suggested Actions")
    filter_state = st.selectbox("Filter by State", ["All", "Pending", "Applied", "Rejected", "Deferred", "Finalized"])

    for category in [
        "Preventive Recommendation",
        "Recovery Recommendation",
        "Missing Barrier Suggestion",
    ]:
        items = rec_group(category, filter_state)
        if not items:
            continue

        st.markdown(f"**{category}**")
        for rec in items:
            badge = get_badge_color(rec["state"])
            st.markdown(
                f"""
                <div class="mini-card">
                    <b>{rec["linked_type"]}:</b> {rec["linked_name"]}<br>
                    <b>Recommendation:</b> {rec["edited_text"] if rec["edited_text"] else rec["text"]}<br>
                    <b>Priority:</b> {rec["priority"]} &nbsp;&nbsp; <b>Confidence:</b> {rec["confidence"]}%<br>
                    <span style="background:{badge}; color:white; padding:3px 8px; border-radius:8px; font-size:12px;">
                        {rec["state"]}
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            r1, r2, r3, r4 = st.columns(4)
            if r1.button("Apply", key=f"apply_{rec['rec_id']}"):
                apply_recommendation(rec["rec_id"])
                st.rerun()
            if r2.button("Defer", key=f"defer_{rec['rec_id']}"):
                update_rec_state(rec["rec_id"], "Deferred")
                st.rerun()
            if r3.button("Reject", key=f"reject_{rec['rec_id']}"):
                update_rec_state(rec["rec_id"], "Rejected")
                st.rerun()
            if r4.button("Finalize", key=f"final_{rec['rec_id']}"):
                update_rec_state(rec["rec_id"], "Finalized")
                st.rerun()

            edit_value = st.text_area(
                "Edit Recommendation",
                value=rec["edited_text"] if rec["edited_text"] else rec["text"],
                key=f"edit_{rec['rec_id']}",
                height=80,
            )
            for r in st.session_state.recommendations:
                if r["rec_id"] == rec["rec_id"]:
                    r["edited_text"] = edit_value


# -----------------------------
# Bottom: Lifecycle Summary
# -----------------------------
st.divider()
st.subheader("Recommendation Lifecycle Summary")

pending = len([r for r in st.session_state.recommendations if r["state"] == "Pending"])
applied = len([r for r in st.session_state.recommendations if r["state"] == "Applied"])
rejected = len([r for r in st.session_state.recommendations if r["state"] == "Rejected"])
deferred = len([r for r in st.session_state.recommendations if r["state"] == "Deferred"])
finalized = len([r for r in st.session_state.recommendations if r["state"] == "Finalized"])

l1, l2, l3, l4, l5 = st.columns(5)
l1.metric("Pending", pending)
l2.metric("Applied", applied)
l3.metric("Rejected", rejected)
l4.metric("Deferred", deferred)
l5.metric("Finalized", finalized)

st.info(
    "Recommended flow: Generate → Review → Apply/Edit/Reject/Defer → Finalize. "
    "Only applied recommendations are added to the Bowtie diagram."
)
