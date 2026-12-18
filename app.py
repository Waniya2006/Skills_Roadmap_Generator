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

PALETTES = {
    "Midnight Gold": {
        "bg": "#0b1120",
        "surface": "rgba(18, 28, 51, 0.78)",
        "surface_solid": "#121c33",
        "line": "rgba(229, 181, 103, 0.22)",
        "ink": "#f1f5f9",
        "muted": "#9fb0c9",
        "accent": "#e5b567",
        "accent_2": "#5eead4",
        "hero": "linear-gradient(125deg, #10192e 0%, #1b2a4b 52%, #2b3c63 100%)",
        "btn": "linear-gradient(105deg, #d99b38, #f0c97a)",
        "btn_ink": "#0b1120",
        "aurora_1": "rgba(229, 181, 103, 0.16)",
        "aurora_2": "rgba(56, 189, 248, 0.13)",
        "aurora_3": "rgba(94, 234, 212, 0.10)",
    },
    "Royal Aurora": {
        "bg": "#0c0d1d",
        "surface": "rgba(23, 25, 54, 0.78)",
        "surface_solid": "#171936",
        "line": "rgba(167, 139, 250, 0.25)",
        "ink": "#f5f3ff",
        "muted": "#b4add6",
        "accent": "#a78bfa",
        "accent_2": "#f472b6",
        "hero": "linear-gradient(125deg, #161433 0%, #2b1d54 55%, #3d2466 100%)",
        "btn": "linear-gradient(105deg, #8b5cf6, #ec4899)",
        "btn_ink": "#ffffff",
        "aurora_1": "rgba(167, 139, 250, 0.18)",
        "aurora_2": "rgba(244, 114, 182, 0.13)",
        "aurora_3": "rgba(56, 189, 248, 0.11)",
    },
    "Cyber Teal": {
        "bg": "#071318",
        "surface": "rgba(12, 31, 39, 0.78)",
        "surface_solid": "#0c1f27",
        "line": "rgba(45, 212, 191, 0.24)",
        "ink": "#ecfeff",
        "muted": "#93b8c2",
        "accent": "#2dd4bf",
        "accent_2": "#38bdf8",
        "hero": "linear-gradient(125deg, #091d26 0%, #0f3642 55%, #154e5c 100%)",
        "btn": "linear-gradient(105deg, #14b8a6, #38bdf8)",
        "btn_ink": "#061318",
        "aurora_1": "rgba(45, 212, 191, 0.17)",
        "aurora_2": "rgba(56, 189, 248, 0.14)",
        "aurora_3": "rgba(229, 181, 103, 0.08)",
    },
}


def build_css(palette_name: str, motion_enabled: bool) -> str:
    p = PALETTES[palette_name]
    anim_state = "running" if motion_enabled else "paused"
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

:root {{
  --ink: {p["ink"]};
  --muted: {p["muted"]};
  --bg: {p["bg"]};
  --surface: {p["surface"]};
  --surface-solid: {p["surface_solid"]};
  --line: {p["line"]};
  --accent: {p["accent"]};
  --accent-2: {p["accent_2"]};
}}

.stApp {{
  background:
    radial-gradient(circle at 14% 12%, {p["aurora_1"]}, transparent 38%),
    radial-gradient(circle at 86% 20%, {p["aurora_2"]}, transparent 42%),
    radial-gradient(circle at 55% 92%, {p["aurora_3"]}, transparent 45%),
    {p["bg"]};
  color: var(--ink);
  font-family: 'DM Sans', sans-serif;
  overflow-x: hidden;
}}

/* Ambient floating bokeh fireflies (no petals) */
.bokeh-layer {{
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}}
.bokeh-orb {{
  position: absolute;
  bottom: -80px;
  border-radius: 50%;
  background: radial-gradient(circle, {p["accent"]} 0%, rgba(255,255,255,0.08) 45%, transparent 72%);
  filter: blur(1px);
  opacity: 0;
  animation: riseBokeh var(--dur, 18s) linear var(--delay, 0s) infinite;
  animation-play-state: {anim_state};
}}
@keyframes riseBokeh {{
  0% {{ transform: translate3d(0, 0, 0) scale(0.7); opacity: 0; }}
  15% {{ opacity: var(--peak, 0.45); }}
  50% {{ transform: translate3d(var(--drift, 28px), -52vh, 0) scale(1.05); opacity: var(--peak, 0.45); }}
  85% {{ opacity: 0.16; }}
  100% {{ transform: translate3d(calc(var(--drift, 28px) * -0.4), -112vh, 0) scale(0.8); opacity: 0; }}
}}

.block-container {{
  position: relative;
  z-index: 1;
  max-width: 1140px;
  padding-top: 1.6rem;
  padding-bottom: 3rem;
}}

#MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}

.hero {{
  position: relative;
  overflow: hidden;
  padding: 2.5rem 2.6rem;
  border-radius: 28px;
  margin: 0 0 1.5rem;
  color: #fff;
  background: {p["hero"]};
  border: 1px solid var(--line);
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.12);
}}
.hero:before {{
  content: "";
  position: absolute;
  width: 360px;
  height: 360px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 50%;
  right: -90px;
  top: -180px;
  box-shadow: 0 0 0 32px rgba(255, 255, 255, 0.03), 0 0 0 68px rgba(255, 255, 255, 0.02);
}}
.hero:after {{
  content: "";
  position: absolute;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--accent);
  right: 18%;
  top: 28%;
  box-shadow: 0 0 24px var(--accent);
  animation: pulseOrb 3.8s ease-in-out infinite;
  animation-play-state: {anim_state};
}}
@keyframes pulseOrb {{
  0%, 100% {{ transform: translateY(0) scale(1); opacity: 0.7; }}
  50% {{ transform: translateY(12px) scale(1.25); opacity: 1; }}
}}

.eyebrow {{
  font-size: 0.76rem;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--accent);
  font-weight: 700;
  margin-bottom: 0.75rem;
}}
.hero h1 {{
  font-family: 'Manrope', sans-serif;
  font-size: clamp(2.1rem, 5vw, 3.5rem);
  font-weight: 800;
  letter-spacing: -0.045em;
  line-height: 1.06;
  margin: 0;
  color: #fff;
}}
.hero p {{
  font-size: 1.02rem;
  color: rgba(241, 245, 249, 0.84);
  margin: 0.9rem 0 0;
  max-width: 640px;
  line-height: 1.65;
}}
.hero-tag {{
  display: inline-block;
  margin-top: 1.35rem;
  padding: 0.44rem 0.9rem;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: #fff;
  font-size: 0.8rem;
  background: rgba(255, 255, 255, 0.06);
  backdrop-filter: blur(8px);
}}

.section-kicker {{
  color: var(--accent);
  font-size: 0.74rem;
  font-weight: 800;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  margin-bottom: 0.28rem;
}}
.section-title {{
  font-family: 'Manrope', sans-serif;
  font-size: 1.55rem;
  font-weight: 800;
  color: var(--ink);
  letter-spacing: -0.03em;
  margin: 0 0 0.35rem;
}}
.helper {{
  color: var(--muted);
  font-size: 0.93rem;
  margin-bottom: 1.1rem;
}}

div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {{
  background: var(--surface) !important;
  backdrop-filter: blur(14px);
  border: 1px solid var(--line) !important;
  border-radius: 20px !important;
  box-shadow: 0 14px 36px rgba(0, 0, 0, 0.22);
  transition: transform 0.22s ease, border-color 0.22s ease;
}}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {{
  border-color: var(--accent) !important;
}}

.stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {{
  border-radius: 12px !important;
  background: rgba(11, 17, 32, 0.72) !important;
  border-color: var(--line) !important;
  color: var(--ink) !important;
  min-height: 46px;
}}
.stTextInput label, .stSelectbox label, .stNumberInput label {{
  font-weight: 650 !important;
  color: var(--ink) !important;
}}

.stButton button[kind="primary"], .stFormSubmitButton button {{
  border: 0 !important;
  border-radius: 12px !important;
  background: {p["btn"]} !important;
  color: {p["btn_ink"]} !important;
  font-weight: 800 !important;
  min-height: 48px;
  box-shadow: 0 10px 24px rgba(0, 0, 0, 0.28);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}}
.stButton button[kind="primary"]:hover, .stFormSubmitButton button:hover {{
  transform: translateY(-2px);
  box-shadow: 0 16px 32px rgba(0, 0, 0, 0.36);
}}

[data-testid="stMetric"] {{
  background: var(--surface);
  backdrop-filter: blur(12px);
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 1rem 1.15rem;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.2);
}}
[data-testid="stMetricLabel"] {{ color: var(--muted) !important; font-weight: 650; }}
[data-testid="stMetricValue"] {{ color: var(--ink) !important; font-family: 'Manrope', sans-serif; }}

div[data-testid="stExpander"] {{
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 14px;
}}
.stTabs [data-baseweb="tab-list"] {{
  gap: 8px;
  border-bottom: 1px solid var(--line);
}}
.stTabs [data-baseweb="tab"] {{
  font-weight: 700;
  color: var(--muted);
  padding: 12px 18px;
}}
.stTabs [aria-selected="true"] {{
  color: var(--accent) !important;
}}

.badge {{
  display: inline-block;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid var(--line);
  color: var(--accent);
  border-radius: 999px;
  padding: 0.18rem 0.65rem;
  font-size: 0.76rem;
  font-weight: 700;
}}
.footer {{
  text-align: center;
  color: var(--muted);
  font-size: 0.84rem;
  padding: 1.7rem 0 0.6rem;
  border-top: 1px solid var(--line);
  margin-top: 2.6rem;
}}
@media(max-width:700px) {{
  .block-container {{ padding: 1rem 1rem 2rem; }}
  .hero {{ padding: 1.7rem 1.35rem; border-radius: 20px; }}
  .hero p {{ font-size: 0.94rem; }}
}}
</style>
"""


def render_bokeh_layer() -> None:
    """Ambient golden/aurora bokeh fireflies behind the UI."""
    orbs = [
        ("6%", "16s", "0s", "28px", "14px", "0.35"),
        ("18%", "22s", "-5s", "-24px", "22px", "0.28"),
        ("31%", "19s", "-9s", "34px", "10px", "0.45"),
        ("47%", "25s", "-3s", "-18px", "28px", "0.22"),
        ("62%", "17s", "-12s", "26px", "12px", "0.40"),
        ("75%", "23s", "-7s", "-32px", "20px", "0.30"),
        ("86%", "20s", "-2s", "18px", "16px", "0.38"),
        ("94%", "24s", "-14s", "-22px", "11px", "0.33"),
    ]
    nodes = "".join(
        f'<span class="bokeh-orb" style="left:{l};width:{s};height:{s};--dur:{d};--delay:{dl};--drift:{dr};--peak:{pk};"></span>'
        for l, d, dl, dr, s, pk in orbs
    )
    st.markdown(f'<div class="bokeh-layer">{nodes}</div>', unsafe_allow_html=True)


# ----------------------------- UI pieces ---------------------------------
def render_header(palette_name: str, accent_2: str) -> None:
    """SkillNova hero with aurora-bokeh identity."""
    st.markdown(
        f"""
        <section class="hero">
          <div class="eyebrow">YOUR PERSONAL LEARNING ATLAS · {palette_name.upper()}</div>
          <h1>SkillNova <span style="color:{accent_2}">AI</span></h1>
          <p>Turn your ambition into a clear, achievable learning journey. Build skills with a roadmap shaped around your goals, level and time.</p>
          <span class="hero-tag">✦ Learn with direction · Grow with confidence</span>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_theme_bar() -> tuple[str, bool]:
    """Compact interactive theme switcher & motion toggle."""
    st.session_state.setdefault("palette_name", "Midnight Gold")
    st.session_state.setdefault("motion_enabled", True)

    c1, c2, c3 = st.columns([3, 1.3, 1.2])
    with c1:
        palette_name = st.selectbox(
            "Theme palette",
            list(PALETTES.keys()),
            index=list(PALETTES.keys()).index(st.session_state["palette_name"]),
            label_visibility="collapsed",
        )
        st.session_state["palette_name"] = palette_name
    with c2:
        motion_enabled = st.toggle("Ambient motion", value=st.session_state["motion_enabled"])
        st.session_state["motion_enabled"] = motion_enabled
    with c3:
        st.caption(f"Palette: **{palette_name}**")
    return palette_name, motion_enabled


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
    palette_name, motion_enabled = render_theme_bar()
    st.markdown(build_css(palette_name, motion_enabled), unsafe_allow_html=True)
    render_bokeh_layer()

    palette = PALETTES[palette_name]
    render_header(palette_name, palette["accent_2"])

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
