import os
import sqlite3
import io
from datetime import datetime

import pandas as pd
import requests
import streamlit as st

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "data", "authors.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

STATUSES = ["Discovered", "Reviewed", "Contacted", "Replied", "Onboarded", "Not a fit"]


def get_connection():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("""
        CREATE TABLE IF NOT EXISTS authors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            profile_url TEXT,
            language TEXT,
            genre TEXT,
            audience TEXT,
            notes TEXT,
            status TEXT DEFAULT 'Discovered',
            outreach TEXT,
            created_at TEXT
        )
    """)
    con.commit()
    return con


def add_author(author):
    con = get_connection()
    con.execute(
        """INSERT INTO authors
        (name, profile_url, language, genre, audience, notes, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 'Discovered', ?)""",
        (
            author["name"], author["profile_url"], author["language"],
            author["genre"], author["audience"], author["notes"],
            datetime.utcnow().isoformat(timespec="seconds")
        )
    )
    con.commit()
    con.close()


def get_authors():
    con = get_connection()
    rows = con.execute("SELECT * FROM authors ORDER BY id DESC").fetchall()
    con.close()
    return [dict(row) for row in rows]


def update_author(author_id, status, outreach):
    con = get_connection()
    con.execute(
        "UPDATE authors SET status = ?, outreach = ? WHERE id = ?",
        (status, outreach, author_id)
    )
    con.commit()
    con.close()


def delete_author(author_id):
    con = get_connection()
    con.execute("DELETE FROM authors WHERE id = ?", (author_id,))
    con.commit()
    con.close()


def generate_outreach(author, tone):
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    prompt = f"""
Write a concise, respectful first-contact outreach draft to a potential audio-fiction author.
Use only the details below; do not invent facts. Personalise the message to the author's stated
interests. Mention a possible conversation about creating or adapting audio stories.
Do not claim affiliation, an existing partnership, payment, guaranteed reach, or offer terms.
Avoid pressure and spam. Tone: {tone}

Author name: {author['name']}
Language: {author['language']}
Genre/interests: {author['genre']}
Audience: {author['audience']}
Public profile URL: {author['profile_url']}
Research notes supplied by the user: {author['notes']}

Return only the message, with a natural greeting and a low-pressure call to action.
"""

    if api_key:
        try:
            response = requests.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.6
                },
                timeout=45
            )
            response.raise_for_status()
            message = response.json()["choices"][0]["message"]["content"].strip()
            return message, "AI-generated draft"
        except Exception as exc:
            st.warning(f"AI API unavailable; using a template fallback. Details: {exc}")

    message = (
        f"Hi {author['name']}, I came across your work and was interested in your focus on "
        f"{author['genre'] or 'storytelling'}. Your work in {author['language'] or 'your chosen language'} "
        "caught my attention. We're exploring opportunities to connect with writers interested in "
        "audio storytelling. Would you be open to a brief conversation to learn more about your work "
        "and see whether there could be a fit? Thanks for your time!"
    )
    return message, "Template fallback (configure an API key for AI-generated drafts)"


st.set_page_config(page_title="AuthorGrowth AI", page_icon="✍️", layout="wide")
st.title("✍️ AuthorGrowth AI")
st.caption("A human-reviewed author discovery and personalised outreach workspace")
st.info(
    "Prototype: add author information you are permitted to use. "
    "This app does not scrape profiles or send messages."
)

with st.sidebar:
    st.header("Pipeline")
    st.write("Discover → Review → Contact → Reply → Onboard")
    st.caption("AI drafts are suggestions only. Review and edit every message before using it.")
    st.divider()
    st.subheader("AI configuration")
    st.write(
        "Set OPENAI_API_KEY, OPENAI_BASE_URL and OPENAI_MODEL in your environment "
        "to enable LLM-generated drafts."
    )
    st.caption("Without credentials, the app uses a clearly labelled template fallback.")

add_tab, pipeline_tab, export_tab = st.tabs(["＋ Add author", "◎ Pipeline", "⇩ Export"])

with add_tab:
    st.subheader("Add a potential author")
    with st.form("author_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        name = col1.text_input("Author / creator name *")
        profile_url = col2.text_input("Public profile or portfolio URL")
        language = col1.text_input("Language")
        genre = col2.text_input("Genre / writing interests")
        audience = st.text_input("Audience or content focus")
        notes = st.text_area(
            "Research notes",
            placeholder="Add relevant details from public information you reviewed."
        )
        submitted = st.form_submit_button("Add to pipeline", type="primary")
        if submitted:
            if not name.strip():
                st.error("Please enter an author name.")
            else:
                add_author({
                    "name": name.strip(),
                    "profile_url": profile_url.strip(),
                    "language": language.strip(),
                    "genre": genre.strip(),
                    "audience": audience.strip(),
                    "notes": notes.strip()
                })
                st.success(f"Added {name.strip()} to your pipeline.")

with pipeline_tab:
    authors = get_authors()
    st.subheader("Author pipeline")
    if not authors:
        st.write("No authors yet. Add your first prospect in the Add author tab.")
    else:
        counts = pd.Series([a["status"] for a in authors]).value_counts()
        metric_cols = st.columns(4)
        for col, status in zip(metric_cols, ["Discovered", "Reviewed", "Contacted", "Onboarded"]):
            col.metric(status, int(counts.get(status, 0)))
        st.divider()

        for author in authors:
            with st.expander(f"#{author['id']} · {author['name']} — {author['status']}"):
                st.write(
                    f"**Genre:** {author['genre'] or 'Not specified'}  |  "
                    f"**Language:** {author['language'] or 'Not specified'}"
                )
                if author["profile_url"]:
                    st.markdown(f"[Open profile]({author['profile_url']})")
                if author["audience"]:
                    st.write(f"**Audience:** {author['audience']}")
                if author["notes"]:
                    st.write(f"**Research notes:** {author['notes']}")

                tone = st.selectbox(
                    "Outreach tone",
                    ["Warm and professional", "Friendly and concise", "Formal"],
                    key=f"tone_{author['id']}"
                )
                if st.button("Generate outreach draft", key=f"generate_{author['id']}"):
                    draft, source = generate_outreach(author, tone)
                    st.session_state[f"draft_{author['id']}"] = draft
                    st.session_state[f"source_{author['id']}"] = source

                current_draft = st.session_state.get(
                    f"draft_{author['id']}", author.get("outreach") or ""
                )
                edited = st.text_area(
                    "Review and edit message",
                    value=current_draft,
                    height=150,
                    key=f"edit_{author['id']}"
                )
                if st.session_state.get(f"source_{author['id']}"):
                    st.caption(st.session_state[f"source_{author['id']}"])

                current_status = author["status"]
                status_index = STATUSES.index(current_status) if current_status in STATUSES else 0
                new_status = st.selectbox(
                    "Pipeline status", STATUSES,
                    index=status_index, key=f"status_{author['id']}"
                )
                save_col, delete_col = st.columns(2)
                if save_col.button("Save changes", key=f"save_{author['id']}", type="primary"):
                    update_author(author["id"], new_status, edited)
                    st.success("Saved. Refresh the page to see updated status.")
                if delete_col.button("Delete prospect", key=f"delete_{author['id']}"):
                    delete_author(author["id"])
                    st.rerun()

with export_tab:
    authors = get_authors()
    st.subheader("Export your prospect list")
    if authors:
        frame = pd.DataFrame(authors)
        st.dataframe(frame, use_container_width=True, hide_index=True)
        buffer = io.StringIO()
        frame.to_csv(buffer, index=False)
        st.download_button(
            "Download CSV",
            buffer.getvalue(),
            file_name="authorgrowth_prospects.csv",
            mime="text/csv"
        )
    else:
        st.write("Add authors first, then export the pipeline as CSV.")
