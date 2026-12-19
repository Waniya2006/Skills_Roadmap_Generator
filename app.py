"""
app.py - AI Skill Roadmap Generator (Streamlit UI)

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
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --bg: #0b0f17;
  --surface: rgba(18, 24, 38, 0.86);
  --surface-elev: rgba(24, 32, 50, 0.94);
  --line: rgba(200, 169, 110, 0.22);
  --line-hover: rgba(200, 169, 110, 0.48);
  --ink: #f3f5f8;
  --muted: #9aa6bc;
  --brass: #c8a96e;
  --brass-soft: #e6d2a8;
  --signal: #60a5fa;
  --ok: #34d399;
}

/* ---------------- Base & Subtle Contour Drift ---------------- */
.stApp {
  background:
    radial-gradient(900px circle at 10% 0%, rgba(200, 169, 110, 0.09), transparent 45%),
    radial-gradient(850px circle at 92% 14%, rgba(96, 165, 250, 0.08), transparent 48%),
    var(--bg);
  color: var(--ink);
  font-family: 'Inter', sans-serif;
  overflow-x: hidden;
}

.contour-bg {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  opacity: 0.26;
  background-image: repeating-linear-gradient(
    -35deg,
    rgba(200, 169, 110, 0.06) 0px,
    rgba(200, 169, 110, 0.06) 1px,
    transparent 1px,
    transparent 44px
  );
  animation: contourShift 28s linear infinite;
}
@keyframes contourShift {
  from { background-position: 0 0; }
  to { background-position: 176px 120px; }
}

.block-container {
  position: relative;
  z-index: 1;
  max-width: 1120px;
  padding-top: 1.35rem;
  padding-bottom: 3rem;
}

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

/* ---------------- Hero Section ---------------- */
.exec-hero {
  display: grid;
  grid-template-columns: 1.4fr 0.6fr;
  align-items: center;
  gap: 1.5rem;
  padding: 2.2rem 2.4rem;
  border-radius: 20px;
  margin-bottom: 1.4rem;
  background: linear-gradient(140deg, rgba(19, 26, 42, 0.96) 0%, rgba(14, 19, 31, 0.96) 100%);
  border: 1px solid var(--line);
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.42);
}

.live-tag {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--brass-soft);
  padding: 0.32rem 0.78rem;
  border-radius: 999px;
  border: 1px solid var(--line);
  background: rgba(200, 169, 110, 0.08);
  margin-bottom: 0.85rem;
}
.pulse-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--ok);
  box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.65);
  animation: radarPing 2.4s ease-out infinite;
}
@keyframes radarPing {
  0% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.65); }
  75% { box-shadow: 0 0 0 9px rgba(52, 211, 153, 0); }
  100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0); }
}

.exec-hero h1 {
  font-family: 'Fraunces', Georgia, serif;
  font-size: clamp(2.15rem, 4.6vw, 3.45rem);
  font-weight: 700;
  letter-spacing: -0.025em;
  line-height: 1.05;
  margin: 0;
  color: var(--ink);
}
.exec-hero h1 span {
  color: var(--brass);
}
.exec-hero p {
  margin: 0.75rem 0 0;
  max-width: 560px;
  color: var(--muted);
  font-size: 0.96rem;
  line-height: 1.6;
}

.hero-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-top: 1.1rem;
}
.hero-pill {
  font-size: 0.74rem;
  font-weight: 600;
  color: var(--ink);
  padding: 0.3rem 0.72rem;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

/* Segmented Stepper with Sweeping Scanner */
.pipeline-box {
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  gap: 0.55rem;
  padding: 1rem;
  border-radius: 16px;
  background: rgba(11, 15, 23, 0.72);
  border: 1px solid rgba(255, 255, 255, 0.08);
}
.scanner-bar {
  position: absolute;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, transparent, var(--brass-soft), var(--signal), transparent);
  animation: scanVertical 4.4s ease-in-out infinite;
}
@keyframes scanVertical {
  0% { top: 6%; opacity: 0; }
  20% { opacity: 0.9; }
  80% { opacity: 0.9; }
  100% { top: 92%; opacity: 0; }
}
.pipe-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.55rem 0.75rem;
  border-radius: 10px;
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.06);
}
.pipe-num {
  font-size: 0.72rem;
  color: var(--brass);
  font-weight: 700;
}

/* ---------------- Section Headings ---------------- */
.sec-label {
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--brass);
  margin-bottom: 0.2rem;
}
.sec-heading {
  font-family: 'Fraunces', Georgia, serif;
  font-size: clamp(1.55rem, 4vw, 2rem);
  font-weight: 700;
  color: var(--ink);
  margin: 0 0 0.25rem;
}
.sec-desc {
  color: var(--muted);
  font-size: 0.88rem;
  margin-bottom: 0.95rem;
}

/* ---------------- Cards & Form Controls ---------------- */
div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--surface) !important;
  backdrop-filter: blur(12px);
  border: 1px solid var(--line) !important;
  border-radius: 16px !important;
  transition: border-color 0.22s ease, transform 0.22s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
  border-color: var(--line-hover) !important;
  transform: translateY(-2px);
}

.stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {
  border-radius: 10px !important;
  background: rgba(11, 15, 23, 0.85) !important;
  border-color: rgba(255, 255, 255, 0.14) !important;
  color: var(--ink) !important;
  min-height: 44px;
}
.stTextInput input:focus, .stNumberInput input:focus {
  border-color: var(--brass) !important;
  box-shadow: 0 0 0 2px rgba(200, 169, 110, 0.22) !important;
}
.stTextInput div[data-testid="InputInstructions"] {
  font-size: 0.73rem !important;
  color: var(--muted) !important;
}
.stTextInput label, .stSelectbox label, .stNumberInput label {
  font-weight: 600 !important;
  color: var(--ink) !important;
  font-size: 0.86rem !important;
}

.stButton button[kind="primary"], .stFormSubmitButton button {
  border: 0 !important;
  border-radius: 11px !important;
  background: linear-gradient(135deg, #c8a96e 0%, #dfc48e 100%) !important;
  color: #0b0f17 !important;
  font-weight: 800 !important;
  min-height: 46px;
  transition: transform 0.15s ease, filter 0.2s ease;
}
.stButton button[kind="primary"]:hover, .stFormSubmitButton button:hover {
  filter: brightness(1.06);
  transform: translateY(-1px);
}
.stButton button[kind="primary"]:active, .stFormSubmitButton button:active {
  transform: translateY(1px) scale(0.99);
}

[data-testid="stMetric"] {
  background: var(--surface-elev);
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 0.88rem 1rem;
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: 0.8rem; font-weight: 600; }
[data-testid="stMetricValue"] {
  font-family: 'Fraunces', Georgia, serif !important;
  font-size: 1.85rem !important;
  color: var(--brass-soft) !important;
}

div[data-testid="stExpander"] {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 12px;
}
.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid var(--line); }
.stTabs [data-baseweb="tab"] { font-weight: 700; color: var(--muted); padding: 10px 14px; }
.stTabs [aria-selected="true"] { color: var(--brass-soft) !important; }

.badge {
  display: inline-block;
  background: rgba(200, 169, 110, 0.12);
  border: 1px solid rgba(200, 169, 110, 0.28);
  color: var(--brass-soft);
  border-radius: 999px;
  padding: 0.12rem 0.58rem;
  font-size: 0.73rem;
  font-weight: 700;
}

.exec-footer {
  text-align: center;
  color: var(--muted);
  font-size: 0.8rem;
  padding: 1.4rem 0 0.4rem;
  border-top: 1px solid var(--line);
  margin-top: 2.3rem;
}

/* ---------------- Mobile Layout ---------------- */
@media (max-width: 820px) {
  .block-container { padding: 0.7rem 0.8rem 2.5rem !important; }
  .exec-hero {
    grid-template-columns: 1fr;
    gap: 0.9rem;
    padding: 1.3rem 1.1rem;
    border-radius: 16px;
  }
  .exec-hero p { font-size: 0.89rem; line-height: 1.5; }
  .hero-pills { gap: 0.38rem; margin-top: 0.8rem; }
  .hero-pill { font-size: 0.69rem; padding: 0.24rem 0.56rem; }
  .pipeline-box {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.4rem;
    padding: 0.55rem;
  }
  .scanner-bar {
    top: 0;
    bottom: 0;
    left: 0;
    right: auto;
    width: 2px;
    height: auto;
    animation: scanHorizontal 4.4s ease-in-out infinite;
  }
  @keyframes scanHorizontal {
    0% { left: 4%; opacity: 0; }
    20% { opacity: 0.9; }
    80% { opacity: 0.9; }
    100% { left: 96%; opacity: 0; }
  }
  .pipe-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.15rem;
    padding: 0.45rem 0.5rem;
    font-size: 0.72rem;
  }
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_header() -> None:
    st.markdown(
        """
        <div class="contour-bg"></div>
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
          <div class="pipeline-box" aria-hidden="true">
            <div class="scanner-bar"></div>
            <div class="pipe-item"><span>Define Goal</span><span class="pipe-num">01</span></div>
            <div class="pipe-item"><span>Milestones</span><span class="pipe-num">02</span></div>
            <div class="pipe-item"><span>Projects</span><span class="pipe-num">03</span></div>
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
