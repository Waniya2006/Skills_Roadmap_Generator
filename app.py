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

# ----------------------------- Custom CSS --------------------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --ink:#17243b; --muted:#69778d; --paper:#f5f7fb; --line:#e1e7f0; --blue:#4969e8; --mint:#a7e7d3; }
.stApp { background: radial-gradient(ellipse at 12% 4%, rgba(73,105,232,.11), transparent 30%), radial-gradient(ellipse at 92% 22%, rgba(167,231,211,.18), transparent 28%), #f5f7fb; color:var(--ink); font-family:'DM Sans',sans-serif; }
.block-container { max-width:1120px; padding-top:2rem; padding-bottom:3rem; }
#MainMenu, footer {visibility:hidden;} header[data-testid="stHeader"] {background:transparent;}
.hero { position:relative; overflow:hidden; padding:2.4rem 2.5rem; border-radius:26px; margin:0 0 1.6rem; color:white; background:linear-gradient(118deg,#17243b 0%,#243b68 58%,#3558a4 100%); box-shadow:0 18px 45px rgba(28,48,86,.16); }
.hero:before {content:""; position:absolute; width:330px;height:330px;border:1px solid rgba(255,255,255,.16);border-radius:50%;right:-65px;top:-170px;box-shadow:0 0 0 28px rgba(255,255,255,.035),0 0 0 58px rgba(255,255,255,.025);}
.hero:after {content:"";position:absolute;width:11px;height:11px;border-radius:50%;background:#a7e7d3;right:19%;top:28%;box-shadow:0 0 22px #a7e7d3;animation:float 4s ease-in-out infinite;}
@keyframes float {0%,100%{transform:translateY(0);opacity:.65}50%{transform:translateY(13px);opacity:1}}
.eyebrow {font-size:.76rem;letter-spacing:.19em;text-transform:uppercase;color:#b9c8f4;font-weight:700;margin-bottom:.8rem;}
.hero h1 {font-family:'Manrope',sans-serif;font-size:clamp(2.1rem,5vw,3.5rem);font-weight:800;letter-spacing:-.055em;line-height:1.08;margin:0;color:#fff;}
.hero p {font-size:1.02rem;color:#d9e2f7;margin:.85rem 0 0;max-width:620px;line-height:1.65;}
.hero-tag {display:inline-block;margin-top:1.35rem;padding:.42rem .8rem;border:1px solid rgba(255,255,255,.2);border-radius:999px;color:#e3edff;font-size:.78rem;background:rgba(255,255,255,.08);}
.section-kicker {color:#4969e8;font-size:.73rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;margin-bottom:.3rem;}
.section-title {font-family:'Manrope',sans-serif;font-size:1.55rem;font-weight:800;color:#17243b;letter-spacing:-.035em;margin:0 0 .35rem;}
.helper {color:#718097;font-size:.92rem;margin-bottom:1.15rem;}
div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {background:rgba(255,255,255,.88);border:1px solid #e3e9f2;border-radius:20px;box-shadow:0 8px 28px rgba(31,51,83,.045);}
.stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {border-radius:12px!important;background:#fbfcff!important;border-color:#dce4ef!important;min-height:46px;}
.stTextInput label,.stSelectbox label,.stNumberInput label {font-weight:650!important;color:#263752!important;}
.stButton button[kind="primary"],.stFormSubmitButton button {border:0;border-radius:12px;background:linear-gradient(105deg,#4969e8,#6485f2);color:white;font-weight:750;min-height:48px;box-shadow:0 8px 18px rgba(73,105,232,.2);transition:transform .2s,box-shadow .2s;}
.stButton button[kind="primary"]:hover,.stFormSubmitButton button:hover {transform:translateY(-2px);box-shadow:0 12px 24px rgba(73,105,232,.27);color:white;}
[data-testid="stMetric"] {background:#fff;border:1px solid #e3e9f2;border-radius:17px;padding:1rem 1.1rem;box-shadow:0 6px 20px rgba(31,51,83,.04);}
[data-testid="stMetricLabel"] {color:#718097!important;font-weight:650;}
[data-testid="stMetricValue"] {color:#17243b!important;font-family:'Manrope',sans-serif;}
div[data-testid="stExpander"] {background:#fff;border:1px solid #e3e9f2;border-radius:14px;}
.stTabs [data-baseweb="tab-list"] {gap:8px;border-bottom:1px solid #e1e7f0;}
.stTabs [data-baseweb="tab"] {font-weight:700;color:#718097;padding:12px 16px;}
.stTabs [aria-selected="true"] {color:#4969e8!important;}
.badge {display:inline-block;background:#edf1ff;color:#405ed0;border-radius:999px;padding:.18rem .62rem;font-size:.76rem;font-weight:700;}
.footer {text-align:center;color:#8793a6;font-size:.82rem;padding:1.6rem 0 .5rem;border-top:1px solid #e1e7f0;margin-top:2.5rem;}
@media(max-width:700px){.block-container{padding:1rem 1rem 2rem}.hero{padding:1.7rem 1.35rem;border-radius:20px}.hero p{font-size:.93rem}}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ----------------------------- UI pieces ---------------------------------
def render_header() -> None:
    """Original SkillNova hero with a subtle orbital visual identity."""
    st.markdown("""
    <section class="hero">
      <div class="eyebrow">YOUR PERSONAL LEARNING ATLAS</div>
      <h1>SkillNova <span style="color:#a7e7d3">AI</span></h1>
      <p>Turn your ambition into a clear, achievable learning journey. Build skills with a roadmap shaped around your goals, level and time.</p>
      <span class="hero-tag">✦ Learn with direction · Grow with confidence</span>
    </section>
    """, unsafe_allow_html=True)

def render_sidebar():
    """Main-page goal builder. Returns the submitted roadmap preferences."""
    st.markdown('<div class="section-kicker">START YOUR JOURNEY</div><div class="section-title">Design your learning path</div><div class="helper">Tell us what you want to learn. SkillNova will map out the next steps.</div>', unsafe_allow_html=True)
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
            "1. Fill in the form on the left 📝\n"
            "2. Click **Generate Roadmap** ✨\n"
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

    clear_task_state()  # fresh checkboxes for the new roadmap
    st.session_state["roadmap"] = roadmap
    st.session_state["meta"] = {"skill": skill.strip(), "level": level, "hours": hours}
    st.balloons()


def main() -> None:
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
