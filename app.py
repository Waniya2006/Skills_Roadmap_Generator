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

st.set_page_config(
    page_title="SkillNova AI | Learning Atlas",
    page_icon="🧭",
    layout="wide"
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap');

:root {
  --bg: #F5F8FF;
  --glass: rgba(255,255,255,0.88);
  --glass-2: #EAF0FF;
  --line: rgba(79,70,229,0.16);
  --line-hover: rgba(79,70,229,0.42);
  --ink: #0F172A;
  --muted: #64748B;
  --violet: #4F46E5;
  --violet-dark: #3730A3;
  --cyan: #0D9488;
  --pink: #D9468F;
  --ok: #059669;
  --ease: cubic-bezier(.22,.8,.24,1);
}

/* BASE */

.stApp {
    background: var(--bg);
    color: var(--ink);
    font-family: 'Inter', sans-serif;
    overflow-x: hidden;
}

.stApp p, .stApp li, .stApp label {
    color: var(--ink);
}

/* LIGHT ANIMATED BACKGROUND */

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background:
      radial-gradient(520px circle at 12% 8%, rgba(79,70,229,.11), transparent 60%),
      radial-gradient(560px circle at 88% 18%, rgba(13,148,136,.10), transparent 60%),
      radial-gradient(620px circle at 50% 100%, rgba(217,70,143,.07), transparent 62%);
    background-size: 140% 140%;
    animation: aurora 22s ease-in-out infinite alternate;
}

@keyframes aurora {
    0% { background-position: 0% 0%; }
    100% { background-position: 100% 60%; }
}

/* PERSPECTIVE GRID */

.stApp::after {
    content: "";
    position: fixed;
    left: -50%;
    bottom: 0;
    width: 200%;
    height: 48vh;
    z-index: 0;
    pointer-events: none;
    background-image:
      linear-gradient(rgba(79,70,229,.09) 1px, transparent 1px),
      linear-gradient(90deg, rgba(13,148,136,.07) 1px, transparent 1px);
    background-size: 64px 64px;
    transform: perspective(520px) rotateX(62deg);
    transform-origin: 50% 100%;
    -webkit-mask-image: linear-gradient(to top,#000 10%,transparent 85%);
    mask-image: linear-gradient(to top,#000 10%,transparent 85%);
    opacity: .35;
    animation: gridMove 5s linear infinite;
}

@keyframes gridMove {
    from { background-position: 0 0,0 0; }
    to { background-position: 0 64px,64px 0; }
}

.block-container {
    position: relative;
    z-index: 1;
    max-width: 1120px;
    padding-top: 1.3rem;
    padding-bottom: 3rem;
}

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

@keyframes riseIn {
    from { opacity: 0; transform: translateY(20px) scale(.98); }
    to { opacity: 1; transform: none; }
}

@keyframes flipIn {
    from {
        opacity: 0;
        transform: perspective(900px) rotateX(-12deg) translateY(14px);
    }
    to { opacity: 1; transform: none; }
}

/* HERO */

.exec-hero {
    position: relative;
    display: grid;
    grid-template-columns: 1.25fr .75fr;
    align-items: center;
    gap: 1.5rem;
    padding: 2.3rem 2.5rem;
    margin-bottom: 1.4rem;
    border-radius: 24px;
    background: linear-gradient(145deg,#FFFFFF,#EAF0FF);
    border: 1px solid var(--line);
    box-shadow: 0 24px 60px rgba(30,41,90,.09),
                inset 0 1px 0 #FFFFFF;
    backdrop-filter: blur(14px);
    animation: flipIn .9s var(--ease) backwards;
}

.live-tag {
    display: inline-flex;
    align-items: center;
    gap: .5rem;
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: .14em;
    text-transform: uppercase;
    color: var(--violet);
    padding: .32rem .8rem;
    border-radius: 999px;
    border: 1px solid rgba(79,70,229,.25);
    background: rgba(79,70,229,.06);
    margin-bottom: .85rem;
}

.pulse-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--ok);
    animation: ping 2.2s ease-out infinite;
}

@keyframes ping {
    0% { box-shadow: 0 0 0 0 rgba(5,150,105,.7); }
    75% { box-shadow: 0 0 0 10px rgba(5,150,105,0); }
    100% { box-shadow: 0 0 0 0 rgba(5,150,105,0); }
}

.exec-hero h1 {
    font-family: 'Space Grotesk',sans-serif;
    font-size: clamp(2.3rem,5vw,3.7rem);
    font-weight: 700;
    letter-spacing: -.02em;
    line-height: 1.05;
    margin: 0;
    color: #0F172A;
    text-shadow: 1px 1px 0 rgba(79,70,229,.12),
                 3px 6px 16px rgba(30,41,90,.10);
}

.exec-hero h1 span {
    background: linear-gradient(90deg,#4F46E5,#0D9488,#D9468F,#4F46E5);
    background-size: 250% auto;
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: hue 6s linear infinite;
}

@keyframes hue {
    to { background-position: 250% center; }
}

.exec-hero p {
    margin: .9rem 0 0;
    max-width: 540px;
    color: var(--muted);
    font-size: .97rem;
    line-height: 1.65;
}

.hero-pills {
    display: flex;
    flex-wrap: wrap;
    gap: .45rem;
    margin-top: 1.1rem;
}

.hero-pill {
    font-size: .74rem;
    font-weight: 600;
    color: #334155;
    padding: .32rem .75rem;
    border-radius: 10px;
    background: rgba(255,255,255,.78);
    border: 1px solid var(--line);
    transition: transform .25s var(--ease),border-color .25s,box-shadow .25s;
}

.hero-pill:hover {
    transform: translateY(-3px);
    border-color: var(--cyan);
    box-shadow: 0 10px 22px rgba(13,148,136,.12);
}

/* ORIGINAL 3D CUBE ANIMATION */

.scene-wrap {
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 250px;
}

.scene {
    --s: 130px;
    position: relative;
    width: var(--s);
    height: var(--s);
    perspective: 900px;
    animation: floatY 6s ease-in-out infinite;
}

@keyframes floatY {
    0%,100% { transform: translateY(0); }
    50% { transform: translateY(-12px); }
}

.cube {
    position: absolute;
    inset: 0;
    transform-style: preserve-3d;
    animation: cubeSpin 20s linear infinite;
}

@keyframes cubeSpin {
    0% { transform: rotateX(-20deg) rotateY(0deg); }
    50% { transform: rotateX(-36deg) rotateY(180deg); }
    100% { transform: rotateX(-20deg) rotateY(360deg); }
}

.face {
    position: absolute;
    width: var(--s);
    height: var(--s);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: .2rem;
    font-size: calc(var(--s)*.3);
    border-radius: 16px;
    background: linear-gradient(145deg,#6366F1,#0D9488);
    border: 1.5px solid rgba(255,255,255,.75);
    box-shadow: inset 0 0 24px rgba(255,255,255,.20);
    backface-visibility: hidden;
}

.face svg {
    width: 38%;
    height: 38%;
    fill: none;
    stroke: #fff;
    stroke-width: 1.5;
    stroke-linecap: round;
    stroke-linejoin: round;
    filter: drop-shadow(0 0 6px rgba(255,255,255,.5));
}

.face small {
    font-family: 'Space Grotesk',sans-serif;
    font-size: calc(var(--s)*.1);
    letter-spacing: .12em;
    text-transform: uppercase;
    color: #fff;
    font-weight: 700;
}

.face.f1 { transform: translateZ(calc(var(--s)/2)); }
.face.f2 { transform: rotateY(180deg) translateZ(calc(var(--s)/2)); }
.face.f3 { transform: rotateY(90deg) translateZ(calc(var(--s)/2)); }
.face.f4 { transform: rotateY(-90deg) translateZ(calc(var(--s)/2)); }
.face.f5 { transform: rotateX(90deg) translateZ(calc(var(--s)/2)); }
.face.f6 { transform: rotateX(-90deg) translateZ(calc(var(--s)/2)); }

.orbit {
    position: absolute;
    width: calc(var(--s)*2);
    height: calc(var(--s)*2);
    left: 50%;
    top: 50%;
    margin: calc(var(--s)*-1) 0 0 calc(var(--s)*-1);
    border-radius: 50%;
    border: 1.5px solid rgba(79,70,229,.34);
    pointer-events: none;
}

.orbit::after {
    content: "";
    position: absolute;
    top: -7px;
    left: 50%;
    width: 14px;
    height: 14px;
    margin-left: -7px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 30%,#fff,#4F46E5 55%,#3730A3);
    box-shadow: 0 0 16px #4F46E5;
}

.orbit.o1 {
    transform: rotateX(74deg);
    animation: ringA 9s linear infinite;
}

.orbit.o2 {
    border-color: rgba(13,148,136,.34);
    transform: rotateX(74deg) rotateY(52deg);
    animation: ringB 13s linear infinite reverse;
}

.orbit.o2::after {
    background: radial-gradient(circle at 35% 30%,#fff,#0D9488 55%,#0F766E);
    box-shadow: 0 0 16px #0D9488;
}

@keyframes ringA {
    from { transform: rotateX(74deg) rotateZ(0); }
    to { transform: rotateX(74deg) rotateZ(360deg); }
}

@keyframes ringB {
    from { transform: rotateX(74deg) rotateY(52deg) rotateZ(0); }
    to { transform: rotateX(74deg) rotateY(52deg) rotateZ(360deg); }
}

/* SECTION HEADINGS */

.sec-label {
    font-size: .7rem;
    font-weight: 700;
    letter-spacing: .16em;
    text-transform: uppercase;
    color: var(--violet);
    margin-bottom: .2rem;
}

.sec-heading {
    position: relative;
    display: inline-block;
    font-family: 'Space Grotesk',sans-serif;
    font-size: clamp(1.55rem,4vw,2.1rem);
    font-weight: 700;
    color: #0F172A;
    margin: 0 0 .35rem;
}

.sec-heading::after {
    content: "";
    position: absolute;
    left: 0;
    bottom: -5px;
    height: 3px;
    width: 100%;
    border-radius: 3px;
    background: linear-gradient(90deg,#4F46E5,#0D9488,#D9468F);
    transform-origin: left;
    animation: drawLine 1.1s var(--ease) .3s backwards;
}

@keyframes drawLine {
    from { transform: scaleX(0); }
    to { transform: scaleX(1); }
}

.sec-desc {
    color: var(--muted);
    font-size: .9rem;
    margin: .55rem 0 1rem;
}

h3,h4 {
    font-family: 'Space Grotesk',sans-serif !important;
    color: #0F172A !important;
}

/* GLASS CARDS */

div[data-testid="stForm"],
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,.88) !important;
    backdrop-filter: blur(12px);
    border: 1px solid var(--line) !important;
    border-radius: 18px !important;
    box-shadow: 0 14px 34px rgba(30,41,90,.07),
                inset 0 1px 0 #fff;
    transition: border-color .3s,box-shadow .3s,transform .3s;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: var(--line-hover) !important;
    box-shadow: 0 18px 38px rgba(79,70,229,.10);
}

/* INPUTS */

.stTextInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] > div {
    border-radius: 12px !important;
    background: #FFFFFF !important;
    border: 1px solid var(--line) !important;
    color: var(--ink) !important;
    min-height: 46px;
    transition: border-color .2s,box-shadow .2s,transform .2s;
}

.stTextInput input:hover,
.stNumberInput input:hover {
    border-color: var(--line-hover) !important;
}

.stTextInput input:focus,
.stNumberInput input:focus {
    border-color: var(--violet) !important;
    box-shadow: 0 0 0 3px rgba(79,70,229,.12),
                0 8px 20px rgba(79,70,229,.08) !important;
    transform: translateY(-1px);
}

.stTextInput div[data-testid="InputInstructions"] {
    font-size: .73rem !important;
    color: var(--muted) !important;
}

.stTextInput label,
.stSelectbox label,
.stNumberInput label {
    font-weight: 600 !important;
    color: var(--ink) !important;
    font-size: .87rem !important;
}

/* BUTTONS */

.stButton button,
.stDownloadButton button,
.stFormSubmitButton button {
    position: relative;
    overflow: hidden;
    border-radius: 14px !important;
    font-weight: 700 !important;
    min-height: 48px;
    transition: transform .15s,box-shadow .15s,filter .2s;
}

.stButton button[kind="primary"],
.stFormSubmitButton button {
    border: 0 !important;
    color: #fff !important;
    background: linear-gradient(135deg,#4F46E5 0%,#6366F1 50%,#0D9488 100%) !important;
    box-shadow: 0 6px 0 #3730A3,
                0 16px 26px rgba(79,70,229,.18);
}

.stButton button[kind="primary"] *,
.stFormSubmitButton button * {
    color: #fff !important;
}

.stButton button[kind="primary"]::after,
.stFormSubmitButton button::after {
    content: "";
    position: absolute;
    top: 0;
    left: -80%;
    width: 50%;
    height: 100%;
    background: linear-gradient(100deg,transparent,rgba(255,255,255,.4),transparent);
    transform: skewX(-20deg);
    animation: sweep 3.6s ease-in-out infinite;
}

@keyframes sweep {
    0% { left: -80%; }
    55%,100% { left: 140%; }
}

.stButton button[kind="primary"]:hover,
.stFormSubmitButton button:hover {
    transform: translateY(-3px);
    box-shadow: 0 9px 0 #3730A3,
                0 22px 32px rgba(79,70,229,.22);
}

.stButton button[kind="primary"]:active,
.stFormSubmitButton button:active {
    transform: translateY(5px);
}

.stButton button:not([kind="primary"]),
.stDownloadButton button {
    background: #FFFFFF !important;
    color: #334155 !important;
    border: 1px solid var(--line) !important;
    box-shadow: 0 4px 0 rgba(55,48,163,.08);
}

.stButton button:not([kind="primary"]) *,
.stDownloadButton button * {
    color: #334155 !important;
}

.stButton button:not([kind="primary"]):hover,
.stDownloadButton button:hover {
    transform: translateY(-2px);
    border-color: var(--violet) !important;
    box-shadow: 0 6px 0 rgba(55,48,163,.08),
                0 14px 22px rgba(79,70,229,.10);
}

.stButton button:not([kind="primary"]):active,
.stDownloadButton button:active {
    transform: translateY(3px);
}

/* METRICS */

[data-testid="stMetric"] {
    background: linear-gradient(145deg,#FFFFFF,#EAF0FF);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: .95rem 1.05rem;
    box-shadow: 0 8px 0 rgba(55,48,163,.05),
                0 18px 30px rgba(30,41,90,.07),
                inset 0 1px 0 #fff;
    transition: transform .35s,box-shadow .35s,border-color .3s;
    animation: flipIn .8s var(--ease) backwards;
}

[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
    font-size: .8rem;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    font-family: 'Space Grotesk',sans-serif !important;
    font-size: 1.95rem !important;
    background: linear-gradient(90deg,#4F46E5,#0D9488);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent !important;
    -webkit-text-fill-color: transparent;
}

/* EXPANDERS AND TABS */

div[data-testid="stExpander"] {
    background: rgba(255,255,255,.88);
    border: 1px solid var(--line);
    border-radius: 14px;
    margin-bottom: .55rem;
    transition: border-color .25s,box-shadow .25s,transform .3s;
}

div[data-testid="stExpander"] summary {
    font-weight: 600;
    color: var(--ink);
}

div[data-testid="stExpander"] details[open] > div {
    animation: riseIn .45s var(--ease) both;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    border-bottom: 1px solid var(--line);
}

.stTabs [data-baseweb="tab"] {
    font-weight: 700;
    color: var(--muted);
    padding: 10px 16px;
    border-radius: 12px 12px 0 0;
    transition: color .2s,background .2s,transform .2s;
}

.stTabs [data-baseweb="tab"]:hover {
    color: var(--violet);
    background: rgba(79,70,229,.06);
    transform: translateY(-2px);
}

.stTabs [aria-selected="true"] {
    color: var(--violet) !important;
}

.stTabs [data-baseweb="tab-highlight"] {
    background: linear-gradient(90deg,#4F46E5,#0D9488) !important;
    height: 3px;
    box-shadow: 0 0 12px rgba(79,70,229,.18);
}

.stTabs [data-baseweb="tab-panel"] {
    animation: flipIn .55s var(--ease) both;
}

/* PROGRESS */

.stProgress > div > div > div > div {
    background: linear-gradient(90deg,#4F46E5,#0D9488,#D9468F,#4F46E5) !important;
    background-size: 250% 100% !important;
    animation: hue 4s linear infinite;
    box-shadow: 0 0 14px rgba(79,70,229,.18);
}

.stCheckbox label {
    transition: transform .2s;
}

.stCheckbox label:hover {
    transform: translateX(4px);
}

/* BADGES AND LINKS */

.badge {
    display: inline-block;
    background: rgba(79,70,229,.07);
    border: 1px solid rgba(79,70,229,.20);
    color: #4F46E5;
    border-radius: 999px;
    padding: .12rem .6rem;
    font-size: .73rem;
    font-weight: 700;
}

a {
    color: #4F46E5 !important;
    text-decoration: none;
}

a:hover {
    text-shadow: 0 0 10px rgba(79,70,229,.20);
}

/* FOOTER */

.exec-footer {
    text-align: center;
    color: var(--muted);
    font-size: .8rem;
    padding: 1.4rem 0 .4rem;
    border-top: 1px solid var(--line);
    margin-top: 2.3rem;
}

/* HOVER EFFECTS */

@media (hover:hover) and (pointer:fine) {
    [data-testid="stMetric"]:hover {
        transform: perspective(800px) rotateX(7deg) rotateY(-8deg) translateZ(14px) translateY(-4px);
        border-color: var(--line-hover);
        box-shadow: 0 12px 0 rgba(55,48,163,.05),
                    0 30px 44px rgba(79,70,229,.12);
    }

    div[data-testid="stExpander"]:hover {
        transform: perspective(900px) rotateY(-2.5deg) translateZ(8px) translateX(4px);
        border-color: var(--line-hover);
        box-shadow: 0 16px 30px rgba(79,70,229,.10);
    }

    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        transform: translateY(-3px);
    }
}

/* ACCESSIBILITY */

@media (prefers-reduced-motion: reduce) {
    *,*::before,*::after {
        animation-duration: .01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: .01ms !important;
    }
}

/* MOBILE */

@media (max-width:820px) {
    .block-container {
        padding: .7rem .8rem 2.5rem !important;
    }

    .exec-hero {
        grid-template-columns: 1fr;
        gap: .4rem;
        padding: 1.4rem 1.2rem;
        border-radius: 18px;
    }

    .exec-hero p {
        font-size: .89rem;
        line-height: 1.5;
    }

    .exec-hero h1 {
        text-shadow: 0 2px 0 rgba(79,70,229,.15);
    }

    .scene-wrap {
        min-height: 230px;
    }

    .scene {
        --s: 106px;
    }

    .hero-pill {
        font-size: .69rem;
        padding: .24rem .56rem;
    }

    .stApp::after {
        height: 34vh;
        background-size: 44px 44px;
    }

    div[data-testid="stForm"],
    div[data-testid="stVerticalBlockBorderWrapper"],
    .exec-hero {
        backdrop-filter: blur(6px);
    }
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_header() -> None:
    st.markdown(
        """
        <section class="exec-hero">
          <div>
            <div class="live-tag">
              <span class="pulse-dot"></span>
              Personal Learning Atlas
            </div>

            <h1>SkillNova <span>AI</span></h1>

            <p>
              Build structured, week-by-week learning roadmaps
              tailored to your current level, schedule,
              and target projects.
            </p>

            <div class="hero-pills">
              <span class="hero-pill">Weekly Plans</span>
              <span class="hero-pill">Curated Resources</span>
              <span class="hero-pill">Markdown Export</span>
            </div>
          </div>

          <div class="scene-wrap" aria-hidden="true">
            <div class="scene">
              <div class="orbit o1"></div>
              <div class="orbit o2"></div>

              <div class="cube">
                <div class="face f1">
                  <svg viewBox="0 0 24 24">
                    <circle cx="12" cy="12" r="9"/>
                    <circle cx="12" cy="12" r="5"/>
                    <circle cx="12" cy="12" r="1.5"/>
                  </svg>
                  <small>Goal</small>
                </div>

                <div class="face f2">
                  <svg viewBox="0 0 24 24">
                    <circle cx="12" cy="12" r="9"/>
                    <polygon points="15.5,8.5 13.5,13.5 8.5,15.5 10.5,10.5"/>
                  </svg>
                  <small>Plan</small>
                </div>

                <div class="face f3">
                  <svg viewBox="0 0 24 24">
                    <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/>
                    <path d="M4 19.5V21h16v-4"/>
                  </svg>
                  <small>Learn</small>
                </div>

                <div class="face f4">
                  <svg viewBox="0 0 24 24">
                    <polyline points="8,7 3,12 8,17"/>
                    <polyline points="16,7 21,12 16,17"/>
                    <line x1="14" y1="5" x2="10" y2="19"/>
                  </svg>
                  <small>Build</small>
                </div>

                <div class="face f5">
                  <svg viewBox="0 0 24 24">
                    <polyline points="3,17 9,11 13,15 21,6"/>
                    <polyline points="15,6 21,6 21,12"/>
                  </svg>
                  <small>Track</small>
                </div>

                <div class="face f6">
                  <svg viewBox="0 0 24 24">
                    <line x1="5" y1="21" x2="5" y2="3"/>
                    <path d="M5 4h13l-2.5 4 2.5 4H5"/>
                  </svg>
                  <small>Ship</small>
                </div>
              </div>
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
            duration = st.number_input(
                "Learning duration",
                min_value=1,
                max_value=MAX_WEEKS,
                value=8,
                step=1,
            )

        with c2:
            unit = st.selectbox("Duration unit", ["Weeks", "Months"])
            hours = st.number_input(
                "Daily study hours",
                min_value=0.5,
                max_value=12.0,
                value=2.0,
                step=0.5,
            )

        submitted = st.form_submit_button(
            "Build My Roadmap  →",
            use_container_width=True,
            type="primary",
        )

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
            title = (
                f"Week {week['week_number']}: "
                f"{week['title']} • {week['hours']:g} hrs"
            )

            with st.expander(title):
                if week["topics"]:
                    st.markdown("**Topics**")

                    for topic in week["topics"]:
                        st.markdown(f"- {topic}")

                if week["resources"]:
                    st.markdown("**Resources**")

                    for res in week["resources"]:
                        st.markdown(
                            f"- {res['title']} "
                            f"<span class='badge'>{res['type']}</span>",
                            unsafe_allow_html=True,
                        )

                if week["tasks"]:
                    st.markdown("**Actionable Tasks**")

                    for ti, task in enumerate(week["tasks"]):
                        st.checkbox(
                            task,
                            key=task_key(pi, wi, ti),
                        )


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

            st.markdown(
                f"<span class='badge'>{res['type']}</span> "
                f"&nbsp; Week {res['week']}",
                unsafe_allow_html=True,
            )

            st.markdown(f"[{label}]({url})")


def render_projects_tab(roadmap: dict) -> None:
    st.markdown("### Mini Projects")

    if roadmap["mini_projects"]:
        for p in roadmap["mini_projects"]:
            with st.container(border=True):
                week = (
                    f" &nbsp; <span class='badge'>Week {p['week']}</span>"
                    if p["week"] else ""
                )

                st.markdown(
                    f"**{p['title']}**{week}",
                    unsafe_allow_html=True,
                )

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

                for feature in fp["features"]:
                    st.markdown(f"- {feature}")

            if fp["skills_practiced"]:
                st.markdown(
                    "**Skills practiced:** "
                    + ", ".join(fp["skills_practiced"])
                )

            if fp["estimated_hours"]:
                st.markdown(
                    f"**Estimated time:** {fp['estimated_hours']:g} hrs"
                )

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
        st.progress(
            ratio,
            text=f"{done} of {total} tasks completed ({ratio:.0%})",
        )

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

        st.progress(
            value,
            text=f"{name}: {p_done}/{p_total}",
        )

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
          SkillNova AI · Personal Learning Atlas ·
          Powered by Streamlit &amp; Groq
        </div>
        """,
        unsafe_allow_html=True,
    )


def handle_submit(
    skill: str,
    level: str,
    duration: int,
    unit: str,
    hours: float,
) -> None:

    errors, weeks = validate_inputs(skill, duration, unit, hours)

    if errors:
        for err in errors:
            st.error(err)
        return

    try:
        with st.spinner("Crafting your learning roadmap..."):
            roadmap = generate_roadmap(
                skill.strip(),
                level,
                weeks,
                hours,
            )

    except RoadmapError as exc:
        st.error(str(exc))
        return

    except Exception:
        st.error("Something unexpected went wrong. Please try again.")
        return

    clear_task_state()

    st.session_state["roadmap"] = roadmap

    st.session_state["meta"] = {
        "skill": skill.strip(),
        "level": level,
        "hours": hours,
    }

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

        t1, t2, t3, t4 = st.tabs(
            ["Roadmap", "Resources", "Projects", "Progress"]
        )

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

