"""Finds real jobs: two free job feeds that need no account, plus ads you paste in yourself.

Jobs come from Himalayas (https://himalayas.app) and Jobicy (https://jobicy.com). Both ask apps to
name them and to keep their own apply links, so every job keeps its source and its link.
"""
import html
import re

import requests

HEADERS = {"User-Agent": "100-useful-agents job hunt agent"}


def plain(text):
    text = re.sub(r"(?i)<li[^>]*>", "\n- ", text or "")
    text = re.sub(r"(?i)<br\s*/?>|</(p|div|h\d|ul|ol)>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return re.sub(r"\s*\n\s*", "\n", re.sub(r"[ \t\xa0]+", " ", text)).strip()


def pay(low, high, currency, period):
    if not (low or high):
        return ""
    amount = " to ".join(f"{int(x):,}" for x in dict.fromkeys([low, high]) if x)
    return f"{amount} {currency or ''} {period or ''}".strip()


def place(allowed, country):
    """Some ads list 50 countries. Yours first, then how many more."""
    if country.lower() in [a.lower() for a in allowed]:
        return f"Remote, {country}" + (f" and {len(allowed) - 1} more" if len(allowed) > 1 else "")
    return "Remote, " + (", ".join(allowed) or "worldwide")


def himalayas(word, places):
    country = places[0] if places else ""
    query = {"q": word, "sort": "relevant"} | ({"country": country} if country else {})
    answer = requests.get("https://himalayas.app/jobs/api/search", params=query, headers=HEADERS, timeout=30)
    answer.raise_for_status()
    for job in answer.json().get("jobs", []):
        yield {
            "title": html.unescape(job["title"]),
            "company": html.unescape(job["companyName"]),
            "place": place(job.get("locationRestrictions") or [], country),
            "pay": pay(job.get("minSalary"), job.get("maxSalary"), job.get("currency"), job.get("salaryPeriod")),
            "text": f"{job.get('employmentType') or ''}\n{plain(job.get('description') or job.get('excerpt'))}",
            "url": job["applicationLink"],
            "source": "Himalayas",
        }


def jobicy(word, places):
    query = {"tag": f'"{word}"', "count": 100}  # in quotes, so it looks for the whole phrase
    answer = requests.get("https://jobicy.com/api/jobs", params=query, headers=HEADERS, timeout=30)
    answer.raise_for_status()
    for job in answer.json().get("jobs", []):
        where = job.get("jobGeo") or "Anywhere"
        if not any(p.lower() in where.lower() for p in ["anywhere", "worldwide", *places]):
            continue  # it is limited to other countries
        kind = job.get("jobType") or []
        yield {
            "title": html.unescape(job["jobTitle"]),
            "company": html.unescape(job["companyName"]),
            "place": f"Remote, {where}",
            "pay": pay(job.get("salaryMin"), job.get("salaryMax"), job.get("salaryCurrency"), job.get("salaryPeriod")),
            "text": f"{', '.join(kind) if isinstance(kind, list) else kind}\n{plain(job.get('jobDescription') or job.get('jobExcerpt'))}",
            "url": job["url"],
            "source": "Jobicy",
        }


def search(words, places, limit):
    """Ask both boards for each search word, then take turns so that no word fills the list."""
    if not words:
        print("No search words in wishes.txt, so I only used the ads you pasted.")
        return []
    lists = []
    for word in words[:5]:
        for board in (himalayas, jobicy):
            try:
                lists.append(list(board(word, places)))
            except (requests.RequestException, ValueError, KeyError) as error:
                print(f"{board.__name__} didn't answer for '{word}': {error}")
    picked, seen = [], set()
    for row in range(max(map(len, lists), default=0)):
        for jobs in lists:
            if row < len(jobs) and len(picked) < limit and jobs[row]["url"] not in seen:
                seen.add(jobs[row]["url"])
                picked.append(jobs[row])
    return picked


def pasted(folder):
    """Ads you saved as text files, from any site. Line 1 is the title, line 2 the company."""
    jobs = []
    for path in sorted(folder.glob("*.txt")) if folder.exists() else []:
        rows = path.read_text(encoding="utf-8-sig").strip().splitlines()
        if len(rows) < 3:
            print(f"{path.name} is too short. Put the title on line 1, the company on line 2 and the ad below.")
            continue
        jobs.append({"title": rows[0], "company": rows[1], "place": "see the ad", "pay": "", "text": "\n".join(rows[2:]), "url": "", "source": path.name})
    return jobs
