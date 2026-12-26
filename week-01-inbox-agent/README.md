# Week 01: inbox agent

This agent labels your email, drafts replies and asks before it sends. Try it on 50 made-up emails first, then connect your own Gmail.

## Set it up with Claude

You need Claude Code, which comes with paid Claude plans. Start a session in an empty folder on your computer and paste the prompt in [SETUP_PROMPT.md](SETUP_PROMPT.md).

## Set it up yourself

You need Python 3.10.7 or newer and an OpenAI API key.

1. Open a terminal in this folder.
2. Install what it needs:
   - Windows: `python -m venv .venv`, then `.venv\Scripts\activate`, then `pip install -r requirements.txt`
     (if PowerShell blocks `activate`, type `cmd`, press Enter and try again)
   - Mac or Linux: `python3 -m venv .venv`, then `source .venv/bin/activate`, then `pip install -r requirements.txt`
3. Copy `.env.example`, name the copy `.env`, and paste your OpenAI key into it.
4. Run it on the test emails:

```
python inbox_agent.py sort
python inbox_agent.py reply
python inbox_agent.py send e22
```

In test mode nothing is emailed. "Sent" replies are only saved in the `output` folder.

## Connect your Gmail

1. Open [Google Cloud](https://console.cloud.google.com/), create a project and enable the **Gmail API**.
2. In **Google Auth platform**, enter an app name and your email, and choose **External** as the audience.
3. Under **Audience**, add your own Gmail address as a test user and save. If you see `Error 403: access_denied` when you sign in, the address is missing from this list.
4. Under **Clients**, create a **Desktop app** client. Download the file, name it `credentials.json` and put it in this folder.
5. Put your own name and job in `.env`, after `INBOX_OWNER=`. If you skip this, your drafts are signed as Sam, the example person.
6. Run the same commands with `--gmail` at the end. For example, `python inbox_agent.py sort --gmail` labels your newest 20 unread emails.

`reply --gmail` saves drafts in Gmail. You can open them there, edit them and send them from Gmail itself. `send ID --gmail` doesn't use that draft: it writes a fresh reply, shows it to you, and sends it only if you type `yes`. Delete the old draft afterwards.

## Let it run by itself

Choose when it should sort your Gmail. It sorts new email and saves drafts. It never sends.

```
python schedule_agent.py new
python schedule_agent.py hour
python schedule_agent.py day 08:00
python schedule_agent.py off
```

`new` checks for new email every 5 minutes, and `off` stops it. It uses your computer's own scheduler, so it runs only while the computer is on and awake. It looks at unread email from the last 2 days and stops at about 10 cents a day (change this with `INBOX_DAILY_BUDGET` in `.env`). To see what it did, open `output-gmail/auto-log.txt`.

Google signs you out every 7 days while your app is in testing. When that happens, run `python inbox_agent.py sort --gmail` once and sign in. On a Mac, keep the folder out of Desktop, Documents and Downloads, or macOS may block it.

## Good to know

- It has no delete function, and it sends only after you type `yes`.
- The text of your emails goes to OpenAI so the model can read it. Don't use it on a work inbox without permission.
- Never share or upload `.env`, `credentials.json` or `token.json`.
- Each run prints its cost and stops at about 5 cents. Change this with `INBOX_BUDGET` in `.env`.
- Google asks you to sign in again every 7 days while your Google app is in testing.

## Files

| File | What it is |
| --- | --- |
| `inbox_agent.py` | The agent: sort, reply, send |
| `gmail_box.py` | The Gmail connection |
| `schedule_agent.py` | Chooses when it runs by itself |
| `setup-guide.pdf` | The full step by step guide, with pictures |
| `emails.json` | 50 made-up emails, including one trap |
| `answers.json` | The label we expect for each one |
