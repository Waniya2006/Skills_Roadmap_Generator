"""
utils.py - Helpers for validation, the Groq API call, JSON parsing,
progress tracking, phase summary stats, and Markdown export.
"""

from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import quote_plus

import streamlit as st
from groq import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    Groq,
    RateLimitError,
)

from prompts import SYSTEM_PROMPT, build_user_prompt

# ----------------------------- Constants ---------------------------------
MODEL = "openai/gpt-oss-120b"
REQUEST_TIMEOUT = 90          # seconds to wait for the API
MAX_WEEKS = 26                # keeps the JSON small enough for one response
LEVELS = ["Beginner", "Intermediate", "Good Knowledge"]
PARSE_ERROR = (
    "🧩 The AI reply could not be read as a roadmap. "
    "Please click Generate again, or try a shorter duration."
)


class RoadmapError(Exception):
    """Error with a friendly message that is safe to show to the user."""


# ----------------------------- Validation --------------------------------
def to_weeks(duration: int, unit: str) -> int:
    """Convert the chosen duration to weeks (1 month = 4 weeks)."""
    return int(duration) * (4 if unit == "Months" else 1)


def validate_inputs(skill: str, duration: int, unit: str, hours: float) -> tuple[list[str], int]:
    """Check form inputs. Returns (list of error messages, duration in weeks)."""
    errors: list[str] = []
    skill = (skill or "").strip()
    weeks = to_weeks(duration, unit)

    if not skill:
        errors.append("Skill name cannot be empty.")
    elif len(skill) > 80:
        errors.append("Skill name must be 80 characters or fewer.")

    if not 0.5 <= hours <= 12:
        errors.append("Daily study hours must be between 0.5 and 12.")

    if weeks < 1:
        errors.append("Duration must be at least 1 week.")
    elif weeks > MAX_WEEKS:
        errors.append(f"Duration is too long. Please choose up to {MAX_WEEKS} weeks (6 months).")

    return errors, weeks


# ----------------------------- Groq API ----------------------------------
def get_api_key() -> str:
    """Read the Groq key from .streamlit/secrets.toml (never hard-coded)."""
    try:
        key = st.secrets["GROQ_API_KEY"]
    except Exception:
        key = ""
    if not key or str(key).startswith("your_"):
        raise RoadmapError(
            "🔑 Groq API key not found. Add GROQ_API_KEY to .streamlit/secrets.toml and restart the app."
        )
    return str(key)


def _request(client: Groq, messages: list[dict], json_mode: bool):
    """Send one chat completion request."""
    kwargs: dict[str, Any] = dict(
        model=MODEL,
        messages=messages,
        temperature=0.4,
        max_completion_tokens=12000,
        reasoning_effort="low",
    )
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    return client.chat.completions.create(**kwargs)


@st.cache_data(show_spinner=False, ttl=3600)
def generate_roadmap(skill: str, level: str, weeks: int, hours_per_day: float) -> dict:
    """
    Ask the model for a roadmap and return it as a clean dict.
    Cached for 1 hour so the same inputs do not use extra API calls.
    Errors are raised as RoadmapError (errors are never cached).
    """
    client = Groq(api_key=get_api_key(), timeout=REQUEST_TIMEOUT, max_retries=1)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": build_user_prompt(skill, level, weeks, hours_per_day)},
    ]

    try:
        try:
            response = _request(client, messages, json_mode=True)
        except BadRequestError:
            response = _request(client, messages, json_mode=False)
        raw_text = response.choices[0].message.content or ""
    except AuthenticationError:
        raise RoadmapError("🔑 Your Groq API key was rejected. Check GROQ_API_KEY in secrets.toml.")
    except RateLimitError:
        raise RoadmapError("⏱️ Groq rate limit reached. Please wait a minute and try again.")
    except APITimeoutError:
        raise RoadmapError("⌛ The request timed out. Please try again, or choose a shorter duration.")
    except APIConnectionError:
        raise RoadmapError("📡 Could not reach Groq. Check your internet connection and try again.")
    except APIStatusError as exc:
        raise RoadmapError(f"⚠️ Groq returned an error (status {exc.status_code}). Please try again later.")

    return parse_roadmap(raw_text)


# ----------------------------- Parsing -----------------------------------
def extract_json(raw: str) -> Any:
    """Safely turn the model's reply into a Python object."""
    text = (raw or "").strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            pass
    raise RoadmapError(PARSE_ERROR)


def _text(value: Any, default: str = "") -> str:
    return str(value).strip() if value is not None and str(value).strip() else default


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _as_list(value: Any) -> list:
    return value if isinstance(value, list) else []


def _text_list(value: Any) -> list[str]:
    if isinstance(value, str):
        value = [value]
    return [str(v).strip() for v in _as_list(value) if str(v).strip()]


def _normalize_resource(item: Any) -> dict | None:
    """Clean one resource entry. Only http(s) links are kept."""
    if isinstance(item, str):
        item = {"title": item}
    if not isinstance(item, dict):
        return None
    title = _text(item.get("title") or item.get("name"))
    if not title:
        return None
    url = _text(item.get("url"))
    if not url.lower().startswith(("http://", "https://")):
        url = ""
    return {"title": title, "type": _text(item.get("type"), "Resource"), "url": url}


def normalize_roadmap(data: Any) -> dict:
    """Validate the structure and fill in safe defaults for missing fields."""
    if not isinstance(data, dict) or not isinstance(data.get("phases"), list):
        raise RoadmapError(PARSE_ERROR)

    phases, counter = [], 0
    for raw_phase in data["phases"]:
        if not isinstance(raw_phase, dict):
            continue
        weeks = []
        for raw_week in _as_list(raw_phase.get("weeks")):
            if not isinstance(raw_week, dict):
                continue
            counter += 1
            resources = [_normalize_resource(r) for r in _as_list(raw_week.get("resources"))]
            weeks.append(
                {
                    "week_number": int(_num(raw_week.get("week_number"), counter)) or counter,
                    "title": _text(raw_week.get("title"), f"Week {counter}"),
                    "hours": _num(raw_week.get("hours")),
                    "topics": _text_list(raw_week.get("topics")),
                    "resources": [r for r in resources if r],
                    "tasks": _text_list(raw_week.get("tasks")),
                }
            )
        if weeks:
            phases.append(
                {
                    "name": _text(raw_phase.get("name"), f"Phase {len(phases) + 1}"),
                    "goal": _text(raw_phase.get("goal")),
                    "weeks": weeks,
                }
            )
    if not phases:
        raise RoadmapError(PARSE_ERROR)

    mini_projects = []
    for p in _as_list(data.get("mini_projects")):
        if isinstance(p, dict) and _text(p.get("title")):
            mini_projects.append(
                {
                    "title": _text(p.get("title")),
                    "description": _text(p.get("description")),
                    "week": int(_num(p.get("week"), 0)),
                }
            )

    fp = data.get("final_project")
    final_project = None
    if isinstance(fp, dict) and _text(fp.get("title")):
        final_project = {
            "title": _text(fp.get("title")),
            "description": _text(fp.get("description")),
            "features": _text_list(fp.get("features")),
            "skills_practiced": _text_list(fp.get("skills_practiced")),
            "estimated_hours": _num(fp.get("estimated_hours")),
        }

    return {
        "title": _text(data.get("title"), "Your Learning Roadmap"),
        "summary": _text(data.get("summary")),
        "phases": phases,
        "mini_projects": mini_projects,
        "final_project": final_project,
        "tips": _text_list(data.get("tips")),
    }


def parse_roadmap(raw_text: str) -> dict:
    """Raw model text -> clean roadmap dict (raises RoadmapError on failure)."""
    return normalize_roadmap(extract_json(raw_text))


# ----------------------------- Stats & progress --------------------------
def roadmap_stats(roadmap: dict) -> tuple[int, float, int]:
    """Return (total weeks, total hours, number of projects)."""
    weeks = sum(len(p["weeks"]) for p in roadmap["phases"])
    hours = sum(w["hours"] for p in roadmap["phases"] for w in p["weeks"])
    projects = len(roadmap["mini_projects"]) + (1 if roadmap["final_project"] else 0)
    return weeks, hours, projects


def task_key(phase_idx: int, week_idx: int, task_idx: int) -> str:
    """Unique session_state key for one task checkbox."""
    return f"task_{phase_idx}_{week_idx}_{task_idx}"


def progress_stats(roadmap: dict) -> tuple[int, int]:
    """Return (tasks done, total tasks) using the checkbox states."""
    done = total = 0
    for pi, phase in enumerate(roadmap["phases"]):
        for wi, week in enumerate(phase["weeks"]):
            for ti, _ in enumerate(week["tasks"]):
                total += 1
                done += bool(st.session_state.get(task_key(pi, wi, ti), False))
    return done, total


def phase_progress(roadmap: dict) -> list[tuple[str, int, int]]:
    """Return (phase name, done, total) for every phase."""
    result = []
    for pi, phase in enumerate(roadmap["phases"]):
        done = total = 0
        for wi, week in enumerate(phase["weeks"]):
            for ti, _ in enumerate(week["tasks"]):
                total += 1
                done += bool(st.session_state.get(task_key(pi, wi, ti), False))
        result.append((phase["name"], done, total))
    return result


def clear_task_state() -> None:
    """Remove all saved checkbox states (used when a new roadmap is made)."""
    for key in [k for k in st.session_state.keys() if isinstance(k, str) and k.startswith("task_")]:
        del st.session_state[key]


def reset_progress() -> None:
    """Untick every task (used as a button callback)."""
    for key in [k for k in st.session_state.keys() if isinstance(k, str) and k.startswith("task_")]:
        st.session_state[key] = False


# ----------------------------- Resources ---------------------------------
def resource_link(resource: dict) -> tuple[str, str]:
    """Return (label, url). Falls back to a web search if no safe URL exists."""
    url = resource.get("url") or ""
    label = "🔗 Open resource"
    if not url:
        url = "https://www.google.com/search?q=" + quote_plus(resource["title"])
        label = "🔎 Search online"
    return label, url.replace("(", "%28").replace(")", "%29")


def collect_resources(roadmap: dict) -> list[dict]:
    """Gather unique resources from all weeks (first week they appear in)."""
    seen, items = set(), []
    for phase in roadmap["phases"]:
        for week in phase["weeks"]:
            for res in week["resources"]:
                key = res["title"].lower()
                if key not in seen:
                    seen.add(key)
                    items.append({**res, "week": week["week_number"]})
    return items


# ----------------------------- Markdown export ---------------------------
def roadmap_to_markdown(roadmap: dict, meta: dict) -> str:
    """Convert the roadmap into a Markdown document for download."""
    weeks, hours, projects = roadmap_stats(roadmap)
    done, total = progress_stats(roadmap)
    lines = [
        f"# {roadmap['title']}",
        "",
        f"**Skill:** {meta['skill']}  ",
        f"**Level:** {meta['level']}  ",
        f"**Duration:** {weeks} weeks  ",
        f"**Daily study:** {meta['hours']} h  ",
        f"**Total hours:** {hours:g}  ",
        f"**Projects:** {projects}  ",
        f"**Completion:** {done}/{total} tasks",
        "",
    ]
    if roadmap["summary"]:
        lines += [roadmap["summary"], ""]

    for pi, phase in enumerate(roadmap["phases"], start=1):
        lines += [f"## Phase {pi}: {phase['name']}", ""]
        if phase["goal"]:
            lines += [f"_Goal: {phase['goal']}_", ""]
        for wi, week in enumerate(phase["weeks"]):
            lines += [f"### Week {week['week_number']}: {week['title']} ({week['hours']:g} h)", ""]
            if week["topics"]:
                lines += ["**Topics**"] + [f"- {t}" for t in week["topics"]] + [""]
            if week["resources"]:
                lines += ["**Resources**"]
                for r in week["resources"]:
                    link = f" - {r['url']}" if r["url"] else ""
                    lines.append(f"- {r['title']} ({r['type']}){link}")
                lines.append("")
            if week["tasks"]:
                lines += ["**Tasks**"]
                for ti, t in enumerate(week["tasks"]):
                    checked = "x" if st.session_state.get(task_key(pi - 1, wi, ti), False) else " "
                    lines.append(f"- [{checked}] {t}")
                lines.append("")

    if roadmap["mini_projects"]:
        lines += ["## Mini Projects", ""]
        for p in roadmap["mini_projects"]:
            wk = f" (Week {p['week']})" if p["week"] else ""
            lines.append(f"- **{p['title']}**{wk}: {p['description']}")
        lines.append("")

    fp = roadmap["final_project"]
    if fp:
        lines += [f"## Final Project: {fp['title']}", "", fp["description"], ""]
        if fp["features"]:
            lines += ["**Features**"] + [f"- {f}" for f in fp["features"]] + [""]
        if fp["skills_practiced"]:
            lines += ["**Skills practiced:** " + ", ".join(fp["skills_practiced"]), ""]
        if fp["estimated_hours"]:
            lines += [f"**Estimated time:** {fp['estimated_hours']:g} h", ""]

    if roadmap["tips"]:
        lines += ["## Tips", ""] + [f"- {t}" for t in roadmap["tips"]] + [""]

    lines.append("---\n_Generated by SkillNova AI_")
    return "\n".join(lines)
