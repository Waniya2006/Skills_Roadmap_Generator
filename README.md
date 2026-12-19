<div align="center">

# 🧭 SkillNova AI — Personal Learning Atlas

**Turn any learning ambition into a structured, week-by-week roadmap powered by AI.**

[![Live App](https://img.shields.io/badge/Live%20Demo-Streamlit-C8A96E?style=for-the-badge&logo=streamlit&logoColor=white)](https://skillnova.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Groq](https://img.shields.io/badge/Powered%20by-Groq%20API-0B0F17?style=for-the-badge)](https://groq.com/)

[🚀 Try Live App](https://skillnova.streamlit.app/) • [✨ Features](#-features) • [⚙️ Quick Start](#-quick-start)

</div>

---

## 📖 Overview

**SkillNova AI** is an interactive web application that generates personalized, milestone-driven learning roadmaps based on your target skill, current experience level, timeline, and daily study hours. 

Designed with an **Executive Slate & Brass** aesthetic (`#0B0F17` dark charcoal, `#C8A96E` brushed brass accents), it delivers a distraction-free, responsive experience across both **desktop and mobile** devices.

---

## ✨ Features

- **🗺️ Phased Weekly Roadmaps:** Generates structured learning phases with clear goals, weekly topics, estimated study hours, and actionable tasks.
- **📚 Curated Resources:** Automatically collects and deduplicates learning resources across all weeks, with instant web-search fallback links when no official URL is provided.
- **🛠️ Mini & Capstone Projects:** Includes hands-on mini projects throughout your timeline and a comprehensive final project with key features and estimated hours.
- **📈 Live Progress Tracking:** Interactive checkboxes inside weekly modules with real-time overall and per-phase progress bars, plus a one-click reset.
- **⬇️ Markdown Export:** Download your complete roadmap—including your current completion status (`[x]` / `[ ]`)—as a clean `.md` file.
- **⚡ Smart Caching & Validation:** Uses Groq (`openai/gpt-oss-120b`) with strict input validation, safe JSON parsing, and 1-hour response caching to minimize redundant API calls.
- **📱 Responsive Modern UI:** Editorial typography (`Fraunces` & `Inter`), subtle topographic contour drift, live radar status indicator, and a sweeping pipeline scanner (`01 Define Goal` → `02 Milestones` → `03 Projects`).

---
## 🗂️ Project Structure

```text
Skills_Roadmap_Generator/
├── .gitignore             # Excludes local secrets and cache files
├── README.md              # Project documentation
├── app.py                 # Streamlit UI, custom CSS, tabs, and state management
├── config.toml            # Theme configuration
├── prompts.py             # System and user prompt templates
├── requirements.txt       # Python dependencies
└── utils.py               # Input validation, Groq API client, JSON parser, stats & export
