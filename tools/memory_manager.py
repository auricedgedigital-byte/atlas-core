import os, json
from datetime import datetime
from pathlib import Path

BASE = Path("C:/Atlas/memory")

def read(filename):
    p = BASE / filename
    return p.read_text(encoding="utf-8") if p.exists() else ""

def append(filename, content):
    p = BASE / filename
    with open(p, "a", encoding="utf-8") as f:
        f.write("\n" + content)

def log(event):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    append("activity_log.md", f"[{ts}] {event}")

def get_context(include_log=False):
    """
    Returns a COMPACT context string for the system prompt.
    Keeps token usage low by summarising instead of dumping full files.
    """
    soul = read("soul.md")
    user = read("user.md")
    projects = read("projects.md")
    trends = read("trends.md")

    # Only include last 20 lines of log to save tokens
    if include_log:
        log_lines = read("activity_log.md").strip().split("\n")
        recent_log = "\n".join(log_lines[-20:]) if log_lines else ""
        log_section = f"\n\nRECENT ACTIVITY:\n{recent_log}"
    else:
        log_section = ""

    return f"{soul}\n\nUSER:\n{user}\n\nPROJECTS:\n{projects}\n\nTRENDS:\n{trends}{log_section}"

def save_fact(key, value):
    """Save a specific fact for quick recall."""
    facts_path = BASE / "facts.json"
    facts = {}
    if facts_path.exists():
        try:
            facts = json.loads(facts_path.read_text(encoding="utf-8"))
        except:
            facts = {}
    facts[key] = {"value": value, "updated": datetime.now().isoformat()}
    facts_path.write_text(json.dumps(facts, indent=2), encoding="utf-8")

def recall_fact(key):
    """Recall a specific saved fact."""
    facts_path = BASE / "facts.json"
    if not facts_path.exists():
        return None
    try:
        facts = json.loads(facts_path.read_text(encoding="utf-8"))
        return facts.get(key, {}).get("value")
    except:
        return None
