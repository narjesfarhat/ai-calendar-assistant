import os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import pickle
import gradio as gr

from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent
from langchain_ollama import ChatOllama

# -----------------------------
# CONFIG
# -----------------------------
TIMEZONE = "Asia/Beirut"
SCOPES = ["https://www.googleapis.com/auth/calendar"]
MODEL_NAME = "qwen2.5:3b"


# -----------------------------
# GOOGLE AUTH
# -----------------------------
def get_calendar_service():
    creds = None
    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.pickle", "wb") as f:
            pickle.dump(creds, f)

    return build("calendar", "v3", credentials=creds)


# -----------------------------
# TOOLS
# -----------------------------
@tool
def check_meetings(date: str):
    """Check meetings on YYYY-MM-DD."""
    try:
        service = get_calendar_service()
        tz = ZoneInfo(TIMEZONE)
        start = datetime.strptime(date + " 00:00", "%Y-%m-%d %H:%M").replace(tzinfo=tz)
        end = datetime.strptime(date + " 23:59", "%Y-%m-%d %H:%M").replace(tzinfo=tz)
        res = (
            service.events()
            .list(
                calendarId="primary",
                timeMin=start.isoformat(),
                timeMax=end.isoformat(),
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        items = res.get("items", [])
        if not items:
            return f"No meetings on {date}."
        out = [f"Meetings on {date}:"]
        for i, e in enumerate(items, 1):
            s = e["start"].get("dateTime", "All day")
            title = e.get("summary", "(No title)")
            out.append(f"{i}. {title} - {s}")
        return "\n".join(out)
    except Exception as e:
        return f"Error: {e}"


@tool
def generate_daily_report(date: str):
    """Generate daily report for YYYY-MM-DD."""
    return check_meetings.invoke({"date": date})


@tool
def book_event(title: str, start_datetime: str, end_datetime: str):
    """Book event using ISO datetimes."""
    try:
        service = get_calendar_service()
        body = {
            "summary": title,
            "start": {"dateTime": start_datetime, "timeZone": TIMEZONE},
            "end": {"dateTime": end_datetime, "timeZone": TIMEZONE},
        }
        ev = service.events().insert(calendarId="primary", body=body).execute()
        return f"Booked: {ev['summary']}"
    except Exception as e:
        return f"Error: {e}"


@tool
def cancel_event(event_id: str):
    """Cancel event by Google Calendar event id."""
    try:
        service = get_calendar_service()
        service.events().delete(calendarId="primary", eventId=event_id).execute()
        return "Event cancelled."
    except Exception as e:
        return f"Error: {e}"


# -----------------------------
# AGENT
# -----------------------------
llm = ChatOllama(model=MODEL_NAME, temperature=0)
agent = create_react_agent(
    llm, [book_event, check_meetings, cancel_event, generate_daily_report]
)

chat_memory = []


def chat_fn(message, history):
    global chat_memory
    try:
        result = agent.invoke(
            {"messages": chat_memory + [HumanMessage(content=message)]}
        )
        reply = result["messages"][-1].content
        chat_memory += [HumanMessage(content=message), HumanMessage(content=reply)]
        chat_memory = chat_memory[-20:]
        return reply
    except Exception as e:
        return f"Error: {e}"


# -----------------------------
# UI
# -----------------------------
with gr.Blocks(title="AI Calendar Assistant") as demo:
    gr.Markdown("# 🗓️ AI Calendar Assistant")
    gr.Markdown("Uses Ollama + Google Calendar")
    chatbot = gr.ChatInterface(fn=chat_fn)

if __name__ == "__main__":
    demo.launch()
