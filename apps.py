"""
app.py - AI Skill Roadmap Generator (Streamlit UI)
Theme: Classic Ivory & Burgundy (light)

Run with:  streamlit run app.py
"""

import streamlit as st

from utils import (
    LEVELS,
    MAX_WEEKS,
    RoadmapError,
    clear_task_state,
    collect_resources,
    generate_roadmap,
    phase_progress,
    progress_stats,
    reset_progress,
    resource_link,
    roadmap_stats,
    roadmap_to_markdown,
    task_key,
    validate_inputs,
)

st.set_page_config(page_title="SkillNova AI | Learning Atlas", page_icon="🧭", layout="wide")

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap');

:root {
  --bg: #fbf7ef;
  --paper: #fffdf8;
  --paper-2: #f4ecdc;
  --ink: #1f2a3c;
  --muted: #6b7487;
  --navy: #22314d;
  --burgundy: #8b2e3c;
  --burgundy-dark: #6e2230;
  --gold: #b8902f;
  --gold-soft: #e9d9ae;
  --line: rgba(34, 49, 77, 0.14);
  --line-hover: rgba(139, 46, 60, 0.45);
  --shadow: 0 10px 30px rgba(34, 49, 77, 0.10);
  --shadow-hover: 0 18px 40px rgba(139, 46, 60, 0.16);
  --ease: cubic-bezier(.22, .8, .24, 1);
}

/* ---------------- Base ---------------- */
.stApp {
  background:
    radial-gradient(900px circle at 8% 0%, rgba(184, 144, 47, 0.12), transparent 45%),
    radial-gradient(850px circle at 95% 12%, rgba(139, 46, 60, 0.08), transparent 48%),
    var(--bg);
  color: var(--ink);
  font-family: 'Inter', sans-serif;
  overflow-x: hidden;
}
.stApp, .stApp p, .stApp li, .stApp span, .stApp label { color: var(--ink); }

.block-container {
  position: relative;
  z-index: 1;
  max-width: 1120px;
  padding-top: 1.3rem;
  padding-bottom: 3rem;
}
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

/* Floating paper orbs */
.orb {
  position: fixed;
  border-radius: 50%;
  z-index: 0;
  pointer-events: none;
  filter: blur(46px);
  opacity: 0.45;
  animation: floaty 16s ease-in-out infinite;
}
.orb.o1 { width: 280px; height: 280px; background: var(--gold-soft); top: 8%; left: -80px; }
.orb.o2 { width: 340px; height: 340px; background: rgba(139, 46, 60, 0.16); bottom: 4%; right: -110px; animation-delay: -6s; }
.orb.o3 { width: 200px; height: 200px; background: rgba(34, 49, 77, 0.12); top: 48%; left: 42%; animation-delay: -11s; }
@keyframes floaty {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(28px, -36px) scale(1.07); }
  66% { transform: translate(-22px, 24px) scale(0.95); }
}

/* Entrance animation */
@keyframes riseIn {
  from { opacity: 0; transform: translateY(18px); }
  to { opacity: 1; transform: translateY(0); }
}
.block-container > div > div > div { animation: riseIn 0.7s var(--ease) both; }

/* ---------------- Hero ---------------- */
.exec-hero {
  position: relative;
  display: grid;
  grid-template-columns: 1.4fr 0.6fr;
  align-items: center;
  gap: 1.5rem;
  padding: 2.3rem 2.5rem;
  border-radius: 22px;
  margin-bottom: 1.4rem;
  background: linear-gradient(135deg, var(--paper) 0%, var(--paper-2) 100%);
  border: 1px solid var(--line);
  box-shadow: var(--shadow);
  overflow: hidden;
  animation: riseIn 0.8s var(--ease) both;
}
.exec-hero::before {
  content: "";
  position: absolute;
  inset: 8px;
  border: 1px solid rgba(184, 144, 47, 0.45);
  border-radius: 16px;
  pointer-events: none;
}
.live-tag {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--burgundy);
  padding: 0.32rem 0.8rem;
  border-radius: 999px;
  border: 1px solid rgba(139, 46, 60, 0.3);
  background: rgba(139, 46, 60, 0.06);
  margin-bottom: 0.85rem;
}
.pulse-dot {
  width: 7px; height: 7px; border-radius: 50%;
  background: var(--burgundy);
  animation: ping 2.4s ease-out infinite;
}
@keyframes ping {
  0% { box-shadow: 0 0 0 0 rgba(139, 46, 60, 0.55); }
  75% { box-shadow: 0 0 0 9px rgba(139, 46, 60, 0); }
  100% { box-shadow: 0 0 0 0 rgba(139, 46, 60, 0); }
}
.exec-hero h1 {
  font-family: 'Playfair Display', Georgia, serif;
  font-size: clamp(2.2rem, 4.8vw, 3.5rem);
  font-weight: 800;
  letter-spacing: -0.02em;
  line-height: 1.05;
  margin: 0;
  color: var(--navy);
}
.exec-hero h1 span {
  background: linear-gradient(90deg, var(--burgundy), var(--gold), var(--burgundy));
  background-size: 200% auto;
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: goldFlow 5s linear infinite;
}
@keyframes goldFlow { to { background-position: 200% center; } }
.exec-hero p {
  margin: 0.8rem 0 0;
  max-width: 560px;
  color: var(--muted);
  font-size: 0.97rem;
  line-height: 1.65;
}
.hero-pills { display: flex; flex-wrap: wrap; gap: 0.45rem; margin-top: 1.1rem; }
.hero-pill {
  font-size: 0.74rem;
  font-weight: 600;
  color: var(--navy);
  padding: 0.32rem 0.75rem;
  border-radius: 8px;
  background: var(--paper);
  border: 1px solid var(--line);
  transition: transform 0.25s var(--ease), border-color 0.25s, box-shadow 0.25s;
}
.hero-pill:hover {
  transform: translateY(-3px);
  border-color: var(--burgundy);
  box-shadow: 0 8px 18px rgba(139, 46, 60, 0.15);
}

/* Compass */
.compass-wrap { display: flex; flex-direction: column; align-items: center; gap: 0.9rem; }
.compass { width: 170px; height: 170px; animation: bob 6s ease-in-out infinite; }
@keyframes bob { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-8px); } }
.compass .ring-outer { transform-origin: 100px 100px; animation: spin 40s linear infinite; }
.compass .ring-inner { transform-origin: 100px 100px; animation: spin 26s linear infinite reverse; }
.compass .needle { transform-origin: 100px 100px; animation: swing 7s ease-in-out infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
@keyframes swing {
  0%, 100% { transform: rotate(-18deg); }
  25% { transform: rotate(32deg); }
  50% { transform: rotate(-6deg); }
  75% { transform: rotate(24deg); }
}
.steps { display: flex; gap: 0.5rem; }
.step-chip {
  font-size: 0.72rem;
  font-weight: 700;
  color: var(--navy);
  padding: 0.3rem 0.65rem;
  border-radius: 999px;
  background: var(--paper);
  border: 1px solid var(--line);
  opacity: 0;
  animation: riseIn 0.6s var(--ease) forwards;
}
.step-chip:nth-child(1) { animation-delay: 0.4s; }
.step-chip:nth-child(2) { animation-delay: 0.6s; }
.step-chip:nth-child(3) { animation-delay: 0.8s; }
.step-chip b { color: var(--burgundy); margin-right: 4px; }

/* ---------------- Section headings ---------------- */
.sec-label {
  font-size: 0.7rem; font-weight: 700; letter-spacing: 0.16em;
  text-transform: uppercase; color: var(--gold); margin-bottom: 0.2rem;
}
.sec-heading {
  position: relative;
  display: inline-block;
  font-family: 'Playfair Display', Georgia, serif;
  font-size: clamp(1.55rem, 4vw, 2.05rem);
  font-weight: 700;
  color: var(--navy);
  margin: 0 0 0.35rem;
}
.sec-heading::after {
  content: "";
  position: absolute;
  left: 0; bottom: -4px;
  height: 3px; width: 100%;
  background: linear-gradient(90deg, var(--burgundy), var(--gold));
  border-radius: 3px;
  transform-origin: left;
  animation: drawLine 1.1s var(--ease) 0.3s both;
}
@keyframes drawLine { from { transform: scaleX(0); } to { transform: scaleX(1); } }
.sec-desc { color: var(--muted); font-size: 0.9rem; margin: 0.5rem 0 1rem; }

h3, h4 { font-family: 'Playfair Display', Georgia, serif !important; color: var(--navy) !important; }

/* ---------------- Cards ---------------- */
div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--paper) !important;
  border: 1px solid var(--line) !important;
  border-radius: 16px !important;
  box-shadow: var(--shadow);
  transition: border-color 0.3s var(--ease), transform 0.3s var(--ease), box-shadow 0.3s var(--ease);
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
  border-color: var(--line-hover) !important;
  transform: translateY(-4px);
  box-shadow: var(--shadow-hover);
}

/* ---------------- Inputs ---------------- */
.stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {
  border-radius: 10px !important;
  background: #ffffff !important;
  border: 1px solid var(--line) !important;
  color: var(--ink) !important;
  min-height: 44px;
  transition: border-color 0.2s, box-shadow 0.2s, transform 0.2s;
}
.stTextInput input:hover, .stNumberInput input:hover { border-color: var(--line-hover) !important; }
.stTextInput input:focus, .stNumberInput input:focus {
  border-color: var(--burgundy) !important;
  box-shadow: 0 0 0 3px rgba(139, 46, 60, 0.15) !important;
  transform: translateY(-1px);
}
.stTextInput div[data-testid="InputInstructions"] { font-size: 0.73rem !important; color: var(--muted) !important; }
.stTextInput label, .stSelectbox label, .stNumberInput label {
  font-weight: 600 !important; color: var(--navy) !important; font-size: 0.87rem !important;
}

/* ---------------- Buttons (shimmer) ---------------- */
.stButton button, .stDownloadButton button, .stFormSubmitButton button {
  position: relative;
  overflow: hidden;
  border-radius: 11px !important;
  font-weight: 700 !important;
  min-height: 46px;
  transition: transform 0.2s var(--ease), box-shadow 0.25s, filter 0.2s;
}
.stButton button[kind="primary"], .stFormSubmitButton button {
  border: 0 !important;
  background: linear-gradient(135deg, var(--burgundy) 0%, var(--burgundy-dark) 100%) !important;
  color: #fff8ec !important;
  box-shadow: 0 8px 20px rgba(139, 46, 60, 0.28);
}
.stButton button[kind="primary"] *, .stFormSubmitButton button * { color: #fff8ec !important; }
.stButton button[kind="primary"]::after, .stFormSubmitButton button::after {
  content: "";
  position: absolute;
  top: 0; left: -80%;
  width: 55%; height: 100%;
  background: linear-gradient(100deg, transparent, rgba(255, 255, 255, 0.35), transparent);
  transform: skewX(-20deg);
  animation: sweep 3.8s ease-in-out infinite;
}
@keyframes sweep { 0% { left: -80%; } 55%, 100% { left: 140%; } }
.stButton button:hover, .stDownloadButton button:hover, .stFormSubmitButton button:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 26px rgba(139, 46, 60, 0.3);
}
.stButton button:active, .stDownloadButton button:active, .stFormSubmitButton button:active {
  transform: translateY(1px) scale(0.985);
}
.stDownloadButton button {
  background: var(--paper) !important;
  color: var(--navy) !important;
  border: 1px solid var(--gold) !important;
}
.stDownloadButton button * { color: var(--navy) !important; }

/* ---------------- Metrics ---------------- */
[data-testid="stMetric"] {
  background: var(--paper);
  border: 1px solid var(--line);
  border-left: 4px solid var(--gold);
  border-radius: 14px;
  padding: 0.9rem 1rem;
  box-shadow: var(--shadow);
  transition: transform 0.3s var(--ease), box-shadow 0.3s, border-left-color 0.3s;
}
[data-testid="stMetric"]:hover {
  transform: translateY(-4px) rotate(-0.4deg);
  box-shadow: var(--shadow-hover);
  border-left-color: var(--burgundy);
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: 0.8rem; font-weight: 600; }
[data-testid="stMetricValue"] {
  font-family: 'Playfair Display', Georgia, serif !important;
  font-size: 1.9rem !important;
  color: var(--burgundy) !important;
}

/* ---------------- Expanders, tabs ---------------- */
div[data-testid="stExpander"] {
  background: var(--paper);
  border: 1px solid var(--line);
  border-radius: 12px;
  margin-bottom: 0.5rem;
  transition: border-color 0.25s, box-shadow 0.25s, transform 0.25s var(--ease);
}
div[data-testid="stExpander"]:hover {
  border-color: var(--line-hover);
  box-shadow: 0 8px 22px rgba(139, 46, 60, 0.10);
  transform: translateX(4px);
}
div[data-testid="stExpander"] summary { font-weight: 600; color: var(--navy); }
div[data-testid="stExpander"] details[open] > div { animation: riseIn 0.45s var(--ease) both; }

.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid var(--line); }
.stTabs [data-baseweb="tab"] {
  font-weight: 700; color: var(--muted); padding: 10px 16px;
  border-radius: 10px 10px 0 0;
  transition: color 0.2s, background 0.2s;
}
.stTabs [data-baseweb="tab"]:hover { color: var(--burgundy); background: rgba(139, 46, 60, 0.05); }
.stTabs [aria-selected="true"] { color: var(--burgundy) !important; }
.stTabs [data-baseweb="tab-highlight"] { background: linear-gradient(90deg, var(--burgundy), var(--gold)) !important; height: 3px; }
.stTabs [data-baseweb="tab-panel"] { animation: riseIn 0.5s var(--ease) both; }

/* Progress bars */
.stProgress > div > div > div > div {
  background: linear-gradient(90deg, var(--burgundy), var(--gold), var(--burgundy)) !important;
  background-size: 200% 100% !important;
  animation: goldFlow 3s linear infinite;
}

/* Checkbox */
.stCheckbox label { transition: transform 0.2s var(--ease); }
.stCheckbox label:hover { transform: translateX(4px); }

/* Badge */
.badge {
  display: inline-block;
  background: rgba(184, 144, 47, 0.14);
  border: 1px solid rgba(184, 144, 47, 0.5);
  color: #7a5c12;
  border-radius: 999px;
  padding: 0.12rem 0.6rem;
  font-size: 0.73rem;
  font-weight: 700;
}

a { color: var(--burgundy) !important; text-decoration: none; background-image: linear-gradient(var(--gold), var(--gold)); background-size: 0 2px; background-repeat: no-repeat; background-position: 0 100%; transition: background-size 0.3s var(--ease); }
a:hover { background-size: 100% 2px; }

.exec-footer {
  text-align: center;
  color: var(--muted);
  font-size: 0.8rem;
  padding: 1.4rem 0 0.4rem;
  border-top: 1px solid var(--line);
  margin-top: 2.3rem;
}

/* Respect reduced motion */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; transition-duration: 0.01ms !important; }
}

/* ---------------- Mobile ---------------- */
@media (max-width: 820px) {
  .block-container { padding: 0.7rem 0.8rem 2.5rem !important; }
  .exec-hero { grid-template-columns: 1fr; gap: 0.9rem; padding: 1.4rem 1.2rem; border-radius: 16px; }
  .exec-hero p { font-size: 0.89rem; line-height: 1.5; }
  .compass { width: 120px; height: 120px; }
  .hero-pill { font-size: 0.69rem; padding: 0.24rem 0.56rem; }
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_header() -> None:
    st.markdown(
        """
        <div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>
        <section class="exec-hero">
          <div>
            <div class="live-tag"><span class="pulse-dot"></span> Personal Learning Atlas</div>
            <h1>SkillNova <span>AI</span></h1>
            <p>Build structured, week-by-week learning roadmaps tailored to your current level, schedule, and target projects.</p>
            <div class="hero-pills">
              <span class="hero-pill">Weekly Plans</span>
              <span class="hero-pill">Curated Resources</span>
              <span class="hero-pill">Markdown Export</span>
            </div>
          </div>
          <div class="compass-wrap" aria-hidden="true">
            <svg class="compass" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
              <circle cx="100" cy="100" r="94" fill="#fffdf8" stroke="#b8902f" stroke-width="2"/>
              <g class="ring-outer">
                <circle cx="100" cy="100" r="86" fill="none" stroke="#8b2e3c" stroke-width="1.2" stroke-dasharray="2 6"/>
                <text x="100" y="22" text-anchor="middle" font-size="13" font-weight="700" fill="#8b2e3c" font-family="Georgia,serif">N</text>
                <text x="180" y="105" text-anchor="middle" font-size="13" font-weight="700" fill="#22314d" font-family="Georgia,serif">E</text>
                <text x="100" y="188" text-anchor="middle" font-size="13" font-weight="700" fill="#22314d" font-family="Georgia,serif">S</text>
                <text x="20" y="105" text-anchor="middle" font-size="13" font-weight="700" fill="#22314d" font-family="Georgia,serif">W</text>
              </g>
              <g class="ring-inner">
                <circle cx="100" cy="100" r="62" fill="none" stroke="#b8902f" stroke-width="1" stroke-dasharray="10 5"/>
                <path d="M100 48 L106 100 L100 152 L94 100 Z" fill="none" stroke="#22314d" stroke-opacity=".25"/>
                <path d="M48 100 L100 94 L152 100 L100 106 Z" fill="none" stroke="#22314d" stroke-opacity=".25"/>
              </g>
              <g class="needle">
                <polygon points="100,34 109,100 91,100" fill="#8b2e3c"/>
                <polygon points="100,166 109,100 91,100" fill="#22314d"/>
              </g>
              <circle cx="100" cy="100" r="7" fill="#b8902f" stroke="#fffdf8" stroke-width="2"/>
            </svg>
            <div class="steps">
              <span class="step-chip"><b>01</b>Goal</span>
              <span class="step-chip"><b>02</b>Milestones</span>
              <span class="step-chip"><b>03</b>Projects</span>
            </div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_goal_builder():
    st.markdown(
        '<div class="sec-label">Roadmap Builder</div>'
        '<div class="sec-heading">Design your learning path</div>'
        '<div class="sec-desc">Enter a skill and daily pace to generate a phased curriculum.</div>',
        unsafe_allow_html=True,
    )
    with st.form("roadmap_form"):
        skill = st.text_input(
            "What skill do you want to master?",
            placeholder="e.g. Python, UI/UX, SQL",
            max_chars=80,
        )
        c1, c2 = st.columns(2)
        with c1:
            level = st.selectbox("Your current level", LEVELS)
            duration = st.number_input("Learning duration", min_value=1, max_value=MAX_WEEKS, value=8, step=1)
        with c2:
            unit = st.selectbox("Duration unit", ["Weeks", "Months"])
            hours = st.number_input("Daily study hours", min_value=0.5, max_value=12.0, value=2.0, step=0.5)
        submitted = st.form_submit_button("Build My Roadmap  →", use_container_width=True, type="primary")
    return submitted, skill, level, int(duration), unit, float(hours)


def render_metrics(roadmap: dict) -> None:
    weeks, hours, projects = roadmap_stats(roadmap)
    done, total = progress_stats(roadmap)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Weeks", weeks)
    c2.metric("Total Hours", f"{hours:g}")
    c3.metric("Projects", projects)
    c4.metric("Completed", f"{done}/{total}" if total else "0/0")


def render_roadmap_tab(roadmap: dict) -> None:
    with st.container(border=True):
        st.markdown(f"### 🧭 {roadmap['title']}")
        if roadmap["summary"]:
            st.write(roadmap["summary"])

    for pi, phase in enumerate(roadmap["phases"]):
        st.markdown(f"### Phase {pi + 1}: {phase['name']}")
        if phase["goal"]:
            st.caption(f"🎯 Goal: {phase['goal']}")
        for wi, week in enumerate(phase["weeks"]):
            title = f"Week {week['week_number']}: {week['title']}  •  {week['hours']:g} hrs"
            with st.expander(title):
                if week["topics"]:
                    st.markdown("**Topics**")
                    for topic in week["topics"]:
                        st.markdown(f"- {topic}")
                if week["resources"]:
                    st.markdown("**Resources**")
                    for res in week["resources"]:
                        st.markdown(f"- {res['title']} <span class='badge'>{res['type']}</span>", unsafe_allow_html=True)
                if week["tasks"]:
                    st.markdown("**Actionable Tasks**")
                    for ti, task in enumerate(week["tasks"]):
                        st.checkbox(task, key=task_key(pi, wi, ti))


def render_resources_tab(roadmap: dict) -> None:
    resources = collect_resources(roadmap)
    st.markdown("### Curated Learning Resources")
    if not resources:
        st.info("No resources were returned for this roadmap.")
        return
    cols = st.columns(2)
    for i, res in enumerate(resources):
        label, url = resource_link(res)
        with cols[i % 2].container(border=True):
            st.markdown(f"**{res['title']}**")
            st.markdown(f"<span class='badge'>{res['type']}</span> &nbsp; Week {res['week']}", unsafe_allow_html=True)
            st.markdown(f"[{label}]({url})")


def render_projects_tab(roadmap: dict) -> None:
    st.markdown("### Mini Projects")
    if roadmap["mini_projects"]:
        for p in roadmap["mini_projects"]:
            with st.container(border=True):
                week = f" &nbsp; <span class='badge'>Week {p['week']}</span>" if p["week"] else ""
                st.markdown(f"**{p['title']}**{week}", unsafe_allow_html=True)
                st.write(p["description"])
    else:
        st.info("No mini projects were returned.")

    fp = roadmap["final_project"]
    st.markdown("### Capstone Project")
    if fp:
        with st.container(border=True):
            st.markdown(f"#### {fp['title']}")
            st.write(fp["description"])
            if fp["features"]:
                st.markdown("**Key features**")
                for f in fp["features"]:
                    st.markdown(f"- {f}")
            if fp["skills_practiced"]:
                st.markdown("**Skills practiced:** " + ", ".join(fp["skills_practiced"]))
            if fp["estimated_hours"]:
                st.markdown(f"**Estimated time:** {fp['estimated_hours']:g} hrs")
    else:
        st.info("No final project was returned.")

    if roadmap["tips"]:
        st.markdown("### Study Notes & Tips")
        with st.container(border=True):
            for tip in roadmap["tips"]:
                st.markdown(f"- {tip}")


def render_progress_tab(roadmap: dict) -> None:
    done, total = progress_stats(roadmap)
    ratio = done / total if total else 0.0
    st.markdown("### Mastery Progress")
    with st.container(border=True):
        st.progress(ratio, text=f"{done} of {total} tasks completed ({ratio:.0%})")
        if total and done == total:
            st.success("All milestones completed.")
            if not st.session_state.get("celebrated"):
                st.balloons()
                st.session_state["celebrated"] = True
        elif done < total:
            st.session_state["celebrated"] = False
    st.markdown("#### Phase Breakdown")
    for name, p_done, p_total in phase_progress(roadmap):
        value = p_done / p_total if p_total else 0.0
        st.progress(value, text=f"{name}: {p_done}/{p_total}")
    st.button("Reset progress", on_click=reset_progress)


def render_welcome() -> None:
    with st.container(border=True):
        st.markdown("### Getting Started")
        st.markdown(
            "1. Enter your target skill, current level, and study schedule above.\n"
            "2. Click **Build My Roadmap** to generate your phased plan.\n"
            "3. Track tasks inside the **Roadmap** tab and export anytime as Markdown."
        )


def render_footer() -> None:
    st.markdown(
        """
        <div class="exec-footer">
          SkillNova AI · Personal Learning Atlas · Powered by Streamlit &amp; Groq
        </div>
        """,
        unsafe_allow_html=True,
    )


def handle_submit(skill: str, level: str, duration: int, unit: str, hours: float) -> None:
    errors, weeks = validate_inputs(skill, duration, unit, hours)
    if errors:
        for err in errors:
            st.error(err)
        return
    try:
        with st.spinner("Crafting your learning roadmap..."):
            roadmap = generate_roadmap(skill.strip(), level, weeks, hours)
    except RoadmapError as exc:
        st.error(str(exc))
        return
    except Exception:
        st.error("Something unexpected went wrong. Please try again.")
        return

    clear_task_state()
    st.session_state["roadmap"] = roadmap
    st.session_state["meta"] = {"skill": skill.strip(), "level": level, "hours": hours}
    st.session_state["celebrated"] = False
    st.toast("Roadmap generated successfully.", icon="🧭")


def main() -> None:
    render_header()

    submitted, skill, level, duration, unit, hours = render_goal_builder()
    if submitted:
        handle_submit(skill, level, duration, unit, hours)

    roadmap = st.session_state.get("roadmap")
    meta = st.session_state.get("meta")

    if not roadmap:
        render_welcome()
    else:
        render_metrics(roadmap)
        st.download_button(
            "Export Roadmap (.md)",
            data=roadmap_to_markdown(roadmap, meta),
            file_name=f"{meta['skill'].replace(' ', '_').lower()}_roadmap.md",
            mime="text/markdown",
        )
        t1, t2, t3, t4 = st.tabs(["Roadmap", "Resources", "Projects", "Progress"])
        with t1:
            render_roadmap_tab(roadmap)
        with t2:
            render_resources_tab(roadmap)
        with t3:
            render_projects_tab(roadmap)
        with t4:
            render_progress_tab(roadmap)

    render_footer()


main()
