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
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --bg: #070912;
  --surface: rgba(15, 20, 36, 0.78);
  --surface-strong: rgba(20, 26, 46, 0.92);
  --line: rgba(216, 179, 106, 0.24);
  --line-glow: rgba(167, 139, 250, 0.52);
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
    radial-gradient(circle at 55% 78%, rgba(56, 189, 248, 0.14), transparent 38%);
  filter: blur(48px);
  animation: auroraShift 20s ease-in-out infinite alternate;
}
@keyframes auroraShift {
  0% { transform: translate3d(0, 0, 0) scale(1); }
  50% { transform: translate3d(-3%, 2%, 0) scale(1.06); }
  100% { transform: translate3d(3%, -2%, 0) scale(1.04); }
}

/* Subtle Comet Streak */
.comet-layer {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  overflow: hidden;
}
.comet {
  position: absolute;
  top: 14%;
  left: -18%;
  width: 170px;
  height: 1.5px;
  background: linear-gradient(90deg, transparent, rgba(245, 220, 164, 0.85), rgba(167, 139, 250, 0.5), transparent);
  transform: rotate(16deg);
  opacity: 0;
  animation: cometSweep 11s ease-in-out infinite;
}
.comet.c2 {
  top: 62%;
  animation-delay: 5.5s;
  width: 130px;
}
@keyframes cometSweep {
  0% { left: -20%; opacity: 0; }
  8% { opacity: 0.75; }
  36% { left: 115%; opacity: 0; }
  100% { left: 115%; opacity: 0; }
}

.grid-floor {
  position: fixed;
  left: -50%;
  right: -50%;
  bottom: -18vh;
  height: 52vh;
  z-index: 0;
  pointer-events: none;
  background-image:
    linear-gradient(to right, rgba(226, 190, 120, 0.07) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(167, 139, 250, 0.07) 1px, transparent 1px);
  background-size: 60px 60px;
  transform: perspective(700px) rotateX(68deg);
  mask-image: linear-gradient(to top, rgba(0, 0, 0, 0.65), transparent 82%);
  -webkit-mask-image: linear-gradient(to top, rgba(0, 0, 0, 0.65), transparent 82%);
  animation: gridDrift 18s linear infinite;
}
@keyframes gridDrift {
  from { background-position: 0 0; }
  to { background-position: 0 60px; }
}

.prism-layer {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  overflow: hidden;
}
.prism-3d {
  position: absolute;
  border: 1px solid rgba(226, 190, 120, 0.22);
  background: linear-gradient(135deg, rgba(226, 190, 120, 0.06), rgba(167, 139, 250, 0.04));
  animation: floatPrism var(--dur, 20s) ease-in-out var(--delay, 0s) infinite;
}
@keyframes floatPrism {
  0% { transform: translate3d(0, 0, 0) rotate(0deg); opacity: 0.18; }
  50% { transform: translate3d(var(--dx, 18px), var(--dy, -28px), 0) rotate(160deg); opacity: 0.42; }
  100% { transform: translate3d(0, 0, 0) rotate(320deg); opacity: 0.18; }
}

/* ---------------- Main Container ---------------- */
.block-container {
  position: relative;
  z-index: 2;
  max-width: 1140px;
  padding-top: 1.25rem;
  padding-bottom: 3rem;
}

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

@keyframes settleUp {
  from { opacity: 0; transform: translateY(14px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ---------------- Hero with Roadmap Path Visual ---------------- */
.hero-scene {
  perspective: 1400px;
  margin-bottom: 1.35rem;
  animation: settleUp 0.65s cubic-bezier(0.22, 1, 0.36, 1) both;
}
.hero-card {
  position: relative;
  display: grid;
  grid-template-columns: 1.38fr 0.62fr;
  align-items: center;
  gap: 1.5rem;
  overflow: hidden;
  padding: 2.35rem 2.6rem;
  border-radius: 24px;
  background: linear-gradient(135deg, rgba(16, 21, 38, 0.94) 0%, rgba(27, 24, 54, 0.90) 58%, rgba(36, 30, 32, 0.92) 100%);
  border: 1px solid var(--line);
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.14);
  transition: transform 0.35s ease, border-color 0.3s ease;
}
.hero-card::before {
  content: "";
  position: absolute;
  top: 0;
  left: -45%;
  width: 45%;
  height: 2px;
  background: linear-gradient(90deg, transparent, var(--gold), var(--violet), transparent);
  animation: topSweep 5.5s ease-in-out infinite;
}
@keyframes topSweep {
  0% { left: -45%; opacity: 0; }
  20% { opacity: 1; }
  80% { opacity: 1; }
  100% { left: 115%; opacity: 0; }
}
.hero-card:hover {
  transform: translateY(-2px);
  border-color: var(--line-glow);
}
.kicker-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.68rem;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  font-weight: 700;
  color: var(--gold);
  border: 1px solid rgba(226, 190, 120, 0.32);
  background: rgba(226, 190, 120, 0.08);
  padding: 0.32rem 0.78rem;
  border-radius: 999px;
  margin-bottom: 0.8rem;
}
.hero-card h1 {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: clamp(2.35rem, 5vw, 3.8rem);
  font-weight: 700;
  line-height: 1.03;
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
  margin: 0.75rem 0 0;
  max-width: 580px;
  color: var(--muted);
  font-size: 0.96rem;
  line-height: 1.6;
}
.hero-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 1.15rem;
}
.hero-chip {
  font-size: 0.74rem;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.14);
  padding: 0.32rem 0.72rem;
  border-radius: 999px;
  white-space: nowrap;
  transition: border-color 0.25s ease, transform 0.25s ease;
}
.hero-chip:hover {
  border-color: var(--gold);
  transform: translateY(-1px);
}

/* Animated Roadmap Path Visual with Travelling Beam */
.path-visual {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding: 1.15rem;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(226, 190, 120, 0.22);
  overflow: hidden;
}
.path-beam {
  position: absolute;
  left: 1.6rem;
  top: 1.4rem;
  bottom: 1.4rem;
  width: 2px;
  background: linear-gradient(180deg, rgba(226, 190, 120, 0.2), rgba(167, 139, 250, 0.45), rgba(56, 189, 248, 0.2));
}
.path-beam::after {
  content: "";
  position: absolute;
  left: -2px;
  top: 0;
  width: 6px;
  height: 26px;
  border-radius: 999px;
  background: #f5dca4;
  box-shadow: 0 0 14px #f5dca4;
  animation: beamDrop 3.6s ease-in-out infinite;
}
@keyframes beamDrop {
  0% { top: 0%; opacity: 0; }
  15% { opacity: 1; }
  85% { opacity: 1; }
  100% { top: 88%; opacity: 0; }
}
.path-step {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 0.7rem;
  font-size: 0.86rem;
  font-weight: 600;
  color: var(--ink);
  padding: 0.55rem 0.8rem;
  border-radius: 12px;
  background: rgba(12, 16, 30, 0.78);
  border: 1px solid rgba(255, 255, 255, 0.09);
  animation: floatStep 4.8s ease-in-out infinite;
}
.path-step.s2 { animation-delay: 0.6s; }
.path-step.s3 { animation-delay: 1.2s; }
.p-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--gold);
  box-shadow: 0 0 12px rgba(226, 190, 120, 0.85);
  flex-shrink: 0;
  animation: dotPulse 2.8s ease-in-out infinite;
}
.s2 .p-dot { background: var(--violet); box-shadow: 0 0 12px rgba(167, 139, 250, 0.85); animation-delay: 0.5s; }
.s3 .p-dot { background: var(--cyan); box-shadow: 0 0 12px rgba(56, 189, 248, 0.85); animation-delay: 1s; }
@keyframes floatStep {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-4px); }
}
@keyframes dotPulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.28); }
}

/* ---------------- Section Titles ---------------- */
.sec-eyebrow {
  font-size: 0.7rem;
  text-transform: uppercase;
  letter-spacing: 0.18em;
  color: var(--gold);
  font-weight: 700;
  margin-bottom: 0.2rem;
}
.sec-title {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: clamp(1.65rem, 4.5vw, 2.1rem);
  font-weight: 700;
  color: var(--ink);
  line-height: 1.1;
  margin: 0 0 0.25rem;
}
.sec-sub {
  color: var(--muted);
  font-size: 0.88rem;
  margin-bottom: 0.95rem;
}

/* ---------------- Cards, Sheen & Inputs ---------------- */
div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {
  position: relative;
  overflow: hidden;
  background: var(--surface) !important;
  backdrop-filter: blur(16px);
  border: 1px solid var(--line) !important;
  border-radius: 20px !important;
  box-shadow: 0 14px 36px rgba(0, 0, 0, 0.32);
  animation: settleUp 0.55s ease both;
  transition: transform 0.28s ease, border-color 0.28s ease, box-shadow 0.28s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
  transform: translateY(-3px);
  border-color: var(--line-glow) !important;
  box-shadow: 0 22px 44px rgba(0, 0, 0, 0.42), 0 0 22px rgba(167, 139, 250, 0.12);
}

.stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {
  border-radius: 12px !important;
  background: rgba(8, 11, 20, 0.86) !important;
  border-color: rgba(255, 255, 255, 0.14) !important;
  color: var(--ink) !important;
  min-height: 46px;
  transition: border-color 0.22s ease, box-shadow 0.22s ease;
}
.stTextInput input:focus, .stNumberInput input:focus {
  border-color: var(--gold) !important;
  box-shadow: 0 0 0 1px var(--gold), 0 0 14px rgba(226, 190, 120, 0.2) !important;
}
.stTextInput div[data-testid="InputInstructions"] {
  font-size: 0.74rem !important;
  color: var(--muted) !important;
  margin-top: 0.25rem !important;
}
.stTextInput label, .stSelectbox label, .stNumberInput label {
  font-weight: 600 !important;
  color: var(--ink) !important;
  font-size: 0.88rem !important;
}

.stButton button[kind="primary"], .stFormSubmitButton button {
  border: 1px solid rgba(245, 220, 164, 0.38) !important;
  border-radius: 13px !important;
  background: linear-gradient(110deg, #b88b3d 0%, #f0d59c 45%, #a78bfa 100%) !important;
  background-size: 220% auto !important;
  color: #090c14 !important;
  font-weight: 800 !important;
  min-height: 48px;
  transition: background-position 0.4s ease, transform 0.2s ease, box-shadow 0.2s ease;
}
.stButton button[kind="primary"]:hover, .stFormSubmitButton button:hover {
  background-position: right center !important;
  transform: translateY(-2px);
  box-shadow: 0 14px 28px rgba(226, 190, 120, 0.28);
}

[data-testid="stMetric"] {
  background: var(--surface-strong);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 0.9rem 1rem;
  transition: transform 0.25s ease, border-color 0.25s ease;
}
[data-testid="stMetric"]:hover {
  transform: translateY(-3px);
  border-color: var(--gold);
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-weight: 600; font-size: 0.82rem; }
[data-testid="stMetricValue"] {
  font-family: 'Cormorant Garamond', Georgia, serif !important;
  font-size: 1.95rem !important;
  color: var(--gold) !important;
}

div[data-testid="stExpander"] {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 14px;
}
.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid var(--line); }
.stTabs [data-baseweb="tab"] { font-weight: 700; color: var(--muted); padding: 10px 14px; }
.stTabs [aria-selected="true"] { color: var(--gold) !important; }

.badge {
  display: inline-block;
  background: rgba(167, 139, 250, 0.14);
  border: 1px solid rgba(167, 139, 250, 0.32);
  color: #ddd6fe;
  border-radius: 999px;
  padding: 0.14rem 0.6rem;
  font-size: 0.74rem;
  font-weight: 700;
}

.classic-footer {
  text-align: center;
  color: var(--muted);
  font-size: 0.8rem;
  padding: 1.5rem 0 0.5rem;
  border-top: 1px solid var(--line);
  margin-top: 2.4rem;
}

/* ---------------- Mobile Refinements ---------------- */
@media (max-width: 820px) {
  .block-container { padding: 0.7rem 0.8rem 2.6rem !important; }
  .hero-card {
    grid-template-columns: 1fr;
    gap: 1rem;
    padding: 1.35rem 1.15rem;
    border-radius: 20px;
  }
  .hero-card p { font-size: 0.9rem; line-height: 1.52; }
  .hero-badges { gap: 0.4rem; margin-top: 0.85rem; }
  .hero-chip { font-size: 0.69rem; padding: 0.25rem 0.58rem; }
  .path-visual {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.45rem;
    padding: 0.65rem;
    border-radius: 14px;
  }
  .path-beam {
    top: 0;
    bottom: auto;
    left: 0;
    right: 0;
    width: auto;
    height: 2px;
  }
  .path-beam::after {
    left: 0;
    top: -2px;
    width: 36px;
    height: 6px;
    animation: beamSlideX 3.6s ease-in-out infinite;
  }
  @keyframes beamSlideX {
    0% { left: 0%; opacity: 0; }
    15% { opacity: 1; }
    85% { opacity: 1; }
    100% { left: 86%; opacity: 0; }
  }
  .path-step {
    flex-direction: column;
    justify-content: center;
    text-align: center;
    gap: 0.32rem;
    font-size: 0.72rem;
    padding: 0.5rem 0.35rem;
    border-radius: 10px;
    animation: none;
  }
  .prism-layer, .comet-layer { display: none; }
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_background_layers() -> None:
    prisms = [
        ("7%", "18%", "22px", "19s", "0s", "24px", "-32px"),
        ("88%", "20%", "28px", "23s", "-4s", "-26px", "28px"),
        ("16%", "74%", "18px", "17s", "-7s", "30px", "-24px"),
        ("82%", "76%", "24px", "21s", "-2s", "-22px", "-34px"),
    ]
    prism_html = "".join(
        f'<span class="prism-3d" style="left:{l};top:{t};width:{s};height:{s};--dur:{d};--delay:{dl};--dx:{dx};--dy:{dy};"></span>'
        for l, t, s, d, dl, dx, dy in prisms
    )
    st.markdown(
        f"""
        <div class="aurora-bg"></div>
        <div class="comet-layer"><span class="comet"></span><span class="comet c2"></span></div>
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
              <div class="kicker-pill">✦ Your Personal Learning Atlas</div>
              <h1>SkillNova <span>AI</span></h1>
              <p>Transform any ambition into a clear, milestone-driven curriculum shaped around your level, timeline, and daily focus.</p>
              <div class="hero-badges">
                <span class="hero-chip">Weekly Plans</span>
                <span class="hero-chip">Resources</span>
                <span class="hero-chip">Progress</span>
              </div>
            </div>
            <div class="path-visual" aria-hidden="true">
              <div class="path-beam"></div>
              <div class="path-step s1"><span class="p-dot"></span><span>Define Goal</span></div>
              <div class="path-step s2"><span class="p-dot"></span><span>Milestones</span></div>
              <div class="path-step s3"><span class="p-dot"></span><span>Projects</span></div>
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
            "2. Click **Build My Roadmap** to generate your phased plan.\n"
            "3. Track tasks inside the **Roadmap** tab and export anytime as Markdown."
        )


def render_footer() -> None:
    st.markdown(
        """
        <div class="classic-footer">
          SkillNova AI · Your Personal Learning Atlas · Powered by Streamlit &amp; Groq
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
