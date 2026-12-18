"""
app.py - AI Skill Roadmap Generator (Streamlit UI)

Run with:  streamlit run app.py
"""

import streamlit as st
import streamlit.components.v1 as components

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

PALETTES = {
    "Porcelain Cobalt": {
        "bg": "#f6f8fc",
        "surface": "#ffffff",
        "line": "#e2e8f0",
        "ink": "#0f172a",
        "muted": "#5b6b82",
        "accent": "#2563eb",
        "accent_soft": "#eff6ff",
        "glow_1": "rgba(37, 99, 235, 0.14)",
        "glow_2": "rgba(14, 165, 233, 0.13)",
        "glow_3": "rgba(99, 102, 241, 0.10)",
        "hero": "linear-gradient(125deg, #0f172a 0%, #1e3a8a 58%, #2563eb 100%)",
        "btn": "linear-gradient(105deg, #1d4ed8, #3b82f6)",
        "orb": "#67e8f9",
        "mote": "rgba(37, 99, 235, 0.22)",
    },
    "Ivory Champagne": {
        "bg": "#faf8f4",
        "surface": "#ffffff",
        "line": "#ebe3d5",
        "ink": "#1c1917",
        "muted": "#6e655c",
        "accent": "#b45309",
        "accent_soft": "#fef3c7",
        "glow_1": "rgba(217, 119, 6, 0.13)",
        "glow_2": "rgba(245, 158, 11, 0.11)",
        "glow_3": "rgba(120, 113, 108, 0.08)",
        "hero": "linear-gradient(125deg, #1c1917 0%, #451a03 58%, #92400e 100%)",
        "btn": "linear-gradient(105deg, #b45309, #d97706)",
        "orb": "#fde68a",
        "mote": "rgba(180, 83, 9, 0.22)",
    },
    "Mint Studio": {
        "bg": "#f3f9f8",
        "surface": "#ffffff",
        "line": "#d7eae6",
        "ink": "#0c272c",
        "muted": "#517076",
        "accent": "#0d9488",
        "accent_soft": "#ccfbf1",
        "glow_1": "rgba(13, 148, 136, 0.13)",
        "glow_2": "rgba(6, 182, 212, 0.11)",
        "glow_3": "rgba(59, 130, 246, 0.08)",
        "hero": "linear-gradient(125deg, #082f49 0%, #0f766e 60%, #14b8a6 100%)",
        "btn": "linear-gradient(105deg, #0f766e, #0d9488)",
        "orb": "#99f6e4",
        "mote": "rgba(13, 148, 136, 0.22)",
    },
}


def build_css(palette_name: str, motion_on: bool) -> str:
    p = PALETTES[palette_name]
    play = "running" if motion_on else "paused"
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');

:root {{
  --bg: {p["bg"]};
  --surface: {p["surface"]};
  --line: {p["line"]};
  --ink: {p["ink"]};
  --muted: {p["muted"]};
  --accent: {p["accent"]};
  --accent-soft: {p["accent_soft"]};
}}

.stApp {{
  background:
    radial-gradient(900px circle at 10% 8%, {p["glow_1"]}, transparent 48%),
    radial-gradient(850px circle at 90% 14%, {p["glow_2"]}, transparent 48%),
    radial-gradient(900px circle at 50% 96%, {p["glow_3"]}, transparent 52%),
    var(--bg);
  color: var(--ink);
  font-family: 'DM Sans', sans-serif;
  overflow-x: hidden;
}}

.block-container {{
  position: relative;
  z-index: 2;
  max-width: 1120px;
  padding-top: 1.25rem;
  padding-bottom: 3rem;
}}

#MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}

/* Clean segmented theme bar */
div[data-testid="stHorizontalBlock"]:first-of-type {{
  align-items: center;
  background: rgba(255, 255, 255, 0.78);
  backdrop-filter: blur(14px);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 0.45rem 0.75rem;
  margin-bottom: 1.15rem;
  box-shadow: 0 8px 24px rgba(15, 23, 42, 0.04);
}}

/* 3D Perspective Hero */
.scene-3d {{
  perspective: 1400px;
  margin-bottom: 1.5rem;
}}
.hero-3d {{
  position: relative;
  overflow: hidden;
  padding: 2.5rem 2.7rem;
  border-radius: 26px;
  color: #ffffff;
  background: {p["hero"]};
  border: 1px solid rgba(255, 255, 255, 0.18);
  box-shadow:
    0 26px 60px rgba(15, 23, 42, 0.18),
    inset 0 1px 0 rgba(255, 255, 255, 0.25);
  transform-style: preserve-3d;
  transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease;
}}
.hero-3d:hover {{
  transform: rotateX(2.5deg) rotateY(-2.5deg) translateY(-3px);
  box-shadow:
    0 34px 72px rgba(15, 23, 42, 0.24),
    inset 0 1px 0 rgba(255, 255, 255, 0.32);
}}

/* Floating 3D geometric rings (no petals) */
.ring-3d {{
  position: absolute;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.22);
  pointer-events: none;
  transform-style: preserve-3d;
  animation: spinTilt 16s linear infinite;
  animation-play-state: {play};
}}
.ring-a {{
  width: 320px;
  height: 320px;
  right: -75px;
  top: -120px;
  box-shadow: inset 0 0 40px rgba(255, 255, 255, 0.06);
}}
.ring-b {{
  width: 190px;
  height: 190px;
  right: 45px;
  bottom: -85px;
  border-style: dashed;
  animation-direction: reverse;
  animation-duration: 24s;
}}
.beacon-3d {{
  position: absolute;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  right: 20%;
  top: 28%;
  background: {p["orb"]};
  box-shadow: 0 0 26px {p["orb"]}, 0 0 60px {p["orb"]};
  animation: bobBeacon 4.2s ease-in-out infinite;
  animation-play-state: {play};
}}
@keyframes spinTilt {{
  0% {{ transform: rotate3d(1, 0.6, 0.2, 0deg); }}
  100% {{ transform: rotate3d(1, 0.6, 0.2, 360deg); }}
}}
@keyframes bobBeacon {{
  0%, 100% {{ transform: translate3d(0, 0, 20px) scale(1); }}
  50% {{ transform: translate3d(0, -14px, 45px) scale(1.22); }}
}}

.eyebrow {{
  font-size: 0.74rem;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: rgba(255, 255, 255, 0.78);
  font-weight: 700;
  margin-bottom: 0.7rem;
  transform: translateZ(24px);
}}
.hero-3d h1 {{
  font-family: 'Manrope', sans-serif;
  font-size: clamp(2.15rem, 4.8vw, 3.45rem);
  font-weight: 800;
  letter-spacing: -0.045em;
  line-height: 1.06;
  margin: 0;
  color: #fff;
  transform: translateZ(36px);
}}
.hero-3d p {{
  font-size: 1.02rem;
  color: rgba(255, 255, 255, 0.86);
  margin: 0.85rem 0 0;
  max-width: 620px;
  line-height: 1.65;
  transform: translateZ(20px);
}}
.hero-tag {{
  display: inline-block;
  margin-top: 1.3rem;
  padding: 0.42rem 0.92rem;
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 999px;
  color: #fff;
  font-size: 0.8rem;
  background: rgba(255, 255, 255, 0.12);
  backdrop-filter: blur(8px);
  transform: translateZ(28px);
}}

.section-kicker {{
  color: var(--accent);
  font-size: 0.73rem;
  font-weight: 800;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  margin-bottom: 0.25rem;
}}
.section-title {{
  font-family: 'Manrope', sans-serif;
  font-size: 1.55rem;
  font-weight: 800;
  color: var(--ink);
  letter-spacing: -0.03em;
  margin: 0 0 0.3rem;
}}
.helper {{
  color: var(--muted);
  font-size: 0.93rem;
  margin-bottom: 1.05rem;
}}

/* Elevated Light Glass Cards + 3D Lift */
div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {{
  background: rgba(255, 255, 255, 0.92) !important;
  backdrop-filter: blur(12px);
  border: 1px solid var(--line) !important;
  border-radius: 20px !important;
  box-shadow:
    0 12px 30px rgba(15, 23, 42, 0.05),
    inset 0 1px 0 rgba(255, 255, 255, 0.9) !important;
  transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.25s ease, border-color 0.25s ease;
}}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {{
  transform: translateY(-3px);
  border-color: color-mix(in srgb, var(--accent) 45%, var(--line)) !important;
  box-shadow: 0 20px 42px rgba(15, 23, 42, 0.09) !important;
}}

.stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {{
  border-radius: 12px !important;
  background: #ffffff !important;
  border-color: var(--line) !important;
  color: var(--ink) !important;
  min-height: 45px;
}}
.stTextInput label, .stSelectbox label, .stNumberInput label {{
  font-weight: 650 !important;
  color: var(--ink) !important;
}}

.stButton button[kind="primary"], .stFormSubmitButton button {{
  border: 0 !important;
  border-radius: 12px !important;
  background: {p["btn"]} !important;
  color: #ffffff !important;
  font-weight: 700 !important;
  min-height: 47px;
  box-shadow: 0 12px 24px color-mix(in srgb, var(--accent) 30%, transparent);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}}
.stButton button[kind="primary"]:hover, .stFormSubmitButton button:hover {{
  transform: translateY(-2px);
  box-shadow: 0 18px 32px color-mix(in srgb, var(--accent) 38%, transparent);
}}

[data-testid="stMetric"] {{
  background: rgba(255, 255, 255, 0.94);
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 1rem 1.15rem;
  box-shadow: 0 10px 26px rgba(15, 23, 42, 0.05);
  transition: transform 0.22s ease;
}}
[data-testid="stMetric"]:hover {{ transform: translateY(-3px); }}
[data-testid="stMetricLabel"] {{ color: var(--muted) !important; font-weight: 650; }}
[data-testid="stMetricValue"] {{ color: var(--ink) !important; font-family: 'Manrope', sans-serif; }}

div[data-testid="stExpander"] {{
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid var(--line);
  border-radius: 15px;
}}
.stTabs [data-baseweb="tab-list"] {{
  gap: 8px;
  border-bottom: 1px solid var(--line);
}}
.stTabs [data-baseweb="tab"] {{
  font-weight: 700;
  color: var(--muted);
  padding: 11px 18px;
}}
.stTabs [aria-selected="true"] {{ color: var(--accent) !important; }}

.badge {{
  display: inline-block;
  background: var(--accent-soft);
  color: var(--accent);
  border-radius: 999px;
  padding: 0.18rem 0.66rem;
  font-size: 0.76rem;
  font-weight: 700;
}}
.footer {{
  text-align: center;
  color: var(--muted);
  font-size: 0.83rem;
  padding: 1.6rem 0 0.6rem;
  border-top: 1px solid var(--line);
  margin-top: 2.5rem;
}}

/* Subtle CSS 3D floating motes behind content */
.mote-layer {{
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}}
.mote {{
  position: absolute;
  border-radius: 50%;
  background: {p["mote"]};
  filter: blur(1px);
  animation: driftMote var(--d, 18s) ease-in-out var(--dl, 0s) infinite alternate;
  animation-play-state: {play};
}}
@keyframes driftMote {{
  0% {{ transform: translate3d(0, 0, 0) scale(0.9); opacity: 0.35; }}
  100% {{ transform: translate3d(var(--dx, 32px), var(--dy, -46px), 0) scale(1.2); opacity: 0.75; }}
}}

@media(max-width:700px) {{
  .block-container {{ padding: 0.85rem 0.9rem 2rem; }}
  .hero-3d {{ padding: 1.7rem 1.35rem; border-radius: 20px; }}
}}
</style>
"""


def render_motes() -> None:
    motes = [
        ("8%", "18%", "18px", "16s", "0s", "26px", "-30px"),
        ("86%", "22%", "24px", "21s", "-4s", "-32px", "28px"),
        ("16%", "76%", "14px", "19s", "-7s", "34px", "-24px"),
        ("78%", "72%", "20px", "23s", "-3s", "-24px", "-38px"),
        ("50%", "12%", "12px", "17s", "-9s", "22px", "24px"),
    ]
    html = "".join(
        f'<span class="mote" style="left:{l};top:{t};width:{s};height:{s};--d:{d};--dl:{dl};--dx:{dx};--dy:{dy};"></span>'
        for l, t, s, d, dl, dx, dy in motes
    )
    st.markdown(f'<div class="mote-layer">{html}</div>', unsafe_allow_html=True)


def render_toolbar() -> tuple[str, bool]:
    palette_names = list(PALETTES.keys())
    saved_palette = st.session_state.get("palette_name", palette_names[0])
    if saved_palette not in PALETTES:
        saved_palette = palette_names[0]
        st.session_state["palette_name"] = saved_palette

    st.session_state.setdefault("motion_on", True)
    c1, c2, c3 = st.columns([2.2, 1.5, 5.3])
    with c1:
        palette = st.selectbox(
            "Theme",
            palette_names,
            index=palette_names.index(saved_palette),
            key="palette_selector",
            label_visibility="collapsed",
        )
        st.session_state["palette_name"] = palette
    with c2:
        motion = st.checkbox("3D Motion", value=st.session_state["motion_on"], key="motion_selector")
        st.session_state["motion_on"] = motion
    with c3:
        st.caption("Interactive 3D Atlas · Hover cards & hero for depth")
    return palette, motion

def render_header(palette_name: str) -> None:
    orb = PALETTES[palette_name]["orb"]
    st.markdown(
        f"""
        <div class="scene-3d">
          <section class="hero-3d">
            <div class="ring-3d ring-a"></div>
            <div class="ring-3d ring-b"></div>
            <div class="beacon-3d"></div>
            <div class="eyebrow">YOUR PERSONAL LEARNING ATLAS</div>
            <h1>SkillNova <span style="color:{orb}">AI</span></h1>
            <p>Turn your ambition into a clear, achievable learning journey. Build skills with a roadmap shaped around your goals, level and time.</p>
            <span class="hero-tag">✦ Learn with direction · Grow with confidence</span>
          </section>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar():
    st.markdown(
        '<div class="section-kicker">START YOUR JOURNEY</div>'
        '<div class="section-title">Design your learning path</div>'
        '<div class="helper">Tell us what you want to learn. SkillNova will map out the next steps.</div>',
        unsafe_allow_html=True,
    )
    with st.form("roadmap_form"):
        skill = st.text_input("What skill do you want to master?", placeholder="e.g. Python, UI/UX design, data science", max_chars=80)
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
    weeks, hours, projects = roadmap_stats(roadmap)
    c1, c2, c3 = st.columns(3)
    c1.metric("📅 Total Weeks", weeks)
    c2.metric("⏱️ Total Hours", f"{hours:g}")
    c3.metric("🛠️ Projects", projects)


def render_roadmap_tab(roadmap: dict) -> None:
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
            st.markdown(f"<span class='badge'>{res['type']}</span> &nbsp; Week {res['week']}", unsafe_allow_html=True)
            st.markdown(f"[{label}]({url})")


def render_projects_tab(roadmap: dict) -> None:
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
    with st.container(border=True):
        st.markdown("### 👋 Welcome")
        st.markdown(
            "1. Fill in the form above 📝\n"
            "2. Click **Build my learning roadmap** ✨\n"
            "3. Follow the plan and tick tasks as you finish them ✅"
        )


def handle_submit(skill: str, level: str, duration: int, unit: str, hours: float) -> None:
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
    palette_name, motion_on = render_toolbar()
    st.markdown(build_css(palette_name, motion_on), unsafe_allow_html=True)
    render_motes()
    render_header(palette_name)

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
    components.html("", height=0)


main()
