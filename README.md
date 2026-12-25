# 🧭 SkillNova AI — Personal Learning Atlas

*Turn any learning ambition into a structured, week-by-week roadmap powered by AI.*

An AI-powered learning roadmap web app built with **Streamlit** and **Groq**, designed to transform any skill goal into a clear, milestone-driven study plan with curated resources, hands-on projects, and live progress tracking.

**🚀 [Try the live app here](https://skillnova.streamlit.app/)**

---

## Purpose

Wanting to learn a new skill and knowing *what* to study, *in what order*, and *how to practice it* are two different things. **SkillNova AI** turns your target skill, current level, timeline, and daily availability into a structured, week-by-week learning atlas—complete with projects, resources, and progress tracking—so you can stay focused and actually finish what you start.

---

## What it does

**You choose:**
- The **target skill** or learning goal you want to master
- Your **current experience level**
- Your preferred **timeline** and **daily study hours**

**It then generates a custom roadmap where you can:**
- Follow **phased weekly roadmaps** with clear goals, weekly topics, estimated study hours, and actionable tasks
- Explore **curated resources**, automatically collected and deduplicated across all weeks (with instant web-search fallback links when no official URL is provided)
- Build **mini & capstone projects** throughout your timeline, including a comprehensive final project with key features and estimated hours
- Track **live progress** with interactive checkboxes, real-time overall and per-phase progress bars, and a one-click reset
- **Export to Markdown**—download your complete roadmap, including your current completion status (`[x]` / `[ ]`), as a clean `.md` file
- Enjoy a distraction-free, responsive **Executive Slate & Brass** interface (`#0B0F17` dark charcoal, `#C8A96E` brushed brass accents) featuring editorial typography (`Fraunces` & `Inter`), subtle topographic contour drift, a live radar status indicator, and a sweeping pipeline scanner (`01 Define Goal → 02 Milestones → 03 Projects`)

*Roadmaps and resource links are AI-generated, so please review recommendations and verify key details against official documentation.*

---

## What it's made of

| Tool | Role |
| :--- | :--- |
| **Python** | Programming language |
| **Streamlit** | Web interface, state management, and deployment |
| **Groq API** | Runs the AI model with 1-hour response caching |
| **`openai/gpt-oss-120b`** | Generates structured phases, weekly tasks, projects, and resources |
| **Custom CSS** | Executive Slate & Brass theme, responsive layout, radar indicator, and editorial typography (`Fraunces` & `Inter`) |

---

## Project Structure

| File | Contents |
| :--- | :--- |
| `app.py` | Main Streamlit UI, custom CSS, tabs, and state management |
| `prompts.py` | System and user prompt templates |
| `utils.py` | Input validation, Groq API client, safe JSON parser, stats, and Markdown export |
| `config.toml` | Streamlit theme configuration |
| `requirements.txt` | Python dependencies required to run the app |
| `.gitignore` | Excludes local secrets and cache files |
| `README.md` | Project documentation |

---

## How to Run Locally

1. **Install Python** (3.10 or newer). On Windows, check **Add Python to PATH** during installation.
2. On this GitHub page, click the green **Code** button, select **Download ZIP**, and unzip the folder.
3. Open a terminal in the unzipped folder.
   - **Windows:** Open the folder, type `cmd` in the address bar, and press **Enter**.
   - **Mac:** Open Terminal, type `cd ` (with a space), drag the folder into the window, and press **Enter**.
4. Install the required libraries:
   ```bash
   python -m pip install -r requirements.txt
