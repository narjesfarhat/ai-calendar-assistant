# 🤖 AI Calendar Assistant — Setup Guide

A LangChain-powered AI agent that manages your Google Calendar through natural language.

---

## ✅ Features

| Tool | What it does |
|------|-------------|
| `book_event` | Creates a new calendar event with reminders |
| `check_meetings` | Lists meetings on a date or time range |
| `cancel_event` | Deletes an event by ID |
| `generate_daily_report` | Produces a full structured daily summary |

---

## 🔧 Step 1 — Enable Google Calendar API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select an existing one)
3. Navigate to **APIs & Services → Library**
4. Search for **Google Calendar API** → Enable it
5. Go to **APIs & Services → Credentials**
6. Click **+ Create Credentials → OAuth Client ID**
7. Application type: **Desktop app**
8. Download the JSON → rename it to **`credentials.json`**
9. Place `credentials.json` in the same folder as `calendar_agent.py`

---

## 🔧 Step 2 — Configure OAuth Consent Screen

1. Go to **APIs & Services → OAuth Consent Screen**
2. User type: **External** (for personal use) → Create
3. Fill in App name, support email
4. Under **Scopes**, add: `https://www.googleapis.com/auth/calendar`
5. Under **Test users**, add your Gmail address
6. Save

---

## 🔧 Step 3 — Set Your API Key

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

Or create a `.env` file:
```
ANTHROPIC_API_KEY=sk-ant-...
```

---

## 🔧 Step 4 — Install & Run

```bash
# Install dependencies
pip install -r requirements.txt

# Run the agent
python calendar_agent.py
```

On first run, a browser window opens → sign in with your Google account → grant calendar access.  
A `token.pickle` file is saved so you won't need to log in again.

---

## 💬 Example Conversations

```
You: Book a meeting called "Sprint Review" tomorrow at 2pm for 1 hour

You: Do I have any meetings on Friday afternoon?

You: Show me my schedule for 2025-05-15

You: Cancel the 3pm meeting today
  → Agent will first check_meetings to find the ID, then cancel it

You: Generate a daily report for 2025-05-10
```

---

## 🗂️ Project Structure

```
calendar_agent/
├── calendar_agent.py   ← Main agent + all tools
├── requirements.txt
├── credentials.json    ← ⚠️ You provide this (from Google Cloud)
├── token.pickle        ← Auto-generated after first login
└── README.md
```

---

## ⚙️ Customization

**Change timezone** — edit this line in `calendar_agent.py`:
```python
"timeZone": "Europe/Amsterdam",   # → "Asia/Riyadh", "America/New_York", etc.
```

**Add attendees when booking:**
```
You: Book a team sync tomorrow at 10am, invite ali@email.com and sara@email.com
```
