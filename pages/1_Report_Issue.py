import streamlit as st
from PIL import Image

import storage
from complaint_logic import build_letter
from shared import get_analyzer
from style import apply_style

st.set_page_config(
    page_title="Report Issue | UniAssist",
    page_icon="🚨",
    layout="wide",
)

apply_style()


def show_analysis(res):
    st.subheader("Analysis Summary")

    c1, c2, c3 = st.columns(3)
    c1.metric("Category", res["category"])
    c2.metric("Department", res["department"])
    c3.metric("Location", res["location"])

    if res.get("needs_review"):
        st.warning(
            "Low certainty detected. A staff member will review this ticket."
        )

    vis = res.get("vision")
    if vis:
        st.image(
            vis["annotated"],
            caption="YOLO Object Detections",
            width="stretch",
        )
        if vis.get("issues"):
            for issue in vis["issues"]:
                st.caption(f"🎯 Detected: **{issue.get('issue_type', issue.get('label'))}** ({issue.get('source', 'YOLO')} • {issue.get('confidence', 0)*100:.0f}%)")
        elif not vis.get("notes"):
            st.caption("ℹ️ No specific object identified in photo; classified using description.")


st.header("Report a Campus Issue")

text = st.text_area(
    "Describe the problem",
    placeholder="e.g. There is garbage near the library",
)

file = st.file_uploader(
    "Upload a photo (optional)",
    type=["png", "jpg", "jpeg"],
)

location = st.text_input(
    "Campus location *",
    placeholder="e.g. L Block, 3rd Floor, Room 5",
)

if st.button("Analyze Issue", type="primary"):
    if not text.strip() and file is None:
        st.error("Enter a description, upload a photo, or both.")

    elif not location.strip():
        st.error("Please enter the campus location.")

    else:
        img = Image.open(file).copy() if file else None

        with st.spinner("Analyzing complaint..."):
            res = get_analyzer().analyze(
                text,
                img,
                location.strip(),
            )

        st.session_state.analysis = {
            "res": res,
            "image": res["vision"]["image"] if res.get("vision") else None,
        }

        st.session_state.pop("submitted_id", None)


a = st.session_state.get("analysis")

if a:
    show_analysis(a["res"])

    if st.session_state.get("submitted_id"):
        st.success(
            f"✅ Complaint submitted successfully. "
            f"Your ticket ID is **{st.session_state.submitted_id}**"
        )
        if st.button("File Another Complaint"):
            st.session_state.pop("analysis", None)
            st.session_state.pop("submitted_id", None)
            st.rerun()

    elif st.button("Submit Complaint", type="primary"):
        st.session_state.submitted_id = storage.add_complaint(
            a["res"],
            a["image"],
        )
        st.rerun()
