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
LANGUAGES = ["French", "German", "Spanish", "English", "Other"]
MARKETS = ["France", "Germany", "Mexico", "Other"]
GENRES = ["Fantasy", "Romance", "Thriller / Mystery", "Drama", "Science fiction", "Young adult", "Other"]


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
            created_at TEXT,
            market TEXT DEFAULT 'Other'
        )
    """)
    columns = {row["name"] for row in con.execute("PRAGMA table_info(authors)").fetchall()}
    if "market" not in columns:
        con.execute("ALTER TABLE authors ADD COLUMN market TEXT DEFAULT 'Other'")
    con.commit()
    return con


def add_author(author):
    con = get_connection()
    con.execute(
        """INSERT INTO authors
        (name, profile_url, language, genre, audience, notes, status, created_at, market)
        VALUES (?, ?, ?, ?, ?, ?, 'Discovered', ?, ?)""",
        (author["name"], author["profile_url"], author["language"], author["genre"],
         author["audience"], author["notes"], datetime.utcnow().isoformat(timespec="seconds"),
         author["market"])
    )
    con.commit()
    con.close()


def load_demo_data():
    """Load clearly fictional sample prospects once, for a recruiter walkthrough."""
    sample_path = os.path.join(APP_DIR, "sample_authors.csv")
    if not os.path.exists(sample_path):
        return 0, "Sample dataset file was not found."
    con = get_connection()
    existing = con.execute(
        "SELECT COUNT(*) FROM authors WHERE notes LIKE '[DEMO DATA]%'"
    ).fetchone()[0]
    if existing:
        con.close()
        return 0, "Sample records are already loaded. Remove the demo records from the database to reload."
    frame = pd.read_csv(sample_path).fillna("")
    inserted = 0
    for _, row in frame.iterrows():
        con.execute(
            """INSERT INTO authors
            (name, profile_url, language, genre, audience, notes, status, created_at, market)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (str(row["name"]), str(row["profile_url"]), str(row["language"]),
             str(row["genre"]), str(row["audience"]), str(row["notes"]),
             str(row["status"]), datetime.utcnow().isoformat(timespec="seconds"),
             str(row["market"]))
        )
        inserted += 1
    con.commit()
    con.close()
    return inserted, "Loaded synthetic demo records. These are fictional examples, not real author leads."


def get_authors():
    con = get_connection()
    rows = con.execute("SELECT * FROM authors ORDER BY id DESC").fetchall()
    con.close()
    return [dict(row) for row in rows]


def update_author(author_id, status, outreach):
    con = get_connection()
    con.execute("UPDATE authors SET status = ?, outreach = ? WHERE id = ?",
                (status, outreach, author_id))
    con.commit()
    con.close()


def delete_author(author_id):
    con = get_connection()
    con.execute("DELETE FROM authors WHERE id = ?", (author_id,))
    con.commit()
    con.close()


def score_author(author):
    """Transparent heuristic completeness/fit score, not an AI prediction."""
    score = 0
    reasons = []
    checks = [
        (bool(author.get("language")), 20, "Target language specified"),
        (bool(author.get("market") and author.get("market") != "Other"), 20, "Priority market selected"),
        (bool(author.get("genre")), 20, "Genre specified"),
        (bool(author.get("profile_url")), 15, "Public profile link provided"),
        (bool(author.get("audience")), 10, "Audience described"),
        (len((author.get("notes") or "").strip()) >= 30, 15, "Research notes contain useful detail"),
    ]
    for passed, points, reason in checks:
        if passed:
            score += points
            reasons.append(reason)
    tier = "High" if score >= 75 else "Medium" if score >= 45 else "Needs research"
    return score, tier, reasons


def generate_outreach(author, tone):
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    prompt = f"""
Write a concise, respectful first-contact outreach draft to a potential audio-fiction author.
Use only the details below; do not invent facts, affiliation, partnership, payment, reach or offer terms.
Tone: {tone}. Keep it low-pressure and ask whether they would be open to a brief conversation.
Author: {author['name']}
Language: {author['language']}
Market: {author.get('market', 'Other')}
Genre: {author['genre']}
Audience: {author['audience']}
Research notes: {author['notes']}
"""
    if api_key:
        try:
            response = requests.post(
                f"{base_url}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.6},
                timeout=45
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"].strip(), "AI-generated draft"
        except Exception as exc:
            st.warning(f"AI API unavailable; using a template fallback. Details: {exc}")
    message = (
        f"Hi {author['name']}, I came across your work and was interested in your focus on "
        f"{author['genre'] or 'storytelling'}. Your work in {author['language'] or 'your chosen language'} "
        "caught my attention. We're exploring opportunities to connect with writers interested in "
        "audio storytelling. Would you be open to a brief conversation to learn more about your work "
        "and see whether there could be a fit? Thanks for your time!"
    )
    return message, "Template fallback (no API key configured)"


def make_dataframe(authors):
    frame = pd.DataFrame(authors)
    if frame.empty:
        return frame
    scored = frame.apply(lambda row: score_author(row.to_dict()), axis=1)
    frame["Fit score"] = [item[0] for item in scored]
    frame["Score tier"] = [item[1] for item in scored]
    return frame


st.set_page_config(page_title="AuthorGrowth AI", page_icon="✍️", layout="wide")
st.title("✍️ AuthorGrowth AI")
st.caption("A human-reviewed author discovery, prioritisation and outreach workspace")
st.info("Prototype: enter information you are permitted to use. This app does not scrape profiles or send messages.")

with st.sidebar:
    st.header("Growth workflow")
    st.write("Discover → Score → Review → Contact → Onboard")
    st.caption("Scores are transparent research-completeness heuristics, not predictions of an author's performance.")
    st.divider()
    st.subheader("AI configuration")
    st.write("Optional: set OPENAI_API_KEY, OPENAI_BASE_URL and OPENAI_MODEL in Streamlit Secrets.")
    st.caption("No API key? The app still works with editable template drafts.")
    st.divider()
    st.subheader("Recruiter demo")
    if st.button("Load sample dataset", use_container_width=True):
        count, message = load_demo_data()
        if count:
            st.success(f"Loaded {count} fictional sample authors.")
            st.rerun()
        else:
            st.info(message)

add_tab, pipeline_tab, analytics_tab, export_tab = st.tabs(
    ["＋ Add author", "◎ Pipeline", "▥ Growth analytics", "⇩ Export"]
)

with add_tab:
    st.subheader("Add a potential author")
    st.caption("Focus markets for this demo: France, Germany and Mexico.")
    with st.form("author_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        name = c1.text_input("Author / creator name *")
        profile_url = c2.text_input("Public profile or portfolio URL")
        language = c1.selectbox("Primary language", LANGUAGES)
        market = c2.selectbox("Target market", MARKETS)
        genre = c1.selectbox("Genre / writing interests", GENRES)
        audience = c2.text_input("Audience or content focus")
        notes = st.text_area("Research notes", placeholder="Summarise relevant public information you reviewed.")
        submitted = st.form_submit_button("Add to pipeline", type="primary")
        if submitted:
            if not name.strip():
                st.error("Please enter an author name.")
            else:
                add_author({
                    "name": name.strip(), "profile_url": profile_url.strip(),
                    "language": language, "market": market, "genre": genre,
                    "audience": audience.strip(), "notes": notes.strip()
                })
                st.success(f"Added {name.strip()} to your pipeline.")

with pipeline_tab:
    authors = get_authors()
    st.subheader("Author pipeline")
    if not authors:
        st.write("No authors yet. Add your first prospect in the Add author tab.")
    else:
        frame = make_dataframe(authors)
        f1, f2, f3 = st.columns(3)
        markets = ["All"] + sorted([x for x in frame["market"].dropna().unique() if x])
        langs = ["All"] + sorted([x for x in frame["language"].dropna().unique() if x])
        market_filter = f1.selectbox("Filter by market", markets)
        language_filter = f2.selectbox("Filter by language", langs)
        tier_filter = f3.selectbox("Prioritisation", ["All", "High", "Medium", "Needs research"])
        filtered = frame.copy()
        if market_filter != "All":
            filtered = filtered[filtered["market"] == market_filter]
        if language_filter != "All":
            filtered = filtered[filtered["language"] == language_filter]
        if tier_filter != "All":
            filtered = filtered[filtered["Score tier"] == tier_filter]
        st.caption(f"Showing {len(filtered)} of {len(frame)} prospects")
        st.dataframe(
            filtered[["name", "market", "language", "genre", "status", "Fit score", "Score tier"]],
            use_container_width=True, hide_index=True
        )
        st.divider()
        for author in authors:
            score, tier, reasons = score_author(author)
            with st.expander(f"#{author['id']} · {author['name']} — {score}/100 ({tier})"):
                st.write(f"**Market:** {author.get('market', 'Other')}  |  **Language:** {author['language']}")
                st.write(f"**Genre:** {author['genre']}  |  **Audience:** {author['audience'] or 'Not specified'}")
                st.progress(score / 100, text=f"Research completeness / fit: {score}/100 · {tier}")
                st.caption("Score signals: " + (", ".join(reasons) if reasons else "Add more research details."))
                if author["profile_url"]:
                    st.markdown(f"[Open profile]({author['profile_url']})")
                if author["notes"]:
                    st.write(f"**Research notes:** {author['notes']}")
                tone = st.selectbox(
                    "Outreach tone", ["Warm and professional", "Friendly and concise", "Formal"],
                    key=f"tone_{author['id']}"
                )
                if st.button("Generate outreach draft", key=f"generate_{author['id']}"):
                    draft, source = generate_outreach(author, tone)
                    st.session_state[f"draft_{author['id']}"] = draft
                    st.session_state[f"source_{author['id']}"] = source
                current_draft = st.session_state.get(
                    f"draft_{author['id']}", author.get("outreach") or ""
                )
                edited = st.text_area("Review and edit message", value=current_draft,
                                      height=130, key=f"edit_{author['id']}")
                if st.session_state.get(f"source_{author['id']}"):
                    st.caption(st.session_state[f"source_{author['id']}"])
                current_status = author["status"]
                status_index = STATUSES.index(current_status) if current_status in STATUSES else 0
                new_status = st.selectbox("Pipeline status", STATUSES, index=status_index,
                                          key=f"status_{author['id']}")
                save_col, delete_col = st.columns(2)
                if save_col.button("Save changes", key=f"save_{author['id']}", type="primary"):
                    update_author(author["id"], new_status, edited)
                    st.success("Saved. The pipeline will reflect your changes on rerun.")
                if delete_col.button("Delete prospect", key=f"delete_{author['id']}"):
                    delete_author(author["id"])
                    st.rerun()

with analytics_tab:
    authors = get_authors()
    st.subheader("Growth analytics")
    if not authors:
        st.info("Add prospects to see market, language and funnel analytics.")
    else:
        frame = make_dataframe(authors)
        total = len(frame)
        contacted = int(frame["status"].isin(["Contacted", "Replied", "Onboarded"]).sum())
        replied = int(frame["status"].isin(["Replied", "Onboarded"]).sum())
        onboarded = int((frame["status"] == "Onboarded").sum())
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Prospects", total)
        m2.metric("Contacted", contacted)
        m3.metric("Replies", replied, f"{(replied / contacted * 100):.1f}% of contacted" if contacted else "No outreach yet")
        m4.metric("Onboarded", onboarded)
        left, right = st.columns(2)
        with left:
            st.markdown("**Prospects by target market**")
            market_counts = frame.groupby("market").size().sort_values(ascending=False)
            st.bar_chart(market_counts)
        with right:
            st.markdown("**Prospects by language**")
            language_counts = frame.groupby("language").size().sort_values(ascending=False)
            st.bar_chart(language_counts)
        left2, right2 = st.columns(2)
        with left2:
            st.markdown("**Pipeline stage distribution**")
            stage_counts = frame["status"].value_counts().reindex(STATUSES, fill_value=0)
            st.bar_chart(stage_counts)
        with right2:
            st.markdown("**Average research score by market**")
            score_by_market = frame.groupby("market")["Fit score"].mean().sort_values(ascending=False)
            st.bar_chart(score_by_market)
        st.caption("These metrics describe the records entered into this prototype; they are not external market estimates. Reply rate = replied or onboarded ÷ contacted, where contacted includes replied/onboarded.")

with export_tab:
    authors = get_authors()
    st.subheader("Export your prospect list")
    if authors:
        frame = make_dataframe(authors)
        st.dataframe(frame, use_container_width=True, hide_index=True)
        buffer = io.StringIO()
        frame.to_csv(buffer, index=False)
        st.download_button("Download CSV", buffer.getvalue(),
                           file_name="authorgrowth_prospects.csv", mime="text/csv")
    else:
        st.write("Add authors first, then export the pipeline as CSV.")
