import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.model_manager import call_model
from tools.memory_manager import log_event
import requests
from bs4 import BeautifulSoup

def scribe(task):
    log_event(f"SCRIBE: {task[:60]}")
    return call_model(
        [{"role": "user", "content": task}],
        system_prompt="You are SCRIBE, expert researcher and writer for AuricEdge AI agency. Be thorough, clear, and well-structured.",
        max_tokens=1500
    )

def scout(task, url=""):
    log_event(f"SCOUT: {task[:60]}")
    scraped = ""
    if url:
        try:
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
            soup = BeautifulSoup(r.text, "html.parser")
            for t in soup(["script", "style", "nav", "footer"]):
                t.decompose()
            scraped = soup.get_text(separator="\n", strip=True)[:3000]
        except Exception as e:
            scraped = f"Scrape failed: {e}"
    content = task
    if scraped:
        content += f"\n\nScraped content from {url}:\n{scraped}"
    return call_model(
        [{"role": "user", "content": content}],
        system_prompt="You are SCOUT, expert web researcher and data extractor for AuricEdge.",
        max_tokens=1000
    )

def builder(task):
    log_event(f"BUILDER: {task[:60]}")
    return call_model(
        [{"role": "user", "content": task}],
        system_prompt="You are BUILDER, expert Python developer for AuricEdge. Write clean, complete, well-commented code.",
        max_tokens=2000
    )

def hermes(task):
    log_event(f"HERMES: {task[:60]}")
    return call_model(
        [{"role": "user", "content": task}],
        system_prompt="You are HERMES, expert file and system manager. Give clear, safe instructions.",
        max_tokens=1000
    )

def dispatch(agent, task, url=""):
    a = agent.upper().strip()
    if a == "SCRIBE":
        return scribe(task)
    elif a == "SCOUT":
        return scout(task, url)
    elif a == "BUILDER":
        return builder(task)
    elif a == "HERMES":
        return hermes(task)
    else:
        return f"Unknown agent: {agent}"
