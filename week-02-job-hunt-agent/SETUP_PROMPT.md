# Setup prompt for Claude

Start a Claude Code session in an empty folder on your computer. Then copy everything in the box and send it.

```
Set up the Week 02 job hunt agent on this computer and guide me through it. I may be new to coding,
so do as much as you can yourself, use plain words, and give me one step at a time.

Repo: https://github.com/RizkiHaleemdeen/100-useful-agents
Folder: week-02-job-hunt-agent

1. Check that Git and Python 3.10 or newer are installed. If something is missing, tell me how to
   install it and wait.
2. Clone the repo. Read the README.md and the three .py files in the folder above, then tell me in
   3 or 4 sentences what the agent does and what it can access.
3. Create a virtual environment in that folder and install requirements.txt.
4. Copy .env.example to .env and open it for me. I will paste in my own OpenAI API key and save it.
   Never ask me to paste the key into this chat, and never read or print the .env file.
5. Tell me the test uses a small amount of OpenAI credit. When I say yes, run "find", "score" and
   "tailor j01" on the example. Show me the top jobs, one job it skipped and why, and the cost.
6. Ask if I want to use my own CV. If I do, first tell me that my CV text will be sent to OpenAI,
   without my name, email, phone number or links. Then help me put my CV in the "my" folder.
7. Ask me what I'm looking for, one question at a time: the kind of job, my country, remote or not,
   the hours, the lowest pay, and what I never want. Write my answers in my/wishes.txt, in the same
   layout as example/wishes.txt.
8. Run "find --mine". If few jobs fit, suggest better search words, and show me how to save an ad I
   found myself in my/jobs. When I say yes, run "score --mine" and explain my top three.
9. When I pick a job, run "tailor" for it with --mine. Show me what-changed.md and ask me to check
   that every line is true. Then give me the link to apply. Never apply or submit anything for me.

Rules: keep .env and the "my" folder on this computer, and never upload them. Never add anything to
my CV that I haven't told you is true. If a step fails, explain why in plain words, fix it, and carry on.
```
