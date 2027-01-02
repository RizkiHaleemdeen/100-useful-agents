# Week 02: job hunt agent

This agent finds jobs, scores each one against your CV, and writes a tailored CV and cover letter for the ones you pick. You read them and press Submit yourself. Try it on a made-up person and 24 made-up jobs first, then use your own CV.

## Set it up with Claude

You need Claude Code, which comes with paid Claude plans. Start a session in an empty folder on your computer and paste the prompt in [SETUP_PROMPT.md](SETUP_PROMPT.md).

## Set it up yourself

You need Python 3.10 or newer and an OpenAI API key.

1. Open a terminal in this folder.
2. Install what it needs:
   - Windows: `python -m venv .venv`, then `.venv\Scripts\activate`, then `pip install -r requirements.txt`
     (if PowerShell blocks `activate`, type `cmd`, press Enter and try again)
   - Mac or Linux: `python3 -m venv .venv`, then `source .venv/bin/activate`, then `pip install -r requirements.txt`
3. Copy `.env.example`, name the copy `.env`, and paste your OpenAI key into it.
4. Run it on the example:

```
python job_agent.py find
python job_agent.py score
python job_agent.py tailor j01
```

The results are in the `output` folder. Open `shortlist.md` to see why each job got its score.

## Use your own CV

1. Put your CV in the `my` folder and name it `cv.docx`, `cv.pdf` or `cv.txt`. Your name must be the first line.
2. Copy `example/wishes.txt` into `my` and change it: what to search for, your country and any regions you can work from (such as Asia), the hours, the lowest pay, and what you never want.
3. If you found an ad yourself, for example on LinkedIn, save it as a text file in `my/jobs`. Put the job title on line 1, the company on line 2, and the ad below.
4. Run the same commands with `--mine` at the end:

```
python job_agent.py find --mine
python job_agent.py score --mine
python job_agent.py tailor ID --mine
```

`find` looks for remote jobs on [Himalayas](https://himalayas.app) and [Jobicy](https://jobicy.com), which are free and need no account. For local jobs, paste the ads in yourself.

## How the score works

The model lists what the ad asks for and points to the line in your CV that shows it. The code then does the maths:

- A must-have counts 3 points and a nice-to-have counts 1.
- "Yes" gets all the points, "partly" gets half and "no" gets none.
- If the model can't point to a CV line, it gets none.

From 75 it says apply, from 50 maybe, and below that skip. A job that breaks one of your wishes is skipped whatever its score. An ad that asks for money or bank details is marked "careful".

## Good to know

- It has no way to apply for a job. You do that.
- Before a reworded line goes into your CV, the code looks for numbers and names that weren't in that line. If it finds one, it keeps your old line. It can't catch everything, so read `what-changed.md` every time.
- Your CV text goes to OpenAI. Your name (line 1) and any line with your email, phone number or a link are left out and added back on your computer.
- Never share or upload `.env` or the `my` folder.
- Each run prints its cost and stops at about 5 cents. Change this with `JOB_BUDGET` in `.env`.

## Files

| File | What it is |
| --- | --- |
| `job_agent.py` | The agent: find, score, tailor |
| `job_boards.py` | Finds real jobs and reads ads you paste in |
| `cv_files.py` | Reads your CV and writes the Word files |
| `example` | The made-up person, 24 jobs and the answers we expect |
| `my` | Your own CV, wishes and ads |
| `setup-guide.pdf` | The full step by step guide, with pictures |
