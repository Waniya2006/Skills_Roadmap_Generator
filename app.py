"""
app.py - AI Skill Roadmap Generator (Streamlit UI)
Theme: Sky & Mint (light, interactive)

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
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap');

:root {
  --bg: #f5f8ff;
  --surface: #ffffff;
  --tint: #eaf0ff;
  --ink: #0f172a;
  --muted: #64748b;
  --indigo: #4f46e5;
  --indigo-dark: #3730a3;
  --teal: #0d9488;
  --amber: #f59e0b;
  --line: rgba(15, 23, 42, 0.10);
  --line-hover: rgba(79, 70, 229, 0.45);
  --shadow: 0 6px 22px rgba(30, 41, 90, 0.08);
  --shadow-hover: 0 18px 40px rgba(79, 70, 229, 0.18);
  --ease: cubic-bezier(.22, .8, .24, 1);
}

/* ---------------- Base ---------------- */
.stApp {
  background: var(--bg);
  color: var(--ink);
  font-family: 'Inter', sans-serif;
  overflow-x: hidden;
}
.stApp, .stApp p, .stApp li, .stApp label { color: var(--ink); }

/* Drifting pastel color washes */
.stApp::before {
  content: "";
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background:
    radial-gradient(520px circle at 10% 6%, rgba(79, 70, 229, 0.16), transparent 60%),
    radial-gradient(560px circle at 92% 14%, rgba(13, 148, 136, 0.15), transparent 60%),
    radial-gradient(600px circle at 55% 100%, rgba(245, 158, 11, 0.13), transparent 62%);
  background-size: 140% 140%;
  animation: wash 20s ease-in-out infinite alternate;
}
@keyframes wash {
  0% { background-position: 0% 0%; }
  100% { background-position: 100% 70%; }
}
/* Dotted paper */
.stApp::after {
  content: "";
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background-image: radial-gradient(rgba(79, 70, 229, 0.14) 1px, transparent 1.4px);
  background-size: 24px 24px;
  -webkit-mask-image: linear-gradient(to bottom, #000, transparent 70%);
  mask-image: linear-gradient(to bottom, #000, transparent 70%);
  animation: dots 30s linear infinite;
}
@keyframes dots { to { background-position: 240px 120px; } }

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
  from { opacity: 0; transform: translateY(18px); }
  to { opacity: 1; transform: none; }
}

/* ---------------- Hero ---------------- */
.exec-hero {
  position: relative;
  display: grid;
  grid-template-columns: 1.2fr 0.8fr;
  align-items: center;
  gap: 1.4rem;
  padding: 2.3rem 2.5rem;
  margin-bottom: 1.4rem;
  border-radius: 24px;
  background: linear-gradient(145deg, #ffffff 0%, #eef3ff 100%);
  border: 1px solid var(--line);
  box-shadow: var(--shadow), inset 0 1px 0 #fff;
  overflow: hidden;
  animation: riseIn 0.8s var(--ease) backwards;
}
.exec-hero::after {
  content: "";
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 4px;
  background: linear-gradient(90deg, var(--indigo), var(--teal), var(--amber), var(--indigo));
  background-size: 250% 100%;
  animation: slide 6s linear infinite;
}
@keyframes slide { to { background-position: 250% 0; } }
.live-tag {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--indigo);
  padding: 0.32rem 0.8rem;
  border-radius: 999px;
  border: 1px solid rgba(79, 70, 229, 0.25);
  background: rgba(79, 70, 229, 0.07);
  margin-bottom: 0.85rem;
}
.pulse-dot {
  width: 7px; height: 7px; border-radius: 50%;
  background: var(--teal);
  animation: ping 2.2s ease-out infinite;
}
@keyframes ping {
  0% { box-shadow: 0 0 0 0 rgba(13, 148, 136, 0.6); }
  75% { box-shadow: 0 0 0 10px rgba(13, 148, 136, 0); }
  100% { box-shadow: 0 0 0 0 rgba(13, 148, 136, 0); }
}
.exec-hero h1 {
  font-family: 'Plus Jakarta Sans', sans-serif;
  font-size: clamp(2.3rem, 5vw, 3.6rem);
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 1.05;
  margin: 0;
  color: var(--ink);
}
.exec-hero h1 span {
  background: linear-gradient(90deg, var(--indigo), var(--teal), var(--indigo));
  background-size: 220% auto;
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: slide 5s linear infinite;
}
.exec-hero p {
  margin: 0.9rem 0 0;
  max-width: 520px;
  color: var(--muted);
  font-size: 0.97rem;
  line-height: 1.65;
}
.hero-pills { display: flex; flex-wrap: wrap; gap: 0.45rem; margin-top: 1.1rem; }
.hero-pill {
  font-size: 0.74rem;
  font-weight: 600;
  color: var(--indigo-dark);
  padding: 0.34rem 0.8rem;
  border-radius: 999px;
  background: #fff;
  border: 1px solid var(--line);
  transition: transform 0.25s var(--ease), border-color 0.25s, box-shadow 0.25s, background 0.25s, color 0.25s;
}
.hero-pill:hover {
  transform: translateY(-3px);
  border-color: var(--indigo);
  background: var(--indigo);
  color: #fff;
  box-shadow: 0 10px 20px rgba(79, 70, 229, 0.3);
}

/* Roadmap path illustration */
.path-wrap { display: flex; justify-content: center; align-items: center; }
.path-svg { width: 100%; max-width: 340px; height: auto; overflow: visible; }
.path-bg { fill: none; stroke: rgba(79, 70, 229, 0.14); stroke-width: 6; stroke-linecap: round; }
.path-draw {
  fill: none;
  stroke: url(#pg);
  stroke-width: 6;
  stroke-linecap: round;
  stroke-dasharray: 100;
  stroke-dashoffset: 100;
  animation: drawPath 3.2s var(--ease) 0.4s forwards;
}
@keyframes drawPath { to { stroke-dashoffset: 0; } }
.node-group { cursor: pointer; }
.node-group:hover .node {
  transform: scale(1.32);
  fill: #eef2ff;
  filter: drop-shadow(0 0 8px rgba(79, 70, 229, 0.45));
}
.node-group:hover .path-label {
  fill: var(--indigo);
}
.node {
  fill: #fff;
  stroke: var(--indigo);
  stroke-width: 3.5;
  transform-box: fill-box;
  transform-origin: center;
  transform: scale(0);
  transition: transform 0.25s var(--ease), fill 0.25s, filter 0.25s;
  animation: pop 0.6s cubic-bezier(.3, 1.6, .5, 1) forwards;
}
.node.n1 { animation-delay: 0.5s; }
.node.n2 { animation-delay: 1.1s; }
.node.n3 { animation-delay: 1.7s; }
.node.n4 { animation-delay: 2.3s; }
.node.n5 { animation-delay: 3.0s; stroke: var(--teal); }
@keyframes pop { to { transform: scale(1); } }
.node-ring {
  fill: none;
  stroke: var(--teal);
  stroke-width: 2;
  transform-box: fill-box;
  transform-origin: center;
  opacity: 0;
  animation: ripple 2.4s ease-out 3.4s infinite;
}
@keyframes ripple {
  0% { transform: scale(0.8); opacity: 0.8; }
  100% { transform: scale(2.6); opacity: 0; }
}
.path-label {
  font-family: 'Inter', sans-serif;
  font-size: 11px;
  font-weight: 700;
  fill: var(--indigo-dark);
  opacity: 0;
  transition: fill 0.25s ease;
  animation: fadeIn 0.6s ease forwards;
}
.path-label.l1 { animation-delay: 0.8s; }
.path-label.l2 { animation-delay: 1.4s; }
.path-label.l3 { animation-delay: 2.0s; }
.path-label.l4 { animation-delay: 2.6s; }
.path-label.l5 { animation-delay: 3.3s; fill: var(--teal); }
@keyframes fadeIn { to { opacity: 1; } }

/* ---------------- Section headings ---------------- */
.sec-label {
  font-size: 0.7rem; font-weight: 700; letter-spacing: 0.16em;
  text-transform: uppercase; color: var(--teal); margin-bottom: 0.2rem;
}
.sec-heading {
  position: relative;
  display: inline-block;
  font-family: 'Plus Jakarta Sans', sans-serif;
  font-size: clamp(1.55rem, 4vw, 2.1rem);
  font-weight: 800;
  letter-spacing: -0.02em;
  color: var(--ink);
  margin: 0 0 0.35rem;
}
.sec-heading::after {
  content: "";
  position: absolute;
  left: 0; bottom: -5px;
  height: 4px; width: 100%;
  border-radius: 4px;
  background: linear-gradient(90deg, var(--indigo), var(--teal), var(--amber));
  transform-origin: left;
  animation: drawLine 1.1s var(--ease) 0.3s backwards;
}
@keyframes drawLine { from { transform: scaleX(0); } to { transform: scaleX(1); } }
.sec-desc { color: var(--muted); font-size: 0.9rem; margin: 0.6rem 0 1rem; }

h3, h4 { font-family: 'Plus Jakarta Sans', sans-serif !important; color: var(--ink) !important; letter-spacing: -0.01em; }

/* ---------------- Cards + Glass Sheen ---------------- */
div[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"] {
  position: relative;
  overflow: hidden;
  background: var(--surface) !important;
  border: 1px solid var(--line) !important;
  border-radius: 18px !important;
  box-shadow: var(--shadow);
  transition: border-color 0.3s var(--ease), box-shadow 0.3s var(--ease), transform 0.3s var(--ease);
}
div[data-testid="stVerticalBlockBorderWrapper"]::before {
  content: "";
  position: absolute;
  top: 0; left: -120%;
  width: 65%; height: 100%;
  background: linear-gradient(105deg, transparent, rgba(79, 70, 229, 0.06), rgba(13, 148, 136, 0.06), transparent);
  transform: skewX(-18deg);
  pointer-events: none;
  transition: left 0.65s var(--ease);
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
  border-color: var(--line-hover) !important;
  box-shadow: var(--shadow-hover);
  transform: translateY(-2px);
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover::before {
  left: 140%;
}

/* ---------------- Inputs ---------------- */
.stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] > div {
  border-radius: 12px !important;
  background: #f8faff !important;
  border: 1.5px solid var(--line) !important;
  color: var(--ink) !important;
  min-height: 46px;
  transition: border-color 0.2s, box-shadow 0.2s, background 0.2s, transform 0.2s;
}
.stTextInput input:hover, .stNumberInput input:hover { border-color: var(--line-hover) !important; background: #fff !important; }
.stTextInput input:focus, .stNumberInput input:focus {
  background: #fff !important;
  border-color: var(--indigo) !important;
  box-shadow: 0 0 0 4px rgba(79, 70, 229, 0.15) !important;
  transform: translateY(-1px);
}
.stTextInput div[data-testid="InputInstructions"] { font-size: 0.73rem !important; color: var(--muted) !important; }
.stTextInput label, .stSelectbox label, .stNumberInput label {
  font-weight: 600 !important; color: var(--ink) !important; font-size: 0.87rem !important;
}

/* ---------------- Buttons ---------------- */
.stButton button, .stDownloadButton button, .stFormSubmitButton button {
  position: relative;
  overflow: hidden;
  border-radius: 14px !important;
  font-weight: 700 !important;
  min-height: 48px;
  transition: transform 0.2s var(--ease), box-shadow 0.25s var(--ease), background-position 0.4s, border-color 0.2s;
}
.stButton button[kind="primary"], .stFormSubmitButton button {
  border: 0 !important;
  color: #fff !important;
  background: linear-gradient(120deg, var(--indigo) 0%, #6366f1 40%, var(--teal) 100%) !important;
  background-size: 180% 100% !important;
  background-position: 0% 0;
  box-shadow: 0 10px 24px rgba(79, 70, 229, 0.32);
}
.stButton button[kind="primary"] *, .stFormSubmitButton button * { color: #fff !important; }
.stButton button[kind="primary"]::after, .stFormSubmitButton button::after {
  content: "";
  position: absolute;
  top: 0; left: -80%;
  width: 50%; height: 100%;
  background: linear-gradient(100deg, transparent, rgba(255, 255, 255, 0.45), transparent);
  transform: skewX(-20deg);
  animation: sweep 3.6s ease-in-out infinite;
}
@keyframes sweep { 0% { left: -80%; } 55%, 100% { left: 140%; } }
.stButton button[kind="primary"]:hover, .stFormSubmitButton button:hover {
  transform: translateY(-3px);
  background-position: 100% 0 !important;
  box-shadow: 0 16px 32px rgba(79, 70, 229, 0.38);
}
.stButton button[kind="primary"]:active, .stFormSubmitButton button:active {
  transform: translateY(1px) scale(0.985);
  box-shadow: 0 4px 10px rgba(79, 70, 229, 0.3);
}
.stButton button:not([kind="primary"]), .stDownloadButton button {
  background: #fff !important;
  color: var(--indigo-dark) !important;
  border: 1.5px solid rgba(79, 70, 229, 0.3) !important;
  box-shadow: var(--shadow);
}
.stButton button:not([kind="primary"]) *, .stDownloadButton button * { color: var(--indigo-dark) !important; }
.stButton button:not([kind="primary"]):hover, .stDownloadButton button:hover {
  transform: translateY(-2px);
  border-color: var(--indigo) !important;
  box-shadow: var(--shadow-hover);
}
.stButton button:not([kind="primary"]):active, .stDownloadButton button:active { transform: translateY(1px); }

/* ---------------- Metrics ---------------- */
[data-testid="stMetric"] {
  position: relative;
  overflow: hidden;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 1rem 1.05rem 0.95rem;
  box-shadow: var(--shadow);
  transition: transform 0.3s var(--ease), box-shadow 0.3s var(--ease), border-color 0.3s;
  animation: riseIn 0.7s var(--ease) backwards;
}
[data-testid="stMetric"]::before {
  content: "";
  position: absolute;
  left: 0; top: 0;
  height: 4px; width: 38%;
  background: linear-gradient(90deg, var(--indigo), var(--teal));
  transition: width 0.45s var(--ease);
}
[data-testid="stMetric"]:hover { transform: translateY(-5px); border-color: var(--line-hover); box-shadow: var(--shadow-hover); }
[data-testid="stMetric"]:hover::before { width: 100%; }
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: 0.8rem; font-weight: 600; }
[data-testid="stMetricValue"] {
  font-family: 'Plus Jakarta Sans', sans-serif !important;
  font-size: 1.95rem !important;
  font-weight: 800;
  background: linear-gradient(90deg, var(--indigo), var(--teal));
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent !important;
  -webkit-text-fill-color: transparent;
}

/* ---------------- Expanders, tabs ---------------- */
div[data-testid="stExpander"] {
  background: var(--surface);
  border: 1px solid var(--line);
  border-left: 4px solid rgba(79, 70, 229, 0.35);
  border-radius: 14px;
  margin-bottom: 0.55rem;
  box-shadow: 0 2px 8px rgba(30, 41, 90, 0.05);
  transition: border-color 0.25s, box-shadow 0.25s, transform 0.3s var(--ease);
}
div[data-testid="stExpander"]:hover {
  border-left-color: var(--teal);
  box-shadow: var(--shadow-hover);
  transform: translateX(4px);
}
div[data-testid="stExpander"] summary { font-weight: 600; color: var(--ink); }
div[data-testid="stExpander"] details[open] > div { animation: riseIn 0.45s var(--ease) both; }

/* Pill tabs */
.stTabs [data-baseweb="tab-list"] {
  gap: 4px;
  padding: 5px;
  background: var(--tint);
  border-radius: 14px;
  border: 0;
}
.stTabs [data-baseweb="tab"] {
  font-weight: 700;
  color: var(--muted);
  padding: 9px 16px;
  border-radius: 10px;
  transition: color 0.2s, background 0.25s, box-shadow 0.25s, transform 0.2s;
}
.stTabs [data-baseweb="tab"]:hover { color: var(--indigo); transform: translateY(-1px); }
.stTabs [aria-selected="true"] {
  color: var(--indigo-dark) !important;
  background: #fff;
  box-shadow: 0 4px 12px rgba(79, 70, 229, 0.18);
}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }
.stTabs [data-baseweb="tab-panel"] { animation: riseIn 0.5s var(--ease) both; }

/* Progress + Ribbon */
.progress-ribbon {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--indigo-dark);
  padding: 0.55rem 0.85rem;
  border-radius: 12px;
  background: linear-gradient(90deg, rgba(79, 70, 229, 0.08), rgba(13, 148, 136, 0.10));
  border: 1px solid rgba(79, 70, 229, 0.18);
  margin-bottom: 0.8rem;
}
.ribbon-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--amber);
  box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.65);
  animation: amberPulse 2s ease-out infinite;
}
@keyframes amberPulse {
  0% { box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.65); }
  75% { box-shadow: 0 0 0 8px rgba(245, 158, 11, 0); }
  100% { box-shadow: 0 0 0 0 rgba(245, 158, 11, 0); }
}

.stProgress > div > div > div > div {
  background: linear-gradient(90deg, var(--indigo), var(--teal), var(--amber), var(--indigo)) !important;
  background-size: 250% 100% !important;
  animation: slide 4s linear infinite;
}

.stCheckbox label { transition: transform 0.2s var(--ease), color 0.2s; }
.stCheckbox label:hover { transform: translateX(4px); color: var(--indigo); }

.badge {
  display: inline-block;
  background: rgba(79, 70, 229, 0.08);
  border: 1px solid rgba(79, 70, 229, 0.25);
  color: var(--indigo-dark);
  border-radius: 999px;
  padding: 0.12rem 0.62rem;
  font-size: 0.73rem;
  font-weight: 700;
}

a {
  color: var(--indigo) !important;
  text-decoration: none;
  background-image: linear-gradient(var(--teal), var(--teal));
  background-size: 0 2px;
  background-repeat: no-repeat;
  background-position: 0 100%;
  transition: background-size 0.3s var(--ease);
}
a:hover { background-size: 100% 2px; }

.exec-footer {
  text-align: center;
  color: var(--muted);
  font-size: 0.8rem;
  padding: 1.4rem 0 0.4rem;
  border-top: 1px solid var(--line);
  margin-top: 2.3rem;
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; transition-duration: 0.01ms !important; }
  .path-draw { stroke-dashoffset: 0; }
  .node, .path-label { opacity: 1; transform: none; }
}

/* ---------------- Mobile ---------------- */
@media (max-width: 820px) {
  .block-container { padding: 0.7rem 0.8rem 2.5rem !important; }
  .exec-hero { grid-template-columns: 1fr; gap: 0.6rem; padding: 1.5rem 1.2rem 1.2rem; border-radius: 18px; }
  .exec-hero p { font-size: 0.89rem; line-height: 1.5; }
  .path-svg { max-width: 300px; }
  .hero-pill { font-size: 0.69rem; padding: 0.26rem 0.6rem; }
  .stTabs [data-baseweb="tab"] { padding: 8px 10px; font-size: 0.82rem; }
  div[data-testid="stExpander"]:hover { transform: none; }
  div[data-testid="stVerticalBlockBorderWrapper"]:hover { transform: none; }
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_header() -> None:
    st.markdown(
        """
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
          <div class="path-wrap" aria-hidden="true">
            <svg class="path-svg" viewBox="0 0 320 250" xmlns="http://www.w3.org/2000/svg">
              <defs>
                <linearGradient id="pg" x1="0" y1="1" x2="1" y2="0">
                  <stop offset="0%" stop-color="#4f46e5"/>
                  <stop offset="60%" stop-color="#6366f1"/>
                  <stop offset="100%" stop-color="#0d9488"/>
                </linearGradient>
              </defs>
              <path id="rp" class="path-bg"
                d="M30 214 H90 Q110 214 110 194 V160 Q110 140 130 140 H190 Q210 140 210 120 V86 Q210 66 230 66 H292"/>
              <path class="path-draw" pathLength="100"
                d="M30 214 H90 Q110 214 110 194 V160 Q110 140 130 140 H190 Q210 140 210 120 V86 Q210 66 230 66 H292"/>

              <g class="node-group">
                <circle class="node n1" cx="30" cy="214" r="8"/>
                <text class="path-label l1" x="30" y="238" text-anchor="start">Start</text>
              </g>
              <g class="node-group">
                <circle class="node n2" cx="110" cy="172" r="8"/>
                <text class="path-label l2" x="124" y="176" text-anchor="start">Basics</text>
              </g>
              <g class="node-group">
                <circle class="node n3" cx="160" cy="140" r="8"/>
                <text class="path-label l3" x="160" y="165" text-anchor="middle">Practice</text>
              </g>
              <g class="node-group">
                <circle class="node n4" cx="210" cy="104" r="8"/>
                <text class="path-label l4" x="224" y="108" text-anchor="start">Projects</text>
              </g>
              <g class="node-group">
                <circle class="node n5" cx="292" cy="66" r="9"/>
                <circle class="node-ring" cx="292" cy="66" r="9"/>
                <text class="path-label l5" x="292" y="46" text-anchor="end">Mastery</text>
              </g>

              <circle r="5.5" fill="#f59e0b" stroke="#fff" stroke-width="2">
                <animateMotion dur="6s" begin="3.4s" repeatCount="indefinite" rotate="auto">
                  <mpath href="#rp"/>
                </animateMotion>
              </circle>
            </svg>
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
        stage = "Ready to start" if done == 0 else ("Mastery achieved" if total and done == total else "Active momentum")
        st.markdown(
            f'<div class="progress-ribbon"><span class="ribbon-dot"></span><span>Status: {stage}</span></div>',
            unsafe_allow_html=True,
        )
        st.progress(ratio, text=f"{done} of {total} tasks completed ({ratio:.0%})")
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
