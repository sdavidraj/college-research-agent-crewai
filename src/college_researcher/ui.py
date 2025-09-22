import os
import sys

# Ensure the project's `src` directory is on sys.path so imports work
# when running this file directly with Streamlit.
SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

import streamlit as st
from typing import List
import markdown as md
import streamlit.components.v1 as components
import re

# Import the crew class from your workspace
try:
    from college_researcher.crew import CollegeResearchCrew
    _HAS_CREW = True
except Exception as _e:
    CollegeResearchCrew = None
    _HAS_CREW = False
    _CREW_IMPORT_ERROR = _e

STATES: List[str] = [
    "AL","AK","AZ","AR","CA","CO","CT","DE","FL","GA","HI","ID","IL","IN","IA","KS","KY","LA","ME","MD",
    "MA","MI","MN","MS","MO","MT","NE","NV","NH","NJ","NM","NY","NC","ND","OH","OK","OR","PA","RI","SC",
    "SD","TN","TX","UT","VT","VA","WA","WV","WI","WY","DC"
]

FIELDS: List[str] = [
    "Architecture",
    "Computer Science",
    "Data Science",
    "Biology",
    "Business",
    "Engineering",
    "Art & Design"
]

LEVELS: List[str] = [
    "Associate",
    "Bachelor's",
    "Master's",
    "PhD",
    "Certificate"
]

st.set_page_config(page_title="College Researcher", layout="wide")

st.title("College Researcher")
st.write("Pick inputs and click 'Research College' to run the crew and display the result.")

with st.form("research_form"):
    state = st.selectbox("State", options=STATES, index=STATES.index("GA") if "GA" in STATES else 0)
    field_of_study = st.selectbox("Field of Study", options=FIELDS, index=0)
    level = st.selectbox("Program Level", options=LEVELS, index=1)
    submit = st.form_submit_button("Research College")

if submit:
    st.info("Running the crew — this may take a while. Logs will appear in the console.")
    inputs = {
        "state": state,
        "field_of_study": field_of_study,
        "level": level,
    }

    # Ensure output dir exists
    os.makedirs("output", exist_ok=True)

    try:
        if not _HAS_CREW:
            # Show install instructions and fallback behavior
            st.warning("`crewai` or other crew dependencies are not installed; running demo fallback.")
            st.markdown("Install requirements with: `pip install crewai crewai-tools` or see `pyproject.toml`.")
            # Demo fallback: write a simple markdown report so the UI can display something
            demo_md = f"# Demo College Research Report\n\n- State: {state}\n- Field: {field_of_study}\n- Level: {level}\n\nThis is a demo report because the real crew dependencies are not available in the environment."
            with open(os.path.join("output", "report.md"), "w", encoding="utf-8") as f:
                f.write(demo_md)
        else:
            with st.spinner("Running research..."):
                # Kick off the crew; uses your CollegeResearchCrew
                crew = CollegeResearchCrew().crew()
                result = crew.kickoff(inputs=inputs)

        st.success("Crew finished. Converting report to HTML...")

        md_path = os.path.join("output", "report.md")
        html_path = os.path.join("output", "report.html")

        if not os.path.exists(md_path):
            st.error(f"Expected report not found at {md_path}. Check logs or run the crew manually via main.")
        else:
            # Read markdown and convert to HTML
            with open(md_path, "r", encoding="utf-8") as f:
                md_text = f.read()

            # If the markdown contains a fenced HTML block (```html ... ```),
            # extract and use the raw HTML inside it instead of converting via markdown.
            full_html = ""
            if md_text:
                m = re.search(r"```html\s*(.*?)\s*```", md_text, flags=re.DOTALL | re.IGNORECASE)
                if m:
                    # Use the inner HTML directly
                    inner_html = m.group(1).strip()
                    full_html = inner_html
                else:
                    # Convert markdown to HTML normally
                    converted = md.markdown(md_text, extensions=["fenced_code", "tables", "toc"]) if md_text else ""
                    # Wrap into a minimal HTML document
                    full_html = f"""<!doctype html>
<html>
<head>
<meta charset=\"utf-8\"/>
<title>College Research Report</title>
<style>body{{font-family: -apple-system, BlinkMacSystemFont, \"Segoe UI\", Roboto, \"Helvetica Neue\", Arial; padding: 2rem; max-width: 900px; margin: auto;}}</style>
</head>
<body>
{converted}
</body>
</html>
"""
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(full_html)

            st.success(f"Report saved to {html_path}")

            # Display HTML inside Streamlit
            components.html(full_html, height=800, scrolling=True)

            # Optional: show candidate colleges JSON
            json_path = os.path.join("output", "candidate_colleges.json")
            if os.path.exists(json_path):
                st.subheader("Candidate Colleges (raw)")
                with open(json_path, "r", encoding="utf-8") as jf:
                    st.json(jf.read())

    except Exception as e:
        st.exception(e)