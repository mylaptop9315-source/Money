# USA Unclaimed Money Finder

## Run locally
1. Install Python 3.10+
2. Open a terminal in this folder
3. Run:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```

The dashboard provides an official-source directory, authorized individual lookup workflow, state portal export, and federal source export.

Important: State unclaimed-property systems have different search forms and terms. This starter app does not claim to scrape all state databases or fetch a national live total. It deliberately does not bypass CAPTCHAs, logins, rate limits, or collect private financial identifiers. A production live-fetch version needs per-state API/open-data integrations and source-specific permission checks.
