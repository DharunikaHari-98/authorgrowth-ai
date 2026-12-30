# AuthorGrowth AI

A human-reviewed Streamlit workspace for organising potential audio-fiction authors and planning respectful outreach for a 0→1 creator-growth workflow.

## Features

- Add author prospects with public profile links, market, language, genre, audience and research notes.
- Prioritise records with a transparent 0–100 research-completeness score.
- Filter prospects by target market, language and score tier.
- Track the pipeline: Discovered, Reviewed, Contacted, Replied, Onboarded and Not a fit.
- Prepare editable outreach drafts using an optional OpenAI-compatible API; template fallback works without credentials.
- View market, language, funnel and research-score analytics based only on records entered.
- Export records and scores to CSV.

## Scoring model

The score is a simple, explainable completeness heuristic—not an AI prediction of author quality or likely conversion:
- Language specified: 20 points
- Priority market selected (France, Germany or Mexico): 20 points
- Genre specified: 20 points
- Public profile URL provided: 15 points
- Audience described: 10 points
- Research notes contain at least 30 characters: 15 points

High: 75–100; Medium: 45–74; Needs research: 0–44. Scores help organise research and should not replace human judgement.

## Recruiter demo

1. Open the deployed app and click **Load sample dataset** in the sidebar.
2. Explore market/language filters in **Pipeline**.
3. Expand a fictional prospect to see its transparent research score and edit an outreach draft.
4. Open **Growth analytics** to review the sample funnel and market distribution.

The six sample records are fictional placeholders with example.com links. They are not real author leads. For a timed presentation, follow [DEMO_WALKTHROUGH.md](DEMO_WALKTHROUGH.md) for a two-minute script.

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

## Optional AI drafts

Configure Streamlit Secrets or environment variables:
- `OPENAI_API_KEY`
- `OPENAI_BASE_URL` (defaults to `https://api.openai.com/v1`)
- `OPENAI_MODEL` (defaults to `gpt-4o-mini`)

Never commit API keys to GitHub. Without credentials, the app generates a clearly labelled editable template.

## Responsible use

- No automated scraping, bulk messaging or platform login automation.
- Add only information you are permitted to collect and use.
- Review and edit every draft before using it.
- Contact people only through permitted channels and in accordance with applicable platform rules and law.
- Do not store sensitive personal data.

## Limitations

This is a demonstration MVP, not a production CRM. It has no authentication, team access, automated source discovery, email integration or cloud database. Streamlit Community Cloud's local filesystem should not be treated as durable storage; records may not persist across app restarts or redeployments. Analytics reflect only records entered into this app and are not external market estimates.
