"""
Stats 200L - Weekly Summary Generator
-------------------------------------
Simple tool to turn your week's classes into a clean WhatsApp message.

Run:
    pip install streamlit openai
    streamlit run weekly_summary.py

Intelligence:
    Uses any NVIDIA-hosted model via their OpenAI-compatible API.
    Get a free key at https://build.nvidia.com  (key looks like: nvapi-xxxx)
    Works WITHOUT a key too - it just formats the message itself instead of polishing it.
"""

import os
import json
import datetime as dt
from pathlib import Path

import streamlit as st

# ----------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------
HISTORY_FILE = Path("summaries.json")
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
DEFAULT_MODEL = "meta/llama-3.3-70b-instruct"   # verify exact id on build.nvidia.com

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

api_key = os.getenv("NVIDIA_API_KEY", "").strip()
model = os.getenv("NVIDIA_MODEL", DEFAULT_MODEL).strip()

st.set_page_config(page_title="Stats 200L - Weekly Summary", layout="wide")


# ----------------------------------------------------------------------
# Persistence
# ----------------------------------------------------------------------
def load_history():
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text())
        except Exception:
            return []
    return []


def save_to_history(entry):
    history = load_history()
    history.insert(0, entry)          # newest first
    HISTORY_FILE.write_text(json.dumps(history, indent=2))


# ----------------------------------------------------------------------
# Message building
# ----------------------------------------------------------------------
def build_template(week_label, courses):
    """Deterministic WhatsApp message. Used as-is when there's no API key,
    and as the input the model cleans up when there is one."""
    lines = [f"*Weekly Summary - {week_label}*", "*200L Statistics, UNILAG*", ""]

    for i, c in enumerate(courses, 1):
        title = c["title"].strip()
        code = c["code"].strip()
        header = f"*{i}. {title}*"
        if code:
            header += f" ({code})"
        lines.append(header)

        if c["days"]:
            lines.append(f"Classes: {', '.join(c['days'])}")
        if c["topics"].strip():
            lines.append(f"Topics: {c['topics'].strip()}")
        if c["assignment"].strip():
            due = f" (due {c['due'].strip()})" if c["due"].strip() else ""
            lines.append(f"Assignment: {c['assignment'].strip()}{due}")
        lines.append("")

    return "\n".join(lines).strip()


def polish_with_model(raw_message, api_key, model):
    """Send the structured draft to an NVIDIA model to tighten the wording."""
    from openai import OpenAI

    client = OpenAI(base_url=NVIDIA_BASE_URL, api_key=api_key)

    system = (
        "You format weekly academic summaries for a university statistics study group's "
        "WhatsApp channel. Keep it concise, professional, and easy to read on a phone. "
        "Use WhatsApp markdown only: *bold*, _italic_. Do not add emojis. "
        "Tighten clumsy topic wording but never invent classes, topics, or assignments. "
        "Return ONLY the final message, nothing else."
    )

    resp = client.chat.completions.create(
        model=model,
        temperature=0.3,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": f"Clean up this weekly summary:\n\n{raw_message}"},
        ],
    )
    return resp.choices[0].message.content.strip()


# ----------------------------------------------------------------------
# Sidebar - History
# ----------------------------------------------------------------------
with st.sidebar:
    st.header("Past Summaries")
    history = load_history()
    if history:
        for h in history:
            st.markdown(f"**{h['week_label']}**")
            st.caption(h['generated_at'])
            st.code(h["message"], language=None)
            st.divider()
        
        st.download_button(
            "Download all (JSON)",
            data=json.dumps(history, indent=2),
            file_name="summaries.json",
            mime="application/json",
        )
    else:
        st.info("No summaries yet.")


# ----------------------------------------------------------------------
# Main - inputs
# ----------------------------------------------------------------------
st.title("Weekly Summary Generator")
st.caption("Enter course details and generate a formatted WhatsApp summary.")

# Week label
today = dt.date.today()
default_week = f"Week of {today.strftime('%d %b %Y')}"
week_label = st.text_input("Week label", value=default_week)

# Course rows live in session state
if "courses" not in st.session_state:
    st.session_state.courses = [{}]   # start with one empty row

def add_course():
    st.session_state.courses.append({})

def remove_course(idx):
    st.session_state.courses.pop(idx)

st.subheader("Courses this week")

collected = []
for idx in range(len(st.session_state.courses)):
    with st.container(border=True):
        top = st.columns([6, 1])
        top[0].markdown(f"**Course {idx + 1}**")
        if len(st.session_state.courses) > 1:
            top[1].button("Remove", key=f"rm_{idx}", on_click=remove_course, args=(idx,))

        c1, c2 = st.columns([3, 2])
        title = c1.text_input("Course title", key=f"title_{idx}", placeholder="Probability Distribution")
        code = c2.text_input("Course code", key=f"code_{idx}", placeholder="STA 201")

        days = st.multiselect("Days we had classes", DAYS, key=f"days_{idx}")
        topics = st.text_area("Topics covered", key=f"topics_{idx}",
                              placeholder="Random variables, expectation, variance",
                              height=70)

        a1, a2 = st.columns([3, 2])
        assignment = a1.text_input("Assignment", key=f"assign_{idx}",
                                   placeholder="Problem set 3, Q1-10")
        due = a2.text_input("Due date", key=f"due_{idx}", placeholder="Fri")

        collected.append({
            "title": title, "code": code, "days": days,
            "topics": topics, "assignment": assignment, "due": due,
        })

st.button("Add another course", on_click=add_course)

st.divider()


# ----------------------------------------------------------------------
# Generate
# ----------------------------------------------------------------------
if st.button("Generate summary", type="primary", use_container_width=True):
    valid = [c for c in collected if c["title"].strip()]
    if not valid:
        st.warning("Add at least one course with a title.")
    else:
        raw = build_template(week_label, valid)

        if api_key.strip():
            try:
                with st.spinner("Polishing with the model..."):
                    message = polish_with_model(raw, api_key.strip(), model.strip())
            except Exception as e:
                st.error(f"Model call failed, using the plain format instead. ({e})")
                message = raw
        else:
            message = raw

        st.session_state.last_message = message
        save_to_history({
            "week_label": week_label,
            "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
            "message": message,
        })
        st.rerun()


# ----------------------------------------------------------------------
# Output
# ----------------------------------------------------------------------
if st.session_state.get("last_message"):
    st.subheader("Your message")
    st.caption("Tap the copy icon at the top-right of the box, then paste into WhatsApp.")
    st.code(st.session_state.last_message, language=None)
