# SkillNova AI | The Learning Atlas

An AI-powered skill roadmap generator built with Streamlit and Groq. It creates week-by-week learning plans tailored to a learner’s current level, timeline, and daily study hours.

## Features
- Personalised weekly learning roadmaps
- Learning resources and project suggestions
- Task checklists and progress tracking
- Downloadable Markdown roadmap

## Run locally
1. Install dependencies: `pip install -r requirements.txt`
2. Add your Groq key to `.streamlit/secrets.toml`:

```toml
GROQ_API_KEY = "your_groq_api_key"
```

3. Start the app: `streamlit run app.py`

Never commit `secrets.toml` or expose your API key.
