"""
LinkedIn Connection Bot v4
- Extracts profile URLs directly from page source (bypasses card selector issues)
- Visits each profile page and sends connection request from there
- Most reliable approach regardless of LinkedIn UI changes
"""

import time, csv, random, os, sys, re
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# ─────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────
LINKEDIN_EMAIL    = "YOUR_EMAIL@gmail.com"
LINKEDIN_PASSWORD = "YOUR_PASSWORD"

YOUR_NAME         = "Laxman Reddy"
YOUR_ROLE         = "Data Science Intern"
YOUR_BACKGROUND   = "final-year CSE student skilled in Python, SQL, ML, NLP, Tableau and LLMs with hands-on project experience"

MAX_REQUESTS  = 15
WAIT_BETWEEN  = (12, 22)
DEBUG_MODE    = True

TARGET_TITLES = [
    "HR Manager", "Recruiter", "Hiring Manager",
    "Talent Acquisition", "Technical Recruiter", "HR Business Partner",
    "Data Scientist", "Data Analyst", "Data Engineer",
    "AI Engineer", "Machine Learning Engineer", "Analytics Manager",
    "Head of Data", "VP of Data", "Director of Analytics",
]

CSV_FILE = "connection_tracker.csv"

# ─────────────────────────────────────────────
#  MESSAGE GENERATOR
# ─────────────────────────────────────────────
def generate_message(person_name, person_title, company):
    first = person_name.split()[0] if person_name else "there"
    t = person_title.lower()
    is_hr   = any(k in t for k in ["hr","recruit","hiring","talent","people"])
    is_data = any(k in t for k in ["data","analyst","scientist","engineer","ai","ml","machine","analytics"])

    if is_hr:
        msgs = [
            f"Hi {first}, I'm a {YOUR_BACKGROUND} exploring internship opportunities at {company}. Would love to connect and be on your radar!",
            f"Hi {first}, I'm a final-year CSE student with ML and NLP projects seeking internships at {company}. Would love to connect!",
            f"Hi {first}, reaching out as a {YOUR_BACKGROUND} interested in {company}. Happy to share my profile for any suitable openings!",
        ]
    elif is_data:
        msgs = [
            f"Hi {first}, your work as {person_title} at {company} is inspiring. I'm a {YOUR_BACKGROUND} — would love to connect and learn!",
            f"Hi {first}, I've built ML and NLP projects and am exploring roles at {company}. Would love to connect as a fellow data enthusiast!",
            f"Hi {first}, your profile at {company} caught my eye. As someone passionate about data science, I'd love to connect!",
        ]
    else:
        msgs = [
            f"Hi {first}, I'm a {YOUR_BACKGROUND} exploring opportunities at {company}. Would love to connect!",
            f"Hi {first}, {company} is on my radar and your profile stood out. Would love to connect as a data fresher!",
        ]
    return random.choice(msgs)[:300]

# ─────────────────────────────────────────────
#  TRACKER
# ─────────────────────────────────────────────
def init_tracker():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(["Name","Title","Company","Date Sent","Message","Status","Notes"])

def log_connection(name, title, company, message, status, notes=""):
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([name, title, company,
                                 datetime.now().strftime("%Y-%m-%d %H:%M"),
                                 message, status, notes])

# keep track of visited profiles so we don't double-send
visited_profiles = set()

# ─────────────────────────────────────────────
#  BROWSER
# ─────────────────────────────────────────────
def setup_browser():
    opts = Options()
    opts.add_argument("--start-maximized")
    opts.add_argument("--disable-notifications")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    opts.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/122.0.0.0 Safari/537.36")
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()), options=opts)
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"
    })
    return driver

def human_delay(short=False):
    time.sleep(random.uniform(2, 4) if short else random.uniform(*WAIT_BETWEEN))

# ─────────────────────────────────────────────
#  LOGIN
# ─────────────────────────────────────────────
def login(driver, log_fn=print):
    log_fn("Logging into LinkedIn...")
    driver.get("https://www.linkedin.com/login")
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.ID, "username"))
    ).send_keys(LINKEDIN_EMAIL)
    driver.find_element(By.ID, "password").send_keys(LINKEDIN_PASSWORD)
    driver.find_element(By.CSS_SELECTOR, "[type=submit]").click()
    time.sleep(5)
    if "checkpoint" in driver.current_url or "challenge" in driver.current_url:
        log_fn("LinkedIn verification required — complete it in the browser then press Enter...")
        input()
    log_fn("Logged in successfully!")

# ─────────────────────────────────────────────
#  EXTRACT PROFILE URLS FROM SEARCH PAGE SOURCE
# ─────────────────────────────────────────────
def extract_profile_urls(driver, log_fn):
    src = driver.page_source
    # Find all /in/ profile URLs
    raw = re.findall(r'href="(https://www\.linkedin\.com/in/[^"?/]+)', src)
    # Also find relative /in/ links
    raw += [f"https://www.linkedin.com/in/{m}"
            for m in re.findall(r'href="/in/([^"?/]+)"', src)]
    # Deduplicate and clean
    urls = []
    seen = set()
    for u in raw:
        u = u.rstrip("/").split("?")[0]
        # skip non-profile pages
        if any(skip in u for skip in ["/jobs", "/company", "/school", "/groups"]):
            continue
        if u not in seen and u not in visited_profiles:
            seen.add(u)
            urls.append(u)
    if log_fn and DEBUG_MODE:
        log_fn(f"   Extracted {len(urls)} unique profile URLs from page")
    return urls

# ─────────────────────────────────────────────
#  GET NAME AND TITLE FROM PROFILE PAGE
# ─────────────────────────────────────────────
def get_profile_info(driver):
    name, title = "there", "Professional"
    try:
        for sel in [
            "h1.text-heading-xlarge",
            "h1[class*='text-heading']",
            "h1",
        ]:
            try:
                el = driver.find_element(By.CSS_SELECTOR, sel)
                txt = el.text.strip()
                if txt and len(txt) > 1:
                    name = txt
                    break
            except: pass
    except: pass

    try:
        for sel in [
            ".text-body-medium.break-words",
            "div[class*='text-body-medium']",
            ".pv-text-details__left-panel .text-body-medium",
        ]:
            try:
                el = driver.find_element(By.CSS_SELECTOR, sel)
                txt = el.text.strip()
                if txt and len(txt) > 1:
                    title = txt.split("\n")[0]
                    break
            except: pass
    except: pass

    return name, title

# ─────────────────────────────────────────────
#  CHECK CONNECTION DEGREE ON PROFILE PAGE
# ─────────────────────────────────────────────
def is_already_connected(driver):
    try:
        src = driver.page_source
        if "1st" in src and "degree connection" in src.lower():
            return True
        # Check for message button (means already connected)
        driver.find_element(By.CSS_SELECTOR, "a[href*='/messaging/']")
        return True
    except:
        return False

# ─────────────────────────────────────────────
#  FIND AND CLICK CONNECT ON PROFILE PAGE
# ─────────────────────────────────────────────
def click_connect_on_profile(driver, log_fn):
    # Strategy 1: Direct Connect button
    for sel in [
        "button[aria-label*='Connect']",
        "button.pvs-profile-actions__action",
    ]:
        try:
            btns = driver.find_elements(By.CSS_SELECTOR, sel)
            for btn in btns:
                if "Connect" in btn.text or "Connect" in (btn.get_attribute("aria-label") or ""):
                    driver.execute_script("arguments[0].scrollIntoView(true);", btn)
                    time.sleep(0.5)
                    driver.execute_script("arguments[0].click();", btn)
                    log_fn("   Found direct Connect button")
                    return True
        except: pass

    # Strategy 2: More actions dropdown → Connect
    try:
        more_btns = driver.find_elements(By.CSS_SELECTOR,
            "button[aria-label*='More actions'], button[id*='more-actions']")
        for mb in more_btns:
            try:
                driver.execute_script("arguments[0].click();", mb)
                time.sleep(1.2)
                # Look for Connect in dropdown items
                items = driver.find_elements(By.CSS_SELECTOR,
                    "div[role='option'], li[role='option'], .artdeco-dropdown__item, span.display-flex")
                for item in items:
                    if item.text.strip() == "Connect":
                        driver.execute_script("arguments[0].click();", item)
                        log_fn("   Found Connect in More actions dropdown")
                        return True
            except: pass
    except: pass

    # Strategy 3: Search page source for any Connect button
    try:
        all_btns = driver.find_elements(By.TAG_NAME, "button")
        for btn in all_btns:
            try:
                label = btn.get_attribute("aria-label") or ""
                text  = btn.text.strip()
                if text == "Connect" or "Connect" in label:
                    driver.execute_script("arguments[0].scrollIntoView(true);", btn)
                    time.sleep(0.4)
                    driver.execute_script("arguments[0].click();", btn)
                    log_fn("   Found Connect button via full scan")
                    return True
            except: pass
    except: pass

    return False

# ─────────────────────────────────────────────
#  SEND WITHOUT NOTE
# ─────────────────────────────────────────────
def send_with_note(driver, message, log_fn):
    # Always send without a note — click "Send without a note" if dialog appears
    try:
        WebDriverWait(driver, 6).until(EC.element_to_be_clickable((
            By.CSS_SELECTOR,
            "[aria-label='Send without a note'], button[aria-label*='Send without']"
        ))).click()
        return "sent_no_note"
    except: pass

    # Some profiles skip the dialog and go straight to "Send invitation"
    for sel in [
        "[aria-label='Send invitation']",
        "button[aria-label*='Send now']",
        "button[aria-label*='Send']",
    ]:
        try:
            btn = driver.find_element(By.CSS_SELECTOR, sel)
            if btn.is_displayed() and btn.is_enabled():
                btn.click()
                return "sent_no_note"
        except: pass

    # Close modal if stuck
    for sel in ["[aria-label='Dismiss']", "button[data-test-modal-close-btn]"]:
        try: driver.find_element(By.CSS_SELECTOR, sel).click(); break
        except: pass

    return "failed"

# ─────────────────────────────────────────────
#  PROCESS ONE PROFILE
# ─────────────────────────────────────────────
def process_profile(driver, url, company, log_fn):
    global visited_profiles
    visited_profiles.add(url)

    driver.get(url)
    time.sleep(random.uniform(3, 5))

    # Scroll a bit to load content
    driver.execute_script("window.scrollTo(0, 400)")
    time.sleep(1)

    name, title = get_profile_info(driver)

    if is_already_connected(driver):
        log_fn(f"   Already connected: {name}")
        return None, name, title

    clicked = click_connect_on_profile(driver, log_fn)
    if not clicked:
        log_fn(f"   No Connect button found on profile: {name}")
        return "no_button", name, title

    time.sleep(1.5)
    result = send_with_note(driver, None, log_fn)
    return result, name, title

# ─────────────────────────────────────────────
#  MAIN SEARCH + CONNECT LOOP
# ─────────────────────────────────────────────
def search_and_connect(driver, company, role, log_fn=print, stop_flag=None):
    sent, results = 0, []
    all_profile_urls = []

    # Phase 1: Collect all profile URLs from search pages
    log_fn("\nPhase 1: Collecting profile URLs from search results...")
    for title in TARGET_TITLES:
        if sent + len(all_profile_urls) >= MAX_REQUESTS * 3:
            break
        if stop_flag and stop_flag(): break

        query   = f"{title} {company}"
        encoded = query.replace(" ", "%20")
        url     = (f"https://www.linkedin.com/search/results/people/"
                   f"?keywords={encoded}&origin=GLOBAL_SEARCH_HEADER")

        log_fn(f"  Searching: {query}")
        driver.get(url)
        time.sleep(random.uniform(4, 6))

        # Scroll to trigger lazy loading
        for y in [300, 700, 1100, 700, 300]:
            driver.execute_script(f"window.scrollTo(0,{y})")
            time.sleep(0.6)

        urls = extract_profile_urls(driver, log_fn)
        new_urls = [u for u in urls if u not in visited_profiles and u not in all_profile_urls]
        all_profile_urls.extend(new_urls)
        log_fn(f"  → {len(new_urls)} new profiles found (total so far: {len(all_profile_urls)})")

        # Short pause between searches
        time.sleep(random.uniform(3, 6))

    log_fn(f"\nPhase 2: Visiting {min(len(all_profile_urls), MAX_REQUESTS * 2)} profiles and sending requests...")

    # Phase 2: Visit each profile and connect
    for url in all_profile_urls:
        if sent >= MAX_REQUESTS: break
        if stop_flag and stop_flag(): break

        try:
            log_fn(f"\n  Visiting: {url}")
            result, name, title = process_profile(driver, url, company, log_fn)

            if result == "sent_no_note":
                sent += 1
                log_fn(f"  ✅ SENT [{sent}/{MAX_REQUESTS}] → {name} ({title})")
                log_connection(name, title, company, "", "Sent")
                results.append({"name": name, "title": title,
                                 "company": company, "status": "Sent"})

            elif result == "no_button":
                log_fn(f"  ⏭  Skipped (no connect btn): {name}")

            elif result is None:
                log_fn(f"  ⏭  Skipped (already connected): {name}")

            human_delay()

        except Exception as e:
            log_fn(f"  Error on {url}: {str(e)[:80]}")
            continue

    return sent, results

# ─────────────────────────────────────────────
#  MAIN RUNNER
# ─────────────────────────────────────────────
def run_bot(company, role, log_fn=print, stop_flag=None):
    init_tracker()
    log_fn(f"Starting bot v4 | Company: {company} | Role: {role} | Max: {MAX_REQUESTS}")
    driver = None
    try:
        driver = setup_browser()
        login(driver, log_fn)
        if stop_flag and stop_flag():
            log_fn("Stopped."); return 0, []
        total, results = search_and_connect(driver, company, role, log_fn, stop_flag)
        log_fn(f"\nDone! Sent {total} connection requests.")
        log_fn(f"Tracker saved to: {os.path.abspath(CSV_FILE)}")
        return total, results
    except Exception as e:
        log_fn(f"Fatal error: {e}"); raise
    finally:
        if driver:
            time.sleep(2); driver.quit()

if __name__ == "__main__":
    co   = sys.argv[1] if len(sys.argv) > 1 else input("Company: ").strip()
    role = sys.argv[2] if len(sys.argv) > 2 else input("Role: ").strip()
    run_bot(co, role)
