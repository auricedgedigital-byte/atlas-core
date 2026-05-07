"""
Atlas Autonomous Tools
Gives Atlas the ability to:
- Search the web
- Read any webpage
- Control the browser
- Type, click, scroll on screen
- Read and write files
- Run shell commands
"""

import os, time, subprocess, requests, pyautogui
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

pyautogui.FAILSAFE = True  # Move mouse to top-left corner to emergency stop
pyautogui.PAUSE = 0.5

# ── WEB SEARCH ───────────────────────────────────────────────────────────────

def web_search(query, num_results=5):
    """Search using multiple methods with fallback."""
    print(f"  [SCOUT searching: {query}]")
    
    # Method 1: DuckDuckGo API (no scraping)
    try:
        r = requests.get(
            "https://api.duckduckgo.com/",
            params={"q": query, "format": "json", "no_html": 1},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=10
        )
        data = r.json()
        results = []
        
        # Main answer
        if data.get("AbstractText"):
            results.append({
                "title": data.get("Heading", ""),
                "snippet": data["AbstractText"][:300],
                "url": data.get("AbstractURL", "")
            })
        
        # Related topics
        for topic in data.get("RelatedTopics", [])[:num_results]:
            if "Text" in topic:
                results.append({
                    "title": topic.get("Text", "")[:80],
                    "snippet": topic.get("Text", "")[:200],
                    "url": topic.get("FirstURL", "")
                })
        
        if results:
            print(f"  [SCOUT found {len(results)} results via DDG API]")
            return results
    except Exception as e:
        print(f"  [DDG API failed: {e}]")
    
    # Method 2: Bing scrape fallback
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        r = requests.get(
            f"https://www.bing.com/search?q={requests.utils.quote(query)}",
            headers=headers, timeout=15
        )
        soup = BeautifulSoup(r.text, "html.parser")
        results = []
        for item in soup.select("li.b_algo")[:num_results]:
            title = item.select_one("h2")
            snippet = item.select_one(".b_caption p")
            link = item.select_one("a")
            if title:
                results.append({
                    "title": title.get_text(strip=True),
                    "snippet": snippet.get_text(strip=True) if snippet else "",
                    "url": link["href"] if link else ""
                })
        print(f"  [SCOUT found {len(results)} results via Bing]")
        return results
    except Exception as e:
        print(f"  [Bing failed: {e}]")
    
    return [{"title": "Search unavailable", "snippet": "Try again", "url": ""}]

def read_page(url):
    """Read and extract clean text from any webpage."""
    print(f"  [SCOUT reading: {url}]")
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(r.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text(separator="\n", strip=True)
        # Clean up blank lines
        lines = [l for l in text.splitlines() if l.strip()]
        return "\n".join(lines[:200])  # First 200 lines
    except Exception as e:
        return f"Could not read page: {e}"

# ── BROWSER CONTROL (Selenium) ────────────────────────────────────────────────

_driver = None

def get_browser(headless=False):
    """Open Chrome browser. headless=True runs invisibly."""
    global _driver
    if _driver:
        return _driver
    print("  [BROWSER opening Chrome...]")
    options = Options()
    if headless:
        options.add_argument("--headless")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    _driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    return _driver

def browser_go(url):
    """Navigate browser to a URL."""
    driver = get_browser()
    print(f"  [BROWSER going to: {url}]")
    driver.get(url)
    time.sleep(2)
    return f"Navigated to {url}. Page title: {driver.title}"

def browser_click(selector=None, text=None):
    """Click an element by CSS selector or visible text."""
    driver = get_browser()
    try:
        if text:
            el = driver.find_element(By.XPATH, f"//*[contains(text(), '{text}')]")
        else:
            el = driver.find_element(By.CSS_SELECTOR, selector)
        el.click()
        print(f"  [BROWSER clicked: {text or selector}]")
        time.sleep(1)
        return f"Clicked: {text or selector}"
    except Exception as e:
        return f"Click failed: {e}"

def browser_type(selector, text):
    """Type text into a field."""
    driver = get_browser()
    try:
        el = driver.find_element(By.CSS_SELECTOR, selector)
        el.clear()
        el.send_keys(text)
        print(f"  [BROWSER typed into: {selector}]")
        time.sleep(0.5)
        return f"Typed into {selector}"
    except Exception as e:
        return f"Type failed: {e}"

def browser_scroll(direction="down", amount=3):
    """Scroll the page up or down."""
    driver = get_browser()
    pixels = 500 * amount
    if direction == "down":
        driver.execute_script(f"window.scrollBy(0, {pixels})")
    else:
        driver.execute_script(f"window.scrollBy(0, -{pixels})")
    print(f"  [BROWSER scrolled {direction}]")
    return f"Scrolled {direction}"

def browser_read():
    """Read the current page content."""
    driver = get_browser()
    soup = BeautifulSoup(driver.page_source, "html.parser")
    for tag in soup(["script", "style", "nav"]):
        tag.decompose()
    text = soup.get_text(separator="\n", strip=True)
    lines = [l for l in text.splitlines() if l.strip()]
    return "\n".join(lines[:100])

def browser_screenshot(filename="screenshot.png"):
    """Take a screenshot of the current browser state."""
    driver = get_browser()
    path = f"C:\\Atlas\\logs\\{filename}"
    driver.save_screenshot(path)
    print(f"  [BROWSER screenshot saved: {path}]")
    return path

def browser_close():
    """Close the browser."""
    global _driver
    if _driver:
        _driver.quit()
        _driver = None
    return "Browser closed."

# ── COMPUTER CONTROL (PyAutoGUI) ──────────────────────────────────────────────

def mouse_move(x, y):
    """Move mouse to screen coordinates."""
    pyautogui.moveTo(x, y, duration=0.5)
    return f"Mouse moved to ({x}, {y})"

def mouse_click(x=None, y=None):
    """Click at coordinates or at current position."""
    if x and y:
        pyautogui.click(x, y)
    else:
        pyautogui.click()
    return f"Clicked at ({x}, {y})"

def keyboard_type(text, interval=0.05):
    """Type text using the keyboard."""
    pyautogui.typewrite(text, interval=interval)
    return f"Typed: {text[:50]}..."

def keyboard_press(key):
    """Press a special key (enter, tab, escape, ctrl+c, etc)."""
    pyautogui.hotkey(*key.split("+")) if "+" in key else pyautogui.press(key)
    return f"Pressed: {key}"

def screen_scroll(direction="down", clicks=5):
    """Scroll the screen up or down."""
    amount = -clicks if direction == "down" else clicks
    pyautogui.scroll(amount)
    return f"Scrolled {direction}"

def open_app(app_name):
    """Open an application by name."""
    subprocess.Popen(["start", app_name], shell=True)
    time.sleep(2)
    return f"Opened: {app_name}"

# ── FILE TOOLS ────────────────────────────────────────────────────────────────

def read_file(path):
    """Read a file and return its contents."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Could not read {path}: {e}"

def write_file(path, content):
    """Write content to a file."""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True) if os.path.dirname(path) else None
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Written to {path}"
    except Exception as e:
        return f"Could not write {path}: {e}"

def run_command(cmd):
    """Run a shell command and return output."""
    print(f"  [SHELL: {cmd}]")
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True,
            text=True, timeout=30
        )
        return result.stdout or result.stderr
    except Exception as e:
        return f"Command failed: {e}"