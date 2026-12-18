"""
app.py - AI Skill Roadmap Generator (Streamlit UI - 3D Interactive Edition)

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

st.set_page_config(page_title="SkillNova AI | 3D Learning Atlas", page_icon="🧭", layout="wide")

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --bg: #070912;
  --surface: rgba(15, 20, 36, 0.72);
  --surface-strong: rgba(20, 26, 46, 0.88);
  --line: rgba(216, 179, 106, 0.24);
  --line-glow: rgba(167, 139, 250, 0.55);
  --ink: #f8f5ee;
  --muted: #a6b0c7;
  --gold: #e2be78;
  --violet: #a78bfa;
  --cyan: #38bdf8;
}

/* ---------------- Animated Aurora Mesh Background ---------------- */
.stApp {
  background: var(--bg);
  color: var(--ink);
  font-family: 'Plus Jakarta Sans', sans-serif;
  overflow-x: hidden;
}

.aurora-bg {
  position: fixed;
  inset: -25%;
  z-index: 0;
  pointer-events: none;
  background:
    radial-gradient(circle at 20% 25%, rgba(139, 92, 246, 0.22), transparent 36%),
    radial-gradient(circle at 80% 22%, rgba(226, 190, 120, 0.16), transparent 34%),
    radial-gradient(circle at 55% 78%, rgba(56, 189, 248, 0.15), transparent 38%),
    radial-gradient(circle at 18% 82%, rgba(236, 72, 153, 0.11), transparent 32%);
  filter: blur(48px);
  animation: auroraShift 20s ease-in-out infinite alternate;
}
@keyframes auroraShift {
  0% { transform: translate3d(0, 0, 0) scale(1) rotate(0deg); }
  50% { transform: translate3d(-4%, 3%, 0) scale(1.08) rotate(3deg); }
  100% { transform: translate3d(4%, -3%, 0) scale(1.04) rotate(-3deg); }
}

/* Subtle 3D Grid Floor Horizon */
.grid-floor {
  position: fixed;
  left: -50%;
  right: -50%;
  bottom: -18vh;
  height: 55vh;
  z-index: 0;
  pointer-events: none;
  background-image:
    linear-gradient(to right, rgba(226, 190, 120, 0.08) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(167, 139, 250, 0.08) 1px, transparent 1px);
  background-size: 64px 64px;
  transform: perspective(700px) rotateX(68deg);
  mask-image: linear-gradient(to top, rgba(0, 0, 0, 0.75), transparent 82%);
  -webkit-mask-image: linear-gradient(to top, rgba(0, 0, 0, 0.75), transparent 82%);
  animation: gridScroll 14s linear infinite;
}
@keyframes gridScroll {
  from { background-position: 0 0; }
  to { background-position: 0 64px; }
}

/* Floating 3D Geometric Prisms (Zero Petals) */
.prism-layer {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  perspective: 1200px;
  overflow: hidden;
}
.prism-3d {
  position: absolute;
  border: 1px solid rgba(226, 190, 120, 0.28);
  background: linear-gradient(135deg, rgba(226, 190, 120, 0.08), rgba(167, 139, 250, 0.05));
  box-shadow: 0 0 24px rgba(167, 139, 250, 0.14);
  transform-style: preserve-3d;
  animation: floatPrism var(--dur, 18s) ease-in-out var(--delay, 0s) infinite;
}
@keyframes floatPrism {
  0% { transform: translate3d(0, 0, 0) rotateX(0deg) rotateY(0deg) rotateZ(0deg); opacity: 0.22; }
  50% { transform: translate3d(var(--dx, 24px), var(--dy, -40px), 60px) rotateX(180deg) rotateY(140deg) rotateZ(45deg); opacity: 0.55; }
  100% { transform: translate3d(0, 0, 0) rotateX(360deg) rotateY(280deg) rotateZ(90deg); opacity: 0.22; }
}

/* ---------------- Main Container ---------------- */
.block-container {
  position: relative;
  z-index: 2;
  max-width: 1140px;
  padding-top: 1.5rem;
  padding-bottom: 3.5rem;
}

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

/* ---------------- 3D Hero with Gyroscope ---------------- */
.hero-scene {
  perspective: 1500px;
  margin-bottom: 1.7rem;
}
.hero-card {
  position: relative;
  display: grid;
  grid-template-columns: 1.35fr 0.65fr;
  align-items: center;
  gap: 1.5rem;
  overflow: hidden;
  padding: 2.6rem 2.8rem;
  border-radius: 26px;
  background: linear-gradient(135deg, rgba(16, 21, 38, 0.90) 0%, rgba(27, 24, 54, 0.86) 55%, rgba(36, 30, 32, 0.88) 100%);
  border: 1px solid var(--line);
  box-shadow:
    0 30px 70px rgba(0, 0, 0, 0.55),
    inset 0 1px 0 rgba(255, 255, 255, 0.16);
  transform-style: preserve-3d;
  transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.35s ease, box-shadow 0.45s ease;
}
.hero-card:hover {
  transform: rotateX(3deg) rotateY(-3deg) translateY(-4px);
  border-color: var(--line-glow);
  box-shadow:
    0 40px 85px rgba(0, 0, 0, 0.65),
    0 0 40px rgba(167, 139, 250, 0.18),
    inset 0 1px 0 rgba(255, 255, 255, 0.24);
}
.hero-copy {
  position: relative;
  z-index: 2;
  transform: translateZ(28px);
}
.kicker-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  font-size: 0.72rem;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  font-weight: 700;
  color: var(--gold);
  border: 1px solid rgba(226, 190, 120, 0.34);
  background: rgba(226, 190, 120, 0.08);
  padding: 0.36rem 0.88rem;
  border-radius: 999px;
  margin-bottom: 0.95rem;
}
.hero-card h1 {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: clamp(2.65rem, 5.2vw, 4rem);
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.02;
  margin: 0;
  color: var(--ink);
}
.hero-card h1 span {
  background: linear-gradient(120deg, #f5dca4 0%, #c4b5fd 55%, #7dd3fc 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  font-style: italic;
}
.hero-card p {
  margin: 0.9rem 0 0;
  max-width: 580px;
  color: var(--muted);
  font-size: 1rem;
  line-height: 1.68;
}
.hero-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.65rem;
  margin-top: 1.4rem;
}
.hero-chip {
  font-size: 0.78rem;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.14);
  padding: 0.4rem 0.85rem;
  border-radius: 10px;
  backdrop-filter: blur(8px);
}

/* 3D Gyroscope Visual */
.gyro-wrap {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 220px;
  perspective: 900px;
  transform: translateZ(42px);
}
.gyro {
  position: relative;
  width: 175px;
  height: 175px;
  transform-style: preserve-3d;
  animation: gyroFloat 5s ease-in-out infinite;
}
@keyframes gyroFloat {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-10px); }
}
.gyro-ring {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  border: 2px solid transparent;
  transform-style: preserve-3d;
}
.gyro-ring.r1 {
  border-color: rgba(226, 190, 120, 0.65);
  box-shadow: 0 0 18px rgba(226, 190, 120, 0.28);
  animation: spin1 8s linear infinite;
}
.gyro-ring.r2 {
  inset: 16px;
  border-color: rgba(167, 139, 250, 0.72);
  box-shadow: 0 0 20px rgba(167, 139, 250, 0.32);
  animation: spin2 10s linear infinite;
}
.gyro-ring.r3 {
  inset: 34px;
  border-color: rgba(56, 189, 248, 0.72);
  box-shadow: 0 0 18px rgba(56, 189, 248, 0.3);
  animation: spin3 6.5s linear infinite;
}
.gyro-core {
  position: absolute;
  width: 34px;
  height: 34px;
  top: 50%;
  left: 50%;
  margin: -17px 0 0 -17px;
  border-radius: 50%;
  background: radial-gradient(circle at 30% 30%, #ffffff, #f5dca4 42%, #8b5cf6 90%);
  box-shadow: 0 0 32px rgba(226, 190, 120, 0.85), 0 0 65px rgba(139, 92, 246, 0.55);
  animation: pulseCore 3s ease-in-out infinite;
}
@keyframes spin1 { from { transform: rotateX(68deg) rotateY(15deg) rotateZ(0deg); } to { transform: rotateX(68deg) rotateY(15deg) rotateZ(360deg); } }
@keyframes spin2 { from { transform: rotateX(20deg) rotateY(72deg) rotateZ(0deg); } to { transform: rotateX(20deg) rotateY(72deg) rotateZ(360deg); } }
@keyframes spin3 { from { transform: rotateX(45deg) rotateY(-45deg) rotateZ(360deg); } to { transform: rotateX(45deg) rotateY(-45deg) rotateZ(0deg); } }
@keyframes pulseCore { 0%, 100% { transform: scale(0.92); } 50% { transform: scale(1.16); } }

/* ---------------- Section Titles ---------------- */
.sec-eyebrow {
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.2em;
  color: var(--gold);
  font-weight: 700;
  margin-bottom: 0.25rem;
}
.sec-title {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 2.05rem;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.08;
  margin: 0 0 0.3rem;
}
.sec-sub {
  color: var(--muted);
  font-size: 0.93rem;
  margin-bottom: 1.15rem;
}

/* ---------------- 3D Interactive Glass Cards ---------------- */
div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--surface) !important;
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  border: 1px solid var(--line) !important;
  border-radius: 22px !important;
  box-shadow: 0 18px 42px rgba(0, 0, 0, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.08);
  transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.3s ease, box-shadow 0.3s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
  transform: perspective(1000px) translateY(-5px) rotateX(1.5deg);
  border-color: var(--line-glow) !important;
  box-shadow: 0 26px 52px rgba(0, 0, 0, 0.46), 0 0 26px rgba(167, 139, 250, 0.14);
}

.stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {
  border-radius: 12px !important;
  background: rgba(8, 11, 20, 0.84) !important;
  border-color: rgba(255, 255, 255, 0.14) !important;
  color: var(--ink) !important;
  min-height: 46px;
}
.stTextInput input:focus, .stNumberInput input:focus {
  border-color: var(--gold) !important;
  box-shadow: 0 0 0 1px var(--gold), 0 0 16px rgba(226, 190, 120, 0.22) !important;
}
.stTextInput label, .stSelectbox label, .stNumberInput label {
  font-weight: 600 !important;
  color: var(--ink) !important;
}

/* Shimmer Primary Button */
.stButton button[kind="primary"], .stFormSubmitButton button {
  border: 1px solid rgba(245, 220, 164, 0.4) !important;
  border-radius: 13px !important;
  background: linear-gradient(110deg, #b88b3d 0%, #f0d59c 35%, #a78bfa 70%, #b88b3d 100%) !important;
  background-size: 240% auto !important;
  color: #090c14 !important;
  font-weight: 800 !important;
  letter-spacing: 0.02em;
  min-height: 49px;
  box-shadow: 0 12px 28px rgba(167, 139, 250, 0.25);
  transition: background-position 0.45s ease, transform 0.22s ease, box-shadow 0.22s ease;
}
.stButton button[kind="primary"]:hover, .stFormSubmitButton button:hover {
  background-position: right center !important;
  transform: translateY(-2px) scale(1.01);
  box-shadow: 0 18px 36px rgba(226, 190, 120, 0.34);
}

/* 3D Metric Cards */
[data-testid="stMetric"] {
  background: var(--surface-strong);
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 1.05rem 1.2rem;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.28);
  transition: transform 0.26s ease, border-color 0.26s ease;
}
[data-testid="stMetric"]:hover {
  transform: translateY(-4px);
  border-color: var(--gold);
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-weight: 600; }
[data-testid="stMetricValue"] {
  font-family: 'Cormorant Garamond', Georgia, serif !important;
  font-size: 2.2rem !important;
  color: var(--gold) !important;
}

div[data-testid="stExpander"] {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 15px;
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
  color: var(--gold) !important;
}

.badge {
  display: inline-block;
  background: rgba(167, 139, 250, 0.14);
  border: 1px solid rgba(167, 139, 250, 0.34);
  color: #ddd6fe;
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

@media(max-width: 820px) {
  .hero-card { grid-template-columns: 1fr; padding: 1.8rem 1.4rem; }
  .gyro-wrap { height: 155px; }
  .gyro { width: 130px; height: 130px; }
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_background_layers() -> None:
    """Aurora mesh, perspective grid floor, and 3D floating prisms."""
    prisms = [
        ("7%", "18%", "22px", "19s", "0s", "28px", "-36px"),
        ("88%", "20%", "30px", "23s", "-4s", "-30px", "32px"),
        ("16%", "74%", "18px", "17s", "-7s", "34px", "-28px"),
        ("82%", "76%", "26px", "21s", "-2s", "-24px", "-38px"),
        ("48%", "12%", "16px", "20s", "-9s", "20px", "24px"),
        ("62%", "84%", "14px", "18s", "-5s", "-18px", "-26px"),
    ]
    prism_html = "".join(
        f'<span class="prism-3d" style="left:{l};top:{t};width:{s};height:{s};--dur:{d};--delay:{dl};--dx:{dx};--dy:{dy};"></span>'
        for l, t, s, d, dl, dx, dy in prisms
    )
    st.markdown(
        f"""
        <div class="aurora-bg"></div>
        <div class="grid-floor"></div>
        <div class="prism-layer">{prism_html}</div>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        """
        <div class="hero-scene">
          <section class="hero-card">
            <div class="hero-copy">
              <div class="kicker-pill">✦ Interactive 3D Edition · Learning Atlas</div>
              <h1>SkillNova <span>AI</span></h1>
              <p>Transform any ambition into an actionable, milestone-driven curriculum shaped around your current level, timeline, and daily focus.</p>
              <div class="hero-badges">
                <span class="hero-chip">3D Orbital Interface</span>
                <span class="hero-chip">Phased Weekly Plans</span>
                <span class="hero-chip">Markdown Export</span>
              </div>
            </div>
            <div class="gyro-wrap" aria-hidden="true">
              <div class="gyro">
                <div class="gyro-ring r1"></div>
                <div class="gyro-ring r2"></div>
                <div class="gyro-ring r3"></div>
                <div class="gyro-core"></div>
              </div>
            </div>
          </section>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_goal_builder():
    st.markdown(
        '<div class="sec-eyebrow">Goal Architect</div>'
        '<div class="sec-title">Design your learning path</div>'
        '<div class="sec-sub">Define your target skill and pace to generate a structured roadmap.</div>',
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
        submitted = st.form_submit_button("Generate 3D Learning Roadmap  →", use_container_width=True, type="primary")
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
            "1. Enter your target skill, current level, and study schedule above.\n"
            "2. Click **Generate 3D Learning Roadmap** to build your phased plan.\n"
            "3. Track tasks inside the **Roadmap** tab and export anytime as Markdown."
        )


def render_footer() -> None:
    st.markdown(
        """
        <div class="classic-footer">
          SkillNova AI · 3D Interactive Edition · Powered by Streamlit &amp; Groq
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
    render_background_layers()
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
