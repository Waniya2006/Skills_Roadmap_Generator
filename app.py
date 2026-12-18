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

st.set_page_config(page_title="SkillNova AI | Classic Learning Atlas", page_icon="🧭", layout="wide")

# ----------------------------- Classic Luxury CSS ----------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --bg: #0a0d14;
  --surface: rgba(18, 23, 36, 0.84);
  --surface-elevated: rgba(24, 31, 48, 0.92);
  --line: rgba(216, 179, 106, 0.22);
  --line-strong: rgba(216, 179, 106, 0.45);
  --ink: #f4f1ea;
  --muted: #a8b0c2;
  --gold: #d8b36a;
  --gold-bright: #f0d59c;
  --emerald: #6ee7b7;
}

.stApp {
  background:
    radial-gradient(950px circle at 12% 8%, rgba(216, 179, 106, 0.12), transparent 46%),
    radial-gradient(880px circle at 88% 18%, rgba(110, 231, 183, 0.06), transparent 48%),
    linear-gradient(180deg, #090c12 0%, #0d111b 55%, #090c12 100%);
  color: var(--ink);
  font-family: 'Plus Jakarta Sans', sans-serif;
  overflow-x: hidden;
}

/* Subtle classic orbital nodes (zero petals) */
.atlas-field {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}
.atlas-node {
  position: absolute;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(240, 213, 156, 0.7) 0%, rgba(216, 179, 106, 0.12) 55%, transparent 75%);
  animation: driftNode var(--dur, 24s) ease-in-out var(--delay, 0s) infinite alternate;
}
@keyframes driftNode {
  0% { transform: translate3d(0, 0, 0) scale(0.85); opacity: 0.18; }
  50% { opacity: var(--peak, 0.36); }
  100% { transform: translate3d(var(--dx, 24px), var(--dy, -36px), 0) scale(1.15); opacity: 0.2; }
}

.block-container {
  position: relative;
  z-index: 1;
  max-width: 1140px;
  padding-top: 1.5rem;
  padding-bottom: 3.2rem;
}

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

/* Classic Editorial Hero */
.classic-hero {
  position: relative;
  overflow: hidden;
  padding: 2.6rem 2.8rem;
  border-radius: 24px;
  margin-bottom: 1.6rem;
  background:
    linear-gradient(135deg, rgba(19, 25, 40, 0.96) 0%, rgba(29, 36, 54, 0.94) 60%, rgba(42, 37, 29, 0.92) 100%);
  border: 1px solid var(--line);
  box-shadow:
    0 24px 60px rgba(0, 0, 0, 0.45),
    inset 0 1px 0 rgba(240, 213, 156, 0.22);
  transition: transform 0.3s ease, border-color 0.3s ease;
}
.classic-hero:hover {
  transform: translateY(-2px);
  border-color: var(--line-strong);
}
.classic-ring {
  position: absolute;
  width: 340px;
  height: 340px;
  border-radius: 50%;
  border: 1px solid rgba(216, 179, 106, 0.16);
  right: -95px;
  top: -135px;
  animation: slowOrbit 28s linear infinite;
}
.classic-ring::after {
  content: "";
  position: absolute;
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: var(--gold-bright);
  box-shadow: 0 0 18px var(--gold-bright);
  top: 48px;
  left: 48px;
}
@keyframes slowOrbit {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.kicker-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  font-size: 0.72rem;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  font-weight: 700;
  color: var(--gold);
  border: 1px solid var(--line);
  background: rgba(216, 179, 106, 0.08);
  padding: 0.35rem 0.8rem;
  border-radius: 999px;
  margin-bottom: 0.9rem;
}

.classic-hero h1 {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: clamp(2.5rem, 5vw, 3.85rem);
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.02;
  margin: 0;
  color: var(--ink);
}
.classic-hero h1 span {
  color: var(--gold-bright);
  font-style: italic;
}
.classic-hero p {
  margin: 0.9rem 0 0;
  max-width: 640px;
  color: var(--muted);
  font-size: 1rem;
  line-height: 1.68;
}

.hero-meta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.65rem;
  margin-top: 1.35rem;
}
.hero-chip {
  font-size: 0.78rem;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.11);
  padding: 0.38rem 0.8rem;
  border-radius: 10px;
}

/* Section headers */
.sec-eyebrow {
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.18em;
  color: var(--gold);
  font-weight: 700;
  margin-bottom: 0.25rem;
}
.sec-title {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 2rem;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.1;
  margin: 0 0 0.3rem;
}
.sec-sub {
  color: var(--muted);
  font-size: 0.92rem;
  margin-bottom: 1.1rem;
}

/* Cards & Form */
div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--surface) !important;
  backdrop-filter: blur(14px);
  border: 1px solid var(--line) !important;
  border-radius: 20px !important;
  box-shadow: 0 14px 34px rgba(0, 0, 0, 0.28);
  transition: transform 0.22s ease, border-color 0.22s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
  transform: translateY(-2px);
  border-color: var(--line-strong) !important;
}

.stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {
  border-radius: 12px !important;
  background: rgba(10, 13, 20, 0.82) !important;
  border-color: rgba(255, 255, 255, 0.14) !important;
  color: var(--ink) !important;
  min-height: 46px;
}
.stTextInput input:focus, .stNumberInput input:focus {
  border-color: var(--gold) !important;
  box-shadow: 0 0 0 1px var(--gold) !important;
}
.stTextInput label, .stSelectbox label, .stNumberInput label {
  font-weight: 600 !important;
  color: var(--ink) !important;
  font-size: 0.88rem !important;
}

.stButton button[kind="primary"], .stFormSubmitButton button {
  border: 1px solid rgba(240, 213, 156, 0.35) !important;
  border-radius: 12px !important;
  background: linear-gradient(110deg, #c69c4e 0%, #e5c687 55%, #c69c4e 100%) !important;
  background-size: 200% auto !important;
  color: #0b0e16 !important;
  font-weight: 800 !important;
  letter-spacing: 0.02em;
  min-height: 48px;
  transition: background-position 0.35s ease, transform 0.2s ease, box-shadow 0.2s ease;
}
.stButton button[kind="primary"]:hover, .stFormSubmitButton button:hover {
  background-position: right center !important;
  transform: translateY(-2px);
  box-shadow: 0 12px 26px rgba(216, 179, 106, 0.28);
}

[data-testid="stMetric"] {
  background: var(--surface-elevated);
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 1.05rem 1.2rem;
  box-shadow: 0 10px 26px rgba(0, 0, 0, 0.25);
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-weight: 600; }
[data-testid="stMetricValue"] {
  font-family: 'Cormorant Garamond', Georgia, serif !important;
  font-size: 2.1rem !important;
  color: var(--gold-bright) !important;
}

div[data-testid="stExpander"] {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 14px;
}

.stTabs [data-baseweb="tab-list"] {
  gap: 8px;
  border-bottom: 1px solid var(--line);
}
.stTabs [data-baseweb="tab"] {
  font-weight: 700;
  color: var(--muted);
  padding: 12px 18px;
}
.stTabs [aria-selected="true"] {
  color: var(--gold-bright) !important;
}

.badge {
  display: inline-block;
  background: rgba(216, 179, 106, 0.12);
  border: 1px solid rgba(216, 179, 106, 0.28);
  color: var(--gold-bright);
  border-radius: 999px;
  padding: 0.16rem 0.65rem;
  font-size: 0.75rem;
  font-weight: 700;
}

.classic-footer {
  text-align: center;
  color: var(--muted);
  font-size: 0.82rem;
  padding: 1.7rem 0 0.5rem;
  border-top: 1px solid var(--line);
  margin-top: 2.8rem;
}

@media(max-width:700px) {
  .block-container { padding: 0.9rem 0.95rem 2.2rem; }
  .classic-hero { padding: 1.75rem 1.35rem; border-radius: 18px; }
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_atlas_field() -> None:
    """Subtle ambient gold nodes behind the app."""
    nodes = [
        ("9%", "16%", "18px", "22s", "0s", "24px", "-28px", "0.32"),
        ("86%", "22%", "26px", "26s", "-5s", "-26px", "24px", "0.24"),
        ("20%", "78%", "14px", "20s", "-8s", "30px", "-20px", "0.35"),
        ("78%", "74%", "22px", "25s", "-3s", "-20px", "-32px", "0.26"),
        ("52%", "12%", "12px", "21s", "-11s", "18px", "22px", "0.28"),
    ]
    markup = "".join(
        f'<span class="atlas-node" style="left:{l};top:{t};width:{s};height:{s};--dur:{d};--delay:{dl};--dx:{dx};--dy:{dy};--peak:{pk};"></span>'
        for l, t, s, d, dl, dx, dy, pk in nodes
    )
    st.markdown(f'<div class="atlas-field">{markup}</div>', unsafe_allow_html=True)


def render_header() -> None:
    st.markdown(
        """
        <section class="classic-hero">
          <div class="classic-ring"></div>
          <div class="kicker-pill">✦ Classic Edition · Personal Learning Atlas</div>
          <h1>SkillNova <span>AI</span></h1>
          <p>Structured, milestone-driven learning roadmaps tailored to your pace, current level, and weekly study hours—complete with curated resources, projects, and progress tracking.</p>
          <div class="hero-meta-row">
            <span class="hero-chip">Phased Weekly Plans</span>
            <span class="hero-chip">Capstone &amp; Mini Projects</span>
            <span class="hero-chip">Markdown Export</span>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_goal_builder():
    st.markdown(
        '<div class="sec-eyebrow">Goal Architect</div>'
        '<div class="sec-title">Design your learning path</div>'
        '<div class="sec-sub">Enter a skill and schedule to generate a structured curriculum.</div>',
        unsafe_allow_html=True,
    )
    with st.form("roadmap_form"):
        skill = st.text_input(
            "What skill do you want to master?",
            placeholder="e.g. System Design, PostgreSQL, UI/UX Architecture",
            max_chars=80,
        )
        c1, c2 = st.columns(2)
        with c1:
            level = st.selectbox("Your current level", LEVELS)
            duration = st.number_input("Learning duration", min_value=1, max_value=MAX_WEEKS, value=8, step=1)
        with c2:
            unit = st.selectbox("Duration unit", ["Weeks", "Months"])
            hours = st.number_input("Daily study hours", min_value=0.5, max_value=12.0, value=2.0, step=0.5)
        submitted = st.form_submit_button("Generate Classic Roadmap  →", use_container_width=True, type="primary")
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
            st.success("All milestones completed. Exceptional work.")
    st.markdown("#### Phase Breakdown")
    for name, p_done, p_total in phase_progress(roadmap):
        value = p_done / p_total if p_total else 0.0
        st.progress(value, text=f"{name}: {p_done}/{p_total}")
    st.button("Reset progress", on_click=reset_progress)


def render_welcome() -> None:
    with st.container(border=True):
        st.markdown("### Getting Started")
        st.markdown(
            "1. Choose your target skill, current level, and study pace above.\n"
            "2. Click **Generate Classic Roadmap** to build your phased plan.\n"
            "3. Track tasks inside the **Roadmap** tab and export anytime as Markdown."
        )


def render_footer() -> None:
    st.markdown(
        """
        <div class="classic-footer">
          SkillNova AI · Classic Edition · Powered by Streamlit &amp; Groq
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
        with st.spinner("Crafting your classic learning roadmap..."):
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
    render_atlas_field()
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
