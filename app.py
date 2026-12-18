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

# Must be the first Streamlit call
st.set_page_config(page_title="SkillNova AI | Learning Atlas", page_icon="🧭", layout="wide")

# ----------------------------- Royal Aurora CSS -------------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

:root {
  --ink: #f5f3ff;
  --muted: #b6afd9;
  --bg: #0c0d1d;
  --surface: rgba(23, 25, 54, 0.78);
  --line: rgba(167, 139, 250, 0.24);
  --accent: #a78bfa;
  --accent-2: #f472b6;
}

.stApp {
  background:
    radial-gradient(920px circle at 12% 8%, rgba(167, 139, 250, 0.18), transparent 46%),
    radial-gradient(860px circle at 88% 18%, rgba(244, 114, 182, 0.13), transparent 48%),
    radial-gradient(950px circle at 52% 96%, rgba(56, 189, 248, 0.10), transparent 52%),
    var(--bg);
  color: var(--ink);
  font-family: 'DM Sans', sans-serif;
  overflow-x: hidden;
}

/* Subtle non-intrusive floating light orbs (no petals) */
.aurora-orbs {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}
.aurora-orb {
  position: absolute;
  bottom: -90px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(167, 139, 250, 0.55) 0%, rgba(244, 114, 182, 0.16) 45%, transparent 72%);
  filter: blur(2px);
  opacity: 0;
  animation: riseOrb var(--dur, 20s) linear var(--delay, 0s) infinite;
}
@keyframes riseOrb {
  0% { transform: translate3d(0, 0, 0) scale(0.75); opacity: 0; }
  16% { opacity: var(--peak, 0.34); }
  55% { transform: translate3d(var(--drift, 26px), -56vh, 0) scale(1.05); opacity: var(--peak, 0.34); }
  88% { opacity: 0.12; }
  100% { transform: translate3d(calc(var(--drift, 26px) * -0.4), -114vh, 0) scale(0.85); opacity: 0; }
}

.block-container {
  position: relative;
  z-index: 1;
  max-width: 1120px;
  padding-top: 1.85rem;
  padding-bottom: 3rem;
}

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

.hero {
  position: relative;
  overflow: hidden;
  padding: 2.5rem 2.65rem;
  border-radius: 28px;
  margin: 0 0 1.65rem;
  color: #fff;
  background: linear-gradient(125deg, #14122e 0%, #261b4d 54%, #3c2263 100%);
  border: 1px solid var(--line);
  box-shadow:
    0 24px 60px rgba(4, 5, 16, 0.45),
    inset 0 1px 0 rgba(255, 255, 255, 0.14);
}
.hero:before {
  content: "";
  position: absolute;
  width: 350px;
  height: 350px;
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 50%;
  right: -80px;
  top: -175px;
  box-shadow: 0 0 0 30px rgba(255, 255, 255, 0.03), 0 0 0 64px rgba(255, 255, 255, 0.02);
}
.hero:after {
  content: "";
  position: absolute;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--accent-2);
  right: 19%;
  top: 28%;
  box-shadow: 0 0 24px var(--accent-2);
  animation: pulseBeacon 4s ease-in-out infinite;
}
@keyframes pulseBeacon {
  0%, 100% { transform: translateY(0) scale(1); opacity: 0.7; }
  50% { transform: translateY(12px) scale(1.22); opacity: 1; }
}

.eyebrow {
  font-size: 0.76rem;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--accent);
  font-weight: 700;
  margin-bottom: 0.75rem;
}
.hero h1 {
  font-family: 'Manrope', sans-serif;
  font-size: clamp(2.15rem, 5vw, 3.5rem);
  font-weight: 800;
  letter-spacing: -0.045em;
  line-height: 1.07;
  margin: 0;
  color: #fff;
}
.hero p {
  font-size: 1.02rem;
  color: rgba(245, 243, 255, 0.85);
  margin: 0.88rem 0 0;
  max-width: 630px;
  line-height: 1.65;
}
.hero-tag {
  display: inline-block;
  margin-top: 1.35rem;
  padding: 0.44rem 0.92rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 999px;
  color: #fff;
  font-size: 0.8rem;
  background: rgba(255, 255, 255, 0.07);
  backdrop-filter: blur(8px);
}

.section-kicker {
  color: var(--accent);
  font-size: 0.74rem;
  font-weight: 800;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  margin-bottom: 0.28rem;
}
.section-title {
  font-family: 'Manrope', sans-serif;
  font-size: 1.55rem;
  font-weight: 800;
  color: var(--ink);
  letter-spacing: -0.03em;
  margin: 0 0 0.35rem;
}
.helper {
  color: var(--muted);
  font-size: 0.93rem;
  margin-bottom: 1.15rem;
}

div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--surface) !important;
  backdrop-filter: blur(14px);
  border: 1px solid var(--line) !important;
  border-radius: 20px !important;
  box-shadow: 0 14px 36px rgba(4, 5, 16, 0.32);
  transition: transform 0.22s ease, border-color 0.22s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
  transform: translateY(-2px);
  border-color: rgba(167, 139, 250, 0.48) !important;
}

.stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {
  border-radius: 12px !important;
  background: rgba(12, 13, 29, 0.75) !important;
  border-color: var(--line) !important;
  color: var(--ink) !important;
  min-height: 46px;
}
.stTextInput label, .stSelectbox label, .stNumberInput label {
  font-weight: 650 !important;
  color: var(--ink) !important;
}

.stButton button[kind="primary"], .stFormSubmitButton button {
  border: 0 !important;
  border-radius: 12px !important;
  background: linear-gradient(105deg, #8b5cf6, #ec4899) !important;
  color: #ffffff !important;
  font-weight: 800 !important;
  min-height: 48px;
  box-shadow: 0 12px 26px rgba(139, 92, 246, 0.32);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.stButton button[kind="primary"]:hover, .stFormSubmitButton button:hover {
  transform: translateY(-2px);
  box-shadow: 0 18px 34px rgba(236, 72, 153, 0.34);
}

[data-testid="stMetric"] {
  background: var(--surface);
  backdrop-filter: blur(12px);
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 1rem 1.15rem;
  box-shadow: 0 10px 28px rgba(4, 5, 16, 0.26);
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-weight: 650; }
[data-testid="stMetricValue"] { color: var(--ink) !important; font-family: 'Manrope', sans-serif; }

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
  color: var(--accent) !important;
}

.badge {
  display: inline-block;
  background: rgba(167, 139, 250, 0.14);
  border: 1px solid var(--line);
  color: var(--accent);
  border-radius: 999px;
  padding: 0.18rem 0.66rem;
  font-size: 0.76rem;
  font-weight: 700;
}
.footer {
  text-align: center;
  color: var(--muted);
  font-size: 0.84rem;
  padding: 1.7rem 0 0.6rem;
  border-top: 1px solid var(--line);
  margin-top: 2.6rem;
}
@media(max-width:700px) {
  .block-container { padding: 1rem 1rem 2rem; }
  .hero { padding: 1.75rem 1.35rem; border-radius: 20px; }
  .hero p { font-size: 0.94rem; }
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_aurora_orbs() -> None:
    """Subtle floating aurora orbs behind the UI."""
    orbs = [
        ("7%", "19s", "0s", "26px", "14px", "0.30"),
        ("20%", "24s", "-6s", "-22px", "22px", "0.24"),
        ("36%", "21s", "-10s", "32px", "12px", "0.36"),
        ("54%", "27s", "-4s", "-18px", "26px", "0.20"),
        ("71%", "20s", "-13s", "24px", "14px", "0.32"),
        ("85%", "25s", "-8s", "-28px", "18px", "0.26"),
        ("94%", "22s", "-3s", "16px", "12px", "0.28"),
    ]
    nodes = "".join(
        f'<span class="aurora-orb" style="left:{l};width:{s};height:{s};--dur:{d};--delay:{dl};--drift:{dr};--peak:{pk};"></span>'
        for l, d, dl, dr, s, pk in orbs
    )
    st.markdown(f'<div class="aurora-orbs">{nodes}</div>', unsafe_allow_html=True)


# ----------------------------- UI pieces ---------------------------------
def render_header() -> None:
    """SkillNova hero with Royal Aurora identity."""
    st.markdown(
        """
        <section class="hero">
          <div class="eyebrow">YOUR PERSONAL LEARNING ATLAS · ROYAL AURORA</div>
          <h1>SkillNova <span style="color:#f472b6">AI</span></h1>
          <p>Turn your ambition into a clear, achievable learning journey. Build skills with a roadmap shaped around your goals, level and time.</p>
          <span class="hero-tag">✦ Learn with direction · Grow with confidence</span>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar():
    """Main-page goal builder. Returns the submitted roadmap preferences."""
    st.markdown(
        '<div class="section-kicker">START YOUR JOURNEY</div>'
        '<div class="section-title">Design your learning path</div>'
        '<div class="helper">Tell us what you want to learn. SkillNova will map out the next steps.</div>',
        unsafe_allow_html=True,
    )
    with st.form("roadmap_form"):
        skill = st.text_input(
            "What skill do you want to master?",
            placeholder="e.g. Python, UI/UX design, data science",
            max_chars=80,
        )
        c1, c2 = st.columns(2)
        with c1:
            level = st.selectbox("Your current level", LEVELS)
            duration = st.number_input("Learning duration", min_value=1, max_value=MAX_WEEKS, value=8, step=1)
        with c2:
            unit = st.selectbox("Duration unit", ["Weeks", "Months"])
            hours = st.number_input("Daily study hours", min_value=0.5, max_value=12.0, value=2.0, step=0.5)
        submitted = st.form_submit_button("Build my learning roadmap  →", use_container_width=True, type="primary")
    st.caption("A practical plan with weekly milestones, curated resources and projects.")
    return submitted, skill, level, int(duration), unit, float(hours)


def render_metrics(roadmap: dict) -> None:
    """Three metric cards: weeks, hours, projects."""
    weeks, hours, projects = roadmap_stats(roadmap)
    c1, c2, c3 = st.columns(3)
    c1.metric("📅 Total Weeks", weeks)
    c2.metric("⏱️ Total Hours", f"{hours:g}")
    c3.metric("🛠️ Projects", projects)


def render_roadmap_tab(roadmap: dict) -> None:
    """Phases and weekly expanders with task checkboxes."""
    with st.container(border=True):
        st.markdown(f"### 🧭 {roadmap['title']}")
        if roadmap["summary"]:
            st.write(roadmap["summary"])

    for pi, phase in enumerate(roadmap["phases"]):
        st.markdown(f"### 🚩 Phase {pi + 1}: {phase['name']}")
        if phase["goal"]:
            st.caption(f"🎯 Goal: {phase['goal']}")

        for wi, week in enumerate(phase["weeks"]):
            title = f"📅 Week {week['week_number']}: {week['title']}  •  ⏱️ {week['hours']:g} h"
            with st.expander(title):
                if week["topics"]:
                    st.markdown("**📖 Topics**")
                    for topic in week["topics"]:
                        st.markdown(f"- {topic}")
                if week["resources"]:
                    st.markdown("**📚 Resources**")
                    for res in week["resources"]:
                        st.markdown(f"- {res['title']} <span class='badge'>{res['type']}</span>", unsafe_allow_html=True)
                if week["tasks"]:
                    st.markdown("**✅ Tasks**")
                    for ti, task in enumerate(week["tasks"]):
                        st.checkbox(task, key=task_key(pi, wi, ti))


def render_resources_tab(roadmap: dict) -> None:
    """All resources in two columns of cards."""
    resources = collect_resources(roadmap)
    st.markdown("### 📚 Learning Resources")
    if not resources:
        st.info("No resources were returned for this roadmap.")
        return
    st.caption("Search links are shown when no official link is available.")
    cols = st.columns(2)
    for i, res in enumerate(resources):
        label, url = resource_link(res)
        with cols[i % 2].container(border=True):
            st.markdown(f"**{res['title']}**")
            st.markdown(
                f"<span class='badge'>{res['type']}</span> &nbsp; Week {res['week']}",
                unsafe_allow_html=True,
            )
            st.markdown(f"[{label}]({url})")


def render_projects_tab(roadmap: dict) -> None:
    """Mini projects and the final capstone project."""
    st.markdown("### 🛠️ Mini Projects")
    if roadmap["mini_projects"]:
        for p in roadmap["mini_projects"]:
            with st.container(border=True):
                week = f" &nbsp; <span class='badge'>Week {p['week']}</span>" if p["week"] else ""
                st.markdown(f"**{p['title']}**{week}", unsafe_allow_html=True)
                st.write(p["description"])
    else:
        st.info("No mini projects were returned.")

    fp = roadmap["final_project"]
    st.markdown("### 🏆 Final Project")
    if fp:
        with st.container(border=True):
            st.markdown(f"#### {fp['title']}")
            st.write(fp["description"])
            if fp["features"]:
                st.markdown("**✨ Key features**")
                for f in fp["features"]:
                    st.markdown(f"- {f}")
            if fp["skills_practiced"]:
                st.markdown("**🧠 Skills practiced:** " + ", ".join(fp["skills_practiced"]))
            if fp["estimated_hours"]:
                st.markdown(f"**⏱️ Estimated time:** {fp['estimated_hours']:g} h")
    else:
        st.info("No final project was returned.")

    if roadmap["tips"]:
        st.markdown("### 💡 Tips")
        with st.container(border=True):
            for tip in roadmap["tips"]:
                st.markdown(f"- {tip}")


def render_progress_tab(roadmap: dict) -> None:
    """Overall and per-phase progress, based on ticked tasks."""
    done, total = progress_stats(roadmap)
    ratio = done / total if total else 0.0

    st.markdown("### 📈 Your Progress")
    with st.container(border=True):
        st.progress(ratio, text=f"{done} of {total} tasks done ({ratio:.0%})")
        if total and done == total:
            st.success("🎉 All tasks completed. Great work!")

    st.markdown("#### 🚩 By phase")
    for name, p_done, p_total in phase_progress(roadmap):
        value = p_done / p_total if p_total else 0.0
        st.progress(value, text=f"{name}: {p_done}/{p_total}")

    st.button("🔄 Reset progress", on_click=reset_progress)


def render_footer() -> None:
    """Footer with credits."""
    st.markdown(
        """
        <div class="footer">
            Designed with intention · Powered by Streamlit and Groq<br>
            AI-generated plans are a guide. Check resources and adjust the pace to suit you.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_welcome() -> None:
    """Shown before the first roadmap is generated."""
    with st.container(border=True):
        st.markdown("### 👋 Welcome")
        st.markdown(
            "1. Fill in the form above 📝\n"
            "2. Click **Build my learning roadmap** ✨\n"
            "3. Follow the plan and tick tasks as you finish them ✅"
        )


# ----------------------------- Main flow ---------------------------------
def handle_submit(skill: str, level: str, duration: int, unit: str, hours: float) -> None:
    """Validate inputs, call the API, and store the result in session_state."""
    errors, weeks = validate_inputs(skill, duration, unit, hours)
    if errors:
        for err in errors:
            st.error(err)
        return

    try:
        with st.spinner("🤖 Building your roadmap... this can take up to a minute."):
            roadmap = generate_roadmap(skill.strip(), level, weeks, hours)
    except RoadmapError as exc:
        st.error(str(exc))
        return
    except Exception:
        st.error("❌ Something unexpected went wrong. Please try again.")
        return

    clear_task_state()
    st.session_state["roadmap"] = roadmap
    st.session_state["meta"] = {"skill": skill.strip(), "level": level, "hours": hours}
    st.balloons()


def main() -> None:
    render_aurora_orbs()
    render_header()

    submitted, skill, level, duration, unit, hours = render_sidebar()
    if submitted:
        handle_submit(skill, level, duration, unit, hours)

    roadmap = st.session_state.get("roadmap")
    meta = st.session_state.get("meta")

    if not roadmap:
        render_welcome()
    else:
        render_metrics(roadmap)
        st.download_button(
            "⬇️ Download roadmap (.md)",
            data=roadmap_to_markdown(roadmap, meta),
            file_name=f"{meta['skill'].replace(' ', '_').lower()}_roadmap.md",
            mime="text/markdown",
        )
        tab_roadmap, tab_resources, tab_projects, tab_progress = st.tabs(
            ["🗺️ Roadmap", "📚 Resources", "🛠️ Projects", "📈 Progress"]
        )
        with tab_roadmap:
            render_roadmap_tab(roadmap)
        with tab_resources:
            render_resources_tab(roadmap)
        with tab_projects:
            render_projects_tab(roadmap)
        with tab_progress:
            render_progress_tab(roadmap)

    render_footer()


main()
