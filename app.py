"""EduSkill Resume Analyzer. Start with:  streamlit run app.py"""
import html
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from modules import database
from modules.analyzer import analyze
from modules.data import load_roles
from modules.parser import extract_text
from modules.report import build_report

st.set_page_config(page_title="EduSkill Resume Analyzer", layout="wide")
css = (Path(__file__).parent / "assets" / "style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>EduSkill Resume Analyzer</h1>'
            "<p>Score your resume, find skill gaps and plan what to learn next.</p></div>",
            unsafe_allow_html=True)


def login_page():
    login_tab, register_tab = st.tabs(["Login", "Register"])
    for tab, mode in ((login_tab, "Login"), (register_tab, "Register")):
        with tab, st.form(mode):
            email = st.text_input("Email").strip().lower()
            password = st.text_input("Password", type="password")
            if st.form_submit_button(mode):
                if "@" not in email or len(password) < 6:
                    st.error("Enter a valid email and a password of 6+ characters.")
                elif mode == "Register" and not database.register(email, password):
                    st.error("That email is already registered.")
                elif mode == "Login" and not database.login(email, password):
                    st.error("Wrong email or password.")
                else:
                    st.session_state.user = email
                    st.rerun()


def badges(items, kind):
    if not items:
        return st.write("None")
    st.markdown("".join(f'<span class="badge {kind}">{html.escape(i)}</span>' for i in items),
                unsafe_allow_html=True)


def show_result(filename, role, result):
    left, right = st.columns(2)
    with left:
        gauge = go.Figure(go.Indicator(mode="gauge+number", value=result["score"],
                                       title={"text": "Resume score"},
                                       gauge={"axis": {"range": [0, 100]},
                                              "bar": {"color": "#1f2a5c"}}))
        st.plotly_chart(gauge.update_layout(height=300))
    with right:
        frame = pd.DataFrame([(n, round(100 * p / m)) for n, (p, m) in result["breakdown"].items()],
                             columns=["Area", "Percent"])
        bar = px.bar(frame, x="Percent", y="Area", orientation="h", range_x=[0, 100],
                     title="Score breakdown")
        st.plotly_chart(bar.update_layout(height=300, yaxis={"autorange": "reversed", "title": None}))

    left, right = st.columns(2)
    with left:
        st.subheader("Skills found")
        badges(result["found"], "good")
        st.subheader("Skills to learn")
        badges(result["missing"], "gap")
        st.subheader("Suggestions")
        for tip in result["tips"] or ["No major issues found."]:
            st.write("- " + tip)
    with right:
        st.subheader("Predicted best-fit roles")
        st.dataframe(pd.DataFrame(result["predicted"]), hide_index=True)
        st.caption("Model trained on synthetic data. Use as a rough guide only.")
        st.subheader("Free learning resources")
        for course in result["courses"]:
            st.markdown(f"- [{course['title']}]({course['url']})")
        if not result["courses"]:
            st.write("You cover all listed skills.")

    match = result["match"]
    if match:
        st.subheader("Job description match")
        first, second = st.columns(2)
        first.metric("Keyword coverage", f"{match['coverage']}%")
        second.metric("Text similarity", f"{match['similarity']}%")
        st.write("Missing keywords: " + (", ".join(match["missing"]) or "None"))

    st.download_button("Download PDF report", build_report(filename, role, result),
                       file_name="eduskill_report.pdf", mime="application/pdf")


def main_page():
    user = st.session_state.user
    with st.sidebar:
        st.write(f"Signed in as {user}")
        page = st.radio("Menu", ["Analyze", "History"])
        if st.button("Logout"):
            st.session_state.clear()
            st.rerun()

    if page == "History":
        rows = database.history(user)
        if rows:
            st.dataframe(pd.DataFrame(rows, columns=["Date (UTC)", "File", "Role", "Score"]),
                         hide_index=True)
        else:
            st.info("No analyses yet.")
        return

    upload = st.file_uploader("Resume (PDF, DOCX or TXT)", type=["pdf", "docx", "txt"])
    role = st.selectbox("Target role", list(load_roles()))
    job_description = st.text_area("Job description (optional)").strip()
    if st.button("Analyze resume", type="primary"):
        if not upload:
            st.error("Upload a resume first.")
        else:
            try:
                text = extract_text(upload.name, upload.getvalue())
            except ValueError as error:
                st.session_state.pop("result", None)
                st.error(str(error))
            else:
                result = analyze(text, role, job_description)
                database.save_analysis(user, upload.name, role, result["score"])
                st.session_state.result = (upload.name, role, result)
    if "result" in st.session_state:
        show_result(*st.session_state.result)


if "user" in st.session_state:
    main_page()
else:
    login_page()
