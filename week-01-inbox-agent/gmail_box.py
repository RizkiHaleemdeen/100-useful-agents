"""Connects the inbox agent to Gmail. It can read, label, draft and send. It has no delete function."""
import base64
import html
import re
from email.message import EmailMessage
from email.utils import parseaddr
from pathlib import Path

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

HERE = Path(__file__).parent
SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]
LABEL_NAMES = {
    "urgent": "Agent/Urgent",
    "needs_reply": "Agent/Needs reply",
    "fyi": "Agent/Good to know",
    "junk": "Agent/Junk",
    "not_sure": "Agent/Not sure",
}
MAX_CHARS = 4000  # long emails are cut, to keep the cost down


def connect(ask=True):
    token = HERE / "token.json"
    creds = Credentials.from_authorized_user_file(str(token), SCOPES) if token.exists() else None
    if creds and not creds.valid and creds.refresh_token:
        try:
            creds.refresh(Request())
        except RefreshError:  # sign-in expires after 7 days while the Google app is in testing
            creds = None
    if not creds or not creds.valid:
        if not ask:  # a scheduled run can't sign in for you
            raise SystemExit("Google needs you to sign in again. Run this once: python inbox_agent.py sort --gmail")
        flow = InstalledAppFlow.from_client_secrets_file(str(HERE / "credentials.json"), SCOPES)
        creds = flow.run_local_server(port=0)
    token.write_text(creds.to_json(), encoding="utf-8")
    return build("gmail", "v1", credentials=creds)


def _decode(data):
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4)).decode("utf-8", errors="replace")


def _find(part, kind):
    data = part.get("body", {}).get("data")
    if part.get("mimeType") == kind and data and not part.get("filename"):
        return _decode(data)
    for child in part.get("parts", []):
        text = _find(child, kind)
        if text:
            return text
    return ""


def _body(payload):
    text = _find(payload, "text/plain")
    if not text.strip():
        page = re.sub(r"(?is)<(style|script).*?</\1>", " ", _find(payload, "text/html"))
        text = html.unescape(re.sub(r"<[^>]+>", " ", page))
    return re.sub(r"[ \t]+", " ", text).strip()[:MAX_CHARS]


def read_unread(service, limit=20, recent=False):
    """The newest unread inbox emails that the agent has not labelled yet. recent: last 2 days only."""
    skip = " ".join(f'-label:"{name}"' for name in LABEL_NAMES.values())
    found = service.users().messages().list(userId="me", q=f"in:inbox is:unread {skip}{' newer_than:2d' if recent else ''}", maxResults=limit).execute()
    emails = {}
    for item in found.get("messages", []):
        message = service.users().messages().get(userId="me", id=item["id"], format="full").execute()
        headers = {h["name"].lower(): h["value"] for h in message["payload"].get("headers", [])}
        emails[item["id"]] = {
            "id": item["id"],
            "from": headers.get("from", ""),
            "subject": headers.get("subject", "(no subject)"),
            "date": headers.get("date", ""),
            "body": _body(message["payload"]) or message.get("snippet", ""),
            "thread": message["threadId"],
            "message_id": headers.get("message-id", ""),
        }
    return emails


def add_labels(service, labels):
    """Put the agent's label on each email. Nothing is moved, archived or marked as read."""
    existing = {x["name"]: x["id"] for x in service.users().labels().list(userId="me").execute().get("labels", [])}
    for email_id, answer in labels.items():
        if answer.get("failed"):
            continue
        name = LABEL_NAMES[answer["label"]]
        if name not in existing:
            existing[name] = service.users().labels().create(userId="me", body={"name": name}).execute()["id"]
        service.users().messages().modify(userId="me", id=email_id, body={"addLabelIds": [existing[name]]}).execute()


def _reply(email, body):
    # The address comes from the email itself, never from the model.
    message = EmailMessage()
    message["To"] = parseaddr(email["from"])[1]
    subject = " ".join(email["subject"].split())
    message["Subject"] = subject if subject.lower().startswith("re:") else f"Re: {subject}"
    if email["message_id"]:
        message["In-Reply-To"] = message["References"] = email["message_id"].strip()
    message.set_content(body)
    return {"raw": base64.urlsafe_b64encode(message.as_bytes()).decode(), "threadId": email["thread"]}


def create_draft(service, email, body):
    service.users().drafts().create(userId="me", body={"message": _reply(email, body)}).execute()


def send(service, email, body):
    service.users().messages().send(userId="me", body=_reply(email, body)).execute()
