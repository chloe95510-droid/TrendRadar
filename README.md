# TrendRadar

Trend discovery for creators using the YouTube Data API and Gemini. Discovery mode samples YouTube's current popular chart for the selected region and time window; specific-trend mode searches recent videos for a supplied keyword. Gemini filters the public metadata and produces a concise evidence-based report. The app analyzes metadata only and does not claim to watch videos.

## Deploy on Streamlit Community Cloud

- Repository: `chloe95510-droid/TrendRadar`
- Branch: `main`
- Entrypoint: `app.py`
- Add `YOUTUBE_API_KEY` and `GEMINI_API_KEY` under the app's Streamlit Secrets. Do not commit `.env` or `.streamlit/secrets.toml`.

## Run locally

Install dependencies with `pip install -r requirements.txt`, configure those two variables in a local `.env`, then run `streamlit run app.py`.

Discovery supports 3, 7, 14, or 30 day look-back periods and currently maps Taiwan audiences to YouTube's TW region, with US as the fallback. YouTube candidates are cached for one hour.
