# AuthorGrowth AI

A lightweight Streamlit prototype for researching potential authors and preparing personalised, human-reviewed outreach.

## Features
- Store author prospects in a local SQLite database.
- Record language, genre, audience, public profile URL and research notes.
- Generate personalised outreach drafts through an OpenAI-compatible chat-completions API.
- Use a clearly labelled template fallback when no API key is configured.
- Track prospects through Discovered, Reviewed, Contacted, Replied, Onboarded and Not a fit.
- Export the prospect pipeline to CSV.

## Run locally

```bash
python -m venv .venv
# Windows
.venv\\Scripts\\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## Enable AI-generated drafts

Set these environment variables before running the app:

```bash
OPENAI_API_KEY=your_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

The app uses the OpenAI-compatible chat-completions format. Compatible providers may work by changing the base URL and model.

## Responsible use
- No automated scraping, bulk messaging or platform login automation.
- Add only information you are permitted to collect and use.
- Review and edit every generated message.
- Contact people only through channels and methods permitted by the platform and applicable law.
- Do not add sensitive personal data.

## Limitations
This is an MVP, not a production CRM. Data is stored locally in SQLite. There is no authentication, cloud sync, team access, email integration or automated source discovery.
