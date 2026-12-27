#!/usr/bin/env python3
"""Build the profile README's graphics. Standard library only.

The year of GitHub contributions is read as a racing season:
  * every day is a stretch of a circuit, painted by how much happened on it;
  * every calendar month is a round, finishing P1-P10 against the season's own
    monthly average, scoring F1 points (DNF on a month with no contributions);
  * milestones are cups in bronze, silver, gold and platinum;
  * the cup tiers add up to a license class, D to S.

Outputs (repository root):
  hero.svg      the opening splash: intro, the quote, the season's live numbers
  license.svg   the bio, as a driving permit (edit BIO in scenes.py)
  circuit.svg   the year as a race circuit
  season.svg    the championship: twelve rounds, points, podiums
  cabinet.svg   the trophy cabinet and the license class
  parts.svg     the stack, with logos
  projects/*    one card per public repo, live stars, forks and last push
  links/*       logo buttons for the contact links
  README.md     the project grid between its markers is rewritten too
  ch-*.svg      chapter headings
  next.svg      the next-episode teaser

Env:
  GITHUB_TOKEN  optional locally (falls back to scripts/cached_stats.json)
  GH_LOGIN      user to summarise (default: KVLNK12305)
  OUT_DIR       where to write (default: repository root)
"""
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ink import embed_fonts, missing_jp_glyphs  # noqa: E402
import scenes  # noqa: E402

API = "https://api.github.com/graphql"

# Two things are pinned for determinism:
#  * the contribution window, to whole days in IST, so weeks never drift
#    between buckets and the job doesn't commit noise every night;
#  * privacy: PUBLIC on repositories, so a personal token and the workflow
#    token see the same languages and stars.
QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date weekday } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false,
                 privacy: PUBLIC) {
      nodes {
        name
        description
        stargazerCount
        forkCount
        pushedAt
        homepageUrl
        languages(first: 12, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""

MON = ["jan", "feb", "mar", "apr", "may", "jun",
       "jul", "aug", "sep", "oct", "nov", "dec"]


# ---------------------------------------------------------------- data

def window():
    ist = timezone(timedelta(hours=5, minutes=30))
    today = datetime.now(ist).date()
    start = today - timedelta(days=364)
    return (f"{start.isoformat()}T00:00:00+05:30", f"{today.isoformat()}T23:59:59+05:30")


def fetch(login, token):
    since, until = window()
    body = json.dumps({"query": QUERY,
                       "variables": {"login": login,
                                     "from": since, "to": until}}).encode()
    req = urllib.request.Request(
        API, data=body,
        headers={"Authorization": f"bearer {token}",
                 "Content-Type": "application/json",
                 "User-Agent": f"{login}-profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise SystemExit(f"GraphQL errors: {payload['errors']}")
    user = (payload.get("data") or {}).get("user")
    if not user:
        raise SystemExit(f"no such user: {login}")
    return user


def pretty(iso):
    d = date.fromisoformat(iso)
    return f"{MON[d.month - 1]} {d.day}"


def streaks(days):
    """Current and longest runs of days with at least one contribution.

    A zero on the final day doesn't break the current streak — the day isn't
    over yet. Any earlier zero does.
    """
    best = dict(length=0, start=None, end=None)
    run, run_start = 0, None
    for d in days:
        if d["contributionCount"] > 0:
            run += 1
            run_start = run_start or d["date"]
            if run > best["length"]:
                best = dict(length=run, start=run_start, end=d["date"])
        else:
            run, run_start = 0, None

    cur = dict(length=0, start=None, end=None)
    tail = days[:-1] if days and days[-1]["contributionCount"] == 0 else days
    for d in reversed(tail):
        if d["contributionCount"] == 0:
            break
        cur["length"] += 1
        cur["start"] = d["date"]
        cur["end"] = cur["end"] or d["date"]
    return cur, best


def languages(repos):
    by_size, by_repo = {}, {}
    for node in repos:
        edges = (node.get("languages") or {}).get("edges") or []
        for e in edges:
            name = e["node"]["name"]
            by_size[name] = by_size.get(name, 0) + e["size"]
        if edges:                       # primary language of the repo
            top = edges[0]["node"]["name"]
            by_repo[top] = by_repo.get(top, 0) + 1

    def rank(d):
        # sort by value, then name, so equal values never reorder between runs
        return sorted(d.items(), key=lambda kv: (-kv[1], kv[0]))

    return rank(by_size), rank(by_repo)


def summarise(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = [w["contributionDays"] for w in cal["weeks"]]
    days = [d for w in weeks for d in w]
    weekly = [sum(d["contributionCount"] for d in w) for w in weeks]
    cur, best = streaks(days)
    repos = user["repositories"]["nodes"]
    by_size, by_repo = languages(repos)
    return dict(
        total=cal["totalContributions"],
        active=sum(1 for d in days if d["contributionCount"] > 0),
        best_week=max(weekly) if weekly else 0,
        weekly=weekly, weeks=weeks,
        current=cur, longest=best,
        by_size=by_size, by_repo=by_repo,
        stars={n["name"]: n.get("stargazerCount", 0) for n in repos},
        repos=sorted(({
            "name": n["name"],
            "desc": n.get("description") or "",
            "stars": n.get("stargazerCount", 0),
            "forks": n.get("forkCount", 0),
            "pushed": (n.get("pushedAt") or "1970-01-01")[:10],
            "home": n.get("homepageUrl") or "",
            "langs": [e["node"]["name"] for e in n["languages"]["edges"]],
        } for n in repos), key=lambda r: r["name"]))


# ---------------------------------------------------------------- the game

POS_CUTS = [(2.0, 1), (1.5, 2), (1.15, 3), (0.9, 4), (0.7, 5),
            (0.5, 6), (0.35, 7), (0.2, 8), (0.1, 9)]
POINTS = {1: 25, 2: 18, 3: 15, 4: 12, 5: 10, 6: 8, 7: 6, 8: 4, 9: 2, 10: 1}

TIERS = ["bronze", "silver", "gold", "platinum"]
CUPS = [  # name, what it measures, key, thresholds for each tier
    ("ODOMETER", "contributions", "total", (250, 500, 1000, 2000)),
    ("ENDURANCE", "longest streak, days", "longest", (5, 10, 21, 42)),
    ("ATTENDANCE", "active days", "active", (60, 120, 200, 300)),
    ("TOP SPEED", "best single day", "best_day", (10, 20, 35, 60)),
    ("PODIUMS", "season podiums", "podiums", (2, 4, 6, 9)),
    ("POLYGLOT", "languages shipped", "langs", (2, 3, 5, 8)),
]
CLASSES = [("D", 0), ("C", 5), ("B", 9), ("A", 13), ("S", 18)]


def game(s):
    """Everything derived for the racing read of the year."""
    days = [d for w in s["weeks"] for d in w]
    best_day = max(days, key=lambda d: d["contributionCount"], default=None)

    months = {}
    for d in days:
        months.setdefault(d["date"][:7], []).append(d)
    keys = sorted(months)[-12:]
    counts = [sum(d["contributionCount"] for d in months[k]) for k in keys]
    avg = (sum(counts) / len(counts)) if counts else 1.0
    rounds = []
    for k, c in zip(keys, counts):
        if c == 0:
            pos, pts = None, 0
        else:
            r = c / (avg or 1)
            pos = next((p for cut, p in POS_CUTS if r >= cut), 10)
            pts = POINTS[pos]
        fl = bool(best_day) and best_day["date"][:7] == k and best_day["contributionCount"] > 0
        rounds.append(dict(key=k, month=MON[int(k[5:]) - 1], count=c, pos=pos,
                           pts=pts + (1 if fl else 0), fastest=fl))
    podiums = sum(1 for r in rounds if r["pos"] and r["pos"] <= 3)

    values = dict(total=s["total"], longest=s["longest"]["length"], active=s["active"],
                  best_day=best_day["contributionCount"] if best_day else 0,
                  podiums=podiums, langs=len(s["by_size"]))
    cups, score = [], 0
    for name, what, key, cuts in CUPS:
        v = values[key]
        tier = sum(1 for c in cuts if v >= c)          # 0 = none yet
        nxt = cuts[tier] if tier < len(cuts) else None
        prev = cuts[tier - 1] if tier else 0
        cups.append(dict(name=name, what=what, value=v, tier=tier,
                         metal=TIERS[tier - 1] if tier else None,
                         next=nxt, next_metal=TIERS[tier] if nxt else None,
                         progress=1.0 if nxt is None else (v - prev) / (nxt - prev)))
        score += tier
    cls = max((c for c in CLASSES if score >= c[1]), key=lambda c: c[1])
    ci = CLASSES.index(cls)
    nxt_cls = CLASSES[ci + 1] if ci + 1 < len(CLASSES) else None

    return dict(
        days=days, best_day=best_day, rounds=rounds, avg=avg,
        points=sum(r["pts"] for r in rounds),
        wins=sum(1 for r in rounds if r["pos"] == 1), podiums=podiums,
        dnfs=sum(1 for r in rounds if r["pos"] is None),
        cups=cups, score=score, cls=cls[0], next_cls=nxt_cls,
        today=days[-1]["date"] if days else None)


# ---------------------------------------------------------------- main

def write(path, svg):
    svg = embed_fonts(svg)
    old = ""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            old = f.read()
    if old == svg:
        return False
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    return True


START, END = "<!-- projects:start -->", "<!-- projects:end -->"


def update_readme(path, block):
    """Swap the generated project grid between its markers in the README."""
    with open(path, encoding="utf-8") as f:
        old = f.read()
    if START not in old or END not in old:
        return False
    head, rest = old.split(START, 1)
    _, tail = rest.split(END, 1)
    new = f"{head}{START}\n{block}\n{END}{tail}"
    if new == old:
        return False
    with open(path, "w", encoding="utf-8") as f:
        f.write(new)
    return True


def main():
    token = os.environ.get("GITHUB_TOKEN")
    login = os.environ.get("GH_LOGIN", "KVLNK12305")
    out_dir = os.environ.get("OUT_DIR", os.path.dirname(HERE))
    cache_path = os.path.join(HERE, "cached_stats.json")

    missing = missing_jp_glyphs()
    if missing:
        print(f"Warning: run scripts/build_fonts.py; the font lacks {''.join(missing)}")

    s = None
    if token:
        try:
            s = summarise(fetch(login, token))
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(s, f, indent=2)
        except Exception as e:
            print(f"Warning: GraphQL fetch failed ({e}), falling back to cache")
    if not s:
        if not os.path.exists(cache_path):
            sys.exit("GITHUB_TOKEN is not set and no cached stats available")
        with open(cache_path, encoding="utf-8") as f:
            s = json.load(f)
        print(f"Using cached stats for {login}")

    g = game(s)
    files = scenes.everything(s, g)
    changed = [n for n, svg in files.items() if write(os.path.join(out_dir, n), svg)]
    readme = os.path.join(out_dir, "README.md")
    if os.path.exists(readme) and update_readme(readme, scenes.projects_markdown(s)):
        changed.append("README.md")
    print(f"{s['total']} contributions, streak {s['current']['length']} "
          f"(record {s['longest']['length']}), {g['points']} pts, "
          f"{g['podiums']} podiums, class {g['cls']} ({g['score']} pts)")
    print("updated: " + (", ".join(sorted(changed)) if changed else "nothing"))


if __name__ == "__main__":
    main()
