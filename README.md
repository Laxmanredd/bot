# LinkedIn Connection Bot

Automates sending personalized LinkedIn connection requests to HR Managers,
Recruiters, Hiring Managers, and Data professionals (Data Scientist, Data Analyst,
Data Engineer, AI Engineer, ML Engineer, Analytics Manager, etc.)

---

## Quick Start (Windows)

1. Install Python from https://python.org/downloads
   - IMPORTANT: Check "Add Python to PATH" during install

2. Double-click `LAUNCH_WINDOWS.bat`
   - It installs all dependencies automatically
   - Then opens the GUI

3. Fill in your details in the GUI and click "Start Bot"

---

## What the GUI asks for

| Field              | Example                                              |
|--------------------|------------------------------------------------------|
| LinkedIn Email     | yourname@gmail.com                                   |
| LinkedIn Password  | your password                                        |
| Your Name          | Rahul Sharma                                         |
| Your Background    | data professional with 3 years of experience in ML   |
| Company Name       | Google / Microsoft / TCS / any company               |
| Your Target Role   | Data Analyst                                         |
| Max Requests       | 10-20 per run (recommended: 15)                      |

---

## What it does

1. Opens Chrome and logs into your LinkedIn
2. Searches for each target title at the company you entered
3. Generates a personalized 250-char connection message for each person
4. Sends the request with the personalized note
5. Logs every result to `connection_tracker.csv`

## Target titles it searches

HR & Recruiting:
- HR Manager, Recruiter, Hiring Manager, Talent Acquisition, Technical Recruiter, HR Business Partner

Data Domain:
- Data Scientist, Data Analyst, Data Engineer, AI Engineer, Machine Learning Engineer,
  Analytics Manager, Head of Data, VP of Data, Director of Analytics

---

## Safety Tips

- Run once per day, max 15-20 requests
- Don't run it 24/7 — LinkedIn detects unusual activity
- If LinkedIn asks for phone/email verification, complete it manually in the browser
- Space out runs — don't target the same company twice in the same week

---

## Files

| File                  | Purpose                              |
|-----------------------|--------------------------------------|
| `linkedin_bot.py`     | Core automation logic                |
| `gui_launcher.py`     | Desktop GUI (no terminal needed)     |
| `LAUNCH_WINDOWS.bat`  | One-click Windows launcher           |
| `connection_tracker.csv` | Auto-created log of all requests  |

---

## Troubleshooting

**Chrome doesn't open:**
Run in terminal: `pip install selenium webdriver-manager`

**LinkedIn asks for verification:**
Complete it manually in the browser window, then press Enter in the terminal

**"Connect" button not found:**
LinkedIn may have updated its UI. The bot will skip and move to the next person.

**Rate limited by LinkedIn:**
Stop the bot, wait 24 hours, then run again with a lower max_requests (try 10)
