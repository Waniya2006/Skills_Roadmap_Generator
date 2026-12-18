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
st.set_page_config(page_title="AI Skill Roadmap Generator", page_icon="🚀", layout="wide")

# ----------------------------- Custom CSS --------------------------------
CUSTOM_CSS = """
<style>
.hero {
    background: linear-gradient(135deg, #6C63FF 0%, #8B5CF6 45%, #38BDF8 100%);
    padding: 2rem 2.2rem;
    border-radius: 20px;
    margin-bottom: 1.4rem;
    box-shadow: 0 10px 30px rgba(108, 99, 255, 0.35);
}
.hero h1 { color: #FFFFFF; margin: 0; font-size: 2.2rem; line-height: 1.2; }
.hero p  { color: #EEF2FF; margin: 0.5rem 0 0 0; font-size: 1.05rem; }

[data-testid="stMetric"] {
    background: #1E293B;
    border: 1px solid rgba(108, 99, 255, 0.4);
    border-radius: 16px;
    padding: 1rem 1.2rem;
}
div[data-testid="stExpander"] {
    background: #1E293B;
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 14px;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px;
}
div[data-testid="stForm"] {
    border-radius: 16px;
    border: 1px solid rgba(108, 99, 255, 0.35);
}
.stTabs [data-baseweb="tab"] { font-weight: 600; }
.badge {
    display: inline-block;
    background: rgba(108, 99, 255, 0.2);
    color: #C7C3FF;
    border-radius: 999px;
    padding: 0.1rem 0.7rem;
    font-size: 0.8rem;
}
.footer {
    text-align: center;
    color: #94A3B8;
    font-size: 0.9rem;
    padding: 1.5rem 0 0.5rem 0;
    border-top: 1px solid rgba(148, 163, 184, 0.2);
    margin-top: 2rem;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ----------------------------- UI pieces ---------------------------------
def render_header() -> None:
    """Gradient header with title and tagline."""
    st.markdown(
        """
        <div class="hero">
            <h1>🚀 AI Skill Roadmap Generator</h1>
            <p>Turn any skill into a week-by-week plan built around your level and your time.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar():
    """Sidebar form. Returns (submitted, skill, level, duration, unit, hours)."""
    with st.sidebar:
        st.markdown("## 🎯 Your Goal")
        with st.form("roadmap_form"):
            skill = st.text_input("📚 Skill name", placeholder="e.g. Python, UI/UX, Machine Learning", max_chars=80)
            level = st.selectbox("📈 Current level", LEVELS)
            col1, col2 = st.columns(2)
            duration = col1.number_input("⏳ Duration", min_value=1, max_value=MAX_WEEKS, value=8, step=1)
            unit = col2.selectbox("Unit", ["Weeks", "Months"])
            hours = st.number_input("🕒 Daily study hours", min_value=0.5, max_value=12.0, value=2.0, step=0.5)
            submitted = st.form_submit_button("✨ Generate Roadmap", use_container_width=True, type="primary")
        st.caption("Max duration: 26 weeks (6 months).")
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
            Built with ❤️ using Streamlit and Groq (openai/gpt-oss-120b)<br>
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
            st.sidebar.error(err)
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
