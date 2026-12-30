# AuthorGrowth AI — 2-minute demo walkthrough

**Audience:** Pocket FM Europe / LATAM Growth team  
**Goal:** Show how a small team could organise early-stage creator research, prioritise follow-ups and learn from a simple outreach funnel.

> All names and profile links in the sample dataset are fictional placeholders. The demo does not discover real authors, scrape websites or send messages.

## Before the call

1. Open the deployed Streamlit app.
2. In the sidebar, select **Load sample dataset** under **Recruiter demo**.
3. Confirm that six fictional prospects load.
4. Open the **Growth analytics** tab once so the charts are ready.

No API key is needed. The outreach feature uses a clearly labelled editable template fallback when no model credentials are configured.

## Live walkthrough (about 2 minutes)

### 0:00–0:20 — Explain the problem

"Finding potential writers across several markets creates a lot of fragmented research. This prototype brings the research notes, language, genre, market and next action into one lightweight workspace."

### 0:20–0:45 — Show segmentation

1. Open **Pipeline**.
2. Point out the France/French, Germany/German and Mexico/Spanish examples.
3. Use the market and language filters.

Say: "A growth teammate can narrow the prospect list to one market or language instead of managing separate spreadsheets."

### 0:45–1:10 — Explain prioritisation

1. Expand a sample author.
2. Show the score and its contributing signals.

Say: "The score is intentionally explainable. It measures whether the research record is complete—language, market, genre, public profile, audience and notes. It is not a prediction of writing quality or conversion."

### 1:10–1:35 — Show the workflow

1. Show the pipeline status field.
2. Generate an outreach draft.
3. Edit the draft before saving.

Say: "The tool helps prepare a first draft, but a person reviews and edits it. It does not send messages or automate platform activity."

### 1:35–2:00 — Show analytics and close

1. Open **Growth analytics**.
2. Point to prospect counts, contacted, replies, onboarded, market/language distribution and stage distribution.

Say: "These charts turn the records entered by the team into a basic operating view. The next iteration could add approved source integrations, team access, durable cloud storage and cohort-level conversion analysis."

## 20-second closing pitch

"AuthorGrowth AI is a small, human-in-the-loop growth operations prototype for a multi-market creator launch. It combines structured author research, transparent prioritisation, editable outreach preparation, pipeline tracking and simple analytics. I built it to explore how AI-assisted tooling could reduce manual coordination while keeping discovery and outreach reviewable by a person."

## If asked what is real today

- Working prototype: author entry, SQLite-backed pipeline, heuristic scoring, market/language filters, editable draft generation, analytics and CSV export.
- AI: optional OpenAI-compatible chat-completions integration. Without credentials, the app uses a labelled template fallback.
- Demo records: fictional examples only.
- Not implemented: automated author discovery, scraping, sending messages, authentication, shared team workspace or durable production database.

## Resetting the demo

The sample loader inserts the fictional records once and avoids duplicate insertion. If the demo data is already present, continue using it rather than clicking repeatedly. For a clean fresh demo, use a fresh app database/deployment.
