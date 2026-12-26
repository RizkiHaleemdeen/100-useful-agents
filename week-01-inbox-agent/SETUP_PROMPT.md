# Setup prompt for Claude

Start a Claude Code session in an empty folder on your computer. Then copy everything in the box and send it.

```
Set up the Week 01 inbox agent on this computer and guide me through it. I may be new to coding,
so do as much as you can yourself, use plain words, and give me one step at a time.

Repo: https://github.com/RizkiHaleemdeen/100-useful-agents
Folder: week-01-inbox-agent

1. Check that Git and Python 3.10.7 or newer are installed. If something is missing, tell me how
   to install it and wait.
2. Clone the repo. Read the README.md, inbox_agent.py and gmail_box.py in the folder above, then
   tell me in 3 or 4 sentences what the agent does and what it can access.
3. Create a virtual environment in that folder and install requirements.txt.
4. Copy .env.example to .env and open it for me. I will paste in my own OpenAI API key and save it.
   Never ask me to paste the key into this chat, and never read or print the .env file.
5. Tell me the test uses a small amount of OpenAI credit. When I say yes, run "sort" and then
   "reply" on the 50 test emails. Show me the score, the cost and two sample replies.
6. Give me the exact command for "send e22" to run in my own terminal, so that I see the approval
   question. Never answer that question for me.
7. Ask if I want to connect my own Gmail. If I do, first tell me that my email text will be sent to
   OpenAI. Then walk me through the Google steps in the README, one screen at a time. I will do the
   sign-in myself. Remind me to put my own name and job after INBOX_OWNER= in .env before we go on.
8. After that, run "sort --gmail" and "reply --gmail" only when I say yes. Never run "send" yourself.
   Tell me I can open the drafts in Gmail, edit them and send them from there. Or I can use "send" in
   my own terminal, which writes a fresh reply and asks for my yes.
9. Ask me when the sorting should happen: for every new email, every hour, once a day at a time I
   pick, or only when I run it. Tell me it runs only while this computer is on, saves drafts but
   never sends, and needs me to sign in to Google again every 7 days. Then set up my choice with
   schedule_agent.py, check that output-gmail/last-run.txt appears, and show me how to stop it.

Rules: keep .env, credentials.json and token.json on this computer, and never upload them. Don't
change the safety rules in the code. If a step fails, explain why in plain words, fix it, and carry on.
```
