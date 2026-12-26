"""Choose when the agent sorts your Gmail by itself. It sorts and saves drafts. It never sends.

    python schedule_agent.py new          every new email (it checks every 5 minutes)
    python schedule_agent.py hour         every hour
    python schedule_agent.py day 08:00    once a day, at a time you choose
    python schedule_agent.py off          stop

It uses your computer's own scheduler, so it only runs while the computer is on and awake.
Run "sort --gmail" once before this, so you are signed in to Google.
"""
import plistlib
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = "Inbox agent"
MARK = "# inbox-agent"
PLIST = Path.home() / "Library/LaunchAgents/com.buildtheagent.inbox.plist"


def windows(when, hour, minute):
    if when == "off":
        script = f"Unregister-ScheduledTask -TaskName '{NAME}' -Confirm:$false"
    else:
        quote = lambda path: str(path).replace("'", "''")
        # pythonw is Python without a window, so nothing pops up on your screen.
        python = quote(Path(sys.executable).with_name("pythonw.exe"))
        every = {"new": "-Minutes 5", "hour": "-Hours 1"}.get(when)
        trigger = (
            f"-Once -At (Get-Date) -RepetitionInterval (New-TimeSpan {every})"
            if every
            else f"-Daily -At '{hour:02}:{minute:02}'"
        )
        script = (
            f"$a = New-ScheduledTaskAction -Execute '{python}' -Argument 'inbox_agent.py auto --gmail' "
            f"-WorkingDirectory '{quote(HERE)}'; "
            f"$t = New-ScheduledTaskTrigger {trigger}; "
            "$s = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries "
            "-StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 10); "
            f"Register-ScheduledTask -TaskName '{NAME}' -Action $a -Trigger $t -Settings $s -Force | Out-Null"
        )
    subprocess.run(["powershell", "-NoProfile", "-Command", "$ErrorActionPreference = 'Stop'; " + script], check=True)


def mac(when, hour, minute):
    subprocess.run(["launchctl", "unload", str(PLIST)], capture_output=True)
    PLIST.unlink(missing_ok=True)
    if when == "off":
        return
    job = {
        "Label": PLIST.stem,
        "ProgramArguments": [sys.executable, str(HERE / "inbox_agent.py"), "auto", "--gmail"],
        "WorkingDirectory": str(HERE),
    }
    if when == "day":
        job["StartCalendarInterval"] = {"Hour": hour, "Minute": minute}
    else:
        job["StartInterval"] = 300 if when == "new" else 3600
        job["RunAtLoad"] = True
    PLIST.parent.mkdir(parents=True, exist_ok=True)
    PLIST.write_bytes(plistlib.dumps(job))
    subprocess.run(["launchctl", "load", str(PLIST)], check=True)


def linux(when, hour, minute):
    now = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
    lines = [line for line in now.splitlines() if not line.endswith(MARK)]  # your other jobs stay
    if when != "off":
        times = {"new": "*/5 * * * *", "hour": "0 * * * *", "day": f"{minute} {hour} * * *"}[when]
        lines.append(f'{times} cd "{HERE}" && "{sys.executable}" inbox_agent.py auto --gmail >/dev/null 2>&1 {MARK}')
    subprocess.run(["crontab", "-"], input="\n".join(lines) + "\n", text=True, check=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    when = args[0] if args else ""
    clock = re.fullmatch(r"([01]?\d|2[0-3]):([0-5]\d)", args[1]) if len(args) == 2 else None
    if not ((when in ("new", "hour", "off") and len(args) == 1) or (when == "day" and clock)):
        sys.exit(__doc__)
    if when != "off" and not (HERE / "token.json").exists():
        sys.exit("Sign in to Google first. Run this once: python inbox_agent.py sort --gmail")
    hour, minute = (int(clock[1]), int(clock[2])) if clock else (0, 0)
    {"win32": windows, "darwin": mac}.get(sys.platform, linux)(when, hour, minute)
    if when == "off":
        print("Stopped. The agent now runs only when you start it.")
    else:
        text = {"new": "for every new email (checked every 5 minutes)", "hour": "every hour", "day": f"every day at {hour:02}:{minute:02}"}
        print(f"Done. The agent sorts your Gmail {text[when]} while this computer is on. It never sends.")
        print("To see what it did, open output-gmail/auto-log.txt. To stop it: python schedule_agent.py off")
