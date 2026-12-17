"""Fetches a user's GitHub activity from the GraphQL API and computes the numbers shown in the stats card.

Token: GH_TOKEN / GITHUB_TOKEN, or the local `gh auth token`. Private repositories are only seen
with a token that can read them (classic PAT with read:user + repo).
"""
import collections
import datetime as dt
import json
import os
import subprocess
import urllib.request


QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    createdAt
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100, after: $cursor) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        isPrivate createdAt
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
    pullRequests { totalCount }
    merged: pullRequests(states: MERGED) { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount weekday } } }
    }
  }
}"""


def token():
    t = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if t:
        return t
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()


def gql(tok, variables):
    req = urllib.request.Request("https://api.github.com/graphql", method="POST",
                                 data=json.dumps({"query": QUERY, "variables": variables}).encode(),
                                 headers={"Authorization": f"bearer {tok}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def fetch(login):
    tok = token()
    user, nodes, cursor = None, [], None
    while True:
        page = gql(tok, {"login": login, "cursor": cursor})
        user = user or page
        nodes += page["repositories"]["nodes"]
        info = page["repositories"]["pageInfo"]
        if not info["hasNextPage"]:
            break
        cursor = info["endCursor"]
    user["repositories"]["nodes"] = nodes
    return user


def compute(user):
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    repos = user["repositories"]["nodes"]
    today = dt.date.fromisoformat(days[-1]["date"])
    year_ago = today - dt.timedelta(days=365)

    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    cur, i = 0, len(days) - 1
    if not days[i]["contributionCount"]:
        i -= 1  # today may simply not have started yet
    while i >= 0 and days[i]["contributionCount"]:
        cur, i = cur + 1, i - 1

    weekday = collections.Counter()
    for d in days:
        weekday[d["weekday"]] += d["contributionCount"]
    top_day = max(days, key=lambda d: d["contributionCount"])

    months = collections.OrderedDict()
    m = today.replace(day=1)
    keys = []
    for _ in range(12):
        keys.append(m.strftime("%Y-%m"))
        m = (m - dt.timedelta(days=1)).replace(day=1)
    for key in reversed(keys):
        months[key] = 0
    for d in days:
        if d["date"][:7] in months:
            months[d["date"][:7]] += d["contributionCount"]

    langs, colors = collections.Counter(), {}
    for r in repos:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] += e["size"]
            colors[e["node"]["name"]] = e["node"]["color"] or "#8B949E"

    return {
        "today": today, "since": user["createdAt"][:4],
        "contributions": cal["totalContributions"], "commits": cc["totalCommitContributions"],
        "prs": user["pullRequests"]["totalCount"], "merged": user["merged"]["totalCount"],
        "repos": user["repositories"]["totalCount"], "private": sum(r["isPrivate"] for r in repos),
        "new_repos": sum(dt.date.fromisoformat(r["createdAt"][:10]) > year_ago for r in repos),
        "cur": cur, "best": best, "active": sum(1 for d in days if d["contributionCount"]), "span": len(days),
        "top_day": top_day, "weekday": weekday, "months": months, "langs": langs, "colors": colors, "days": days,
        "weeks": cal["weeks"],
    }


def monthly_commits(login, today):
    """Commit contributions for each of the last 12 calendar months (one aliased GraphQL query)."""
    starts = []
    m = today.replace(day=1)
    for _ in range(12):
        starts.append(m)
        m = (m - dt.timedelta(days=1)).replace(day=1)
    starts.reverse()
    parts = []
    for i, st in enumerate(starts):
        end = (st + dt.timedelta(days=32)).replace(day=1)
        parts.append(f'm{i}: contributionsCollection(from: "{st.isoformat()}T00:00:00Z", to: "{end.isoformat()}T00:00:00Z") '
                     "{ totalCommitContributions }")
    q = f'query {{ user(login: "{login}") {{ {" ".join(parts)} }} }}'
    req = urllib.request.Request("https://api.github.com/graphql", method="POST", data=json.dumps({"query": q}).encode(),
                                 headers={"Authorization": f"bearer {token()}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        u = json.load(r)["data"]["user"]
    return [u[f"m{i}"]["totalCommitContributions"] for i in range(12)]
