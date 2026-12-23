#!/usr/bin/env python3
"""Draw assets/stats/activity.svg: daily contributions over the last 31 days.

Replaces github-readme-activity-graph.vercel.app, which is offline.
Runs in the "Profile stats" workflow with the built-in GITHUB_TOKEN. Standard library only.
"""
import base64, datetime as dt, json, os, pathlib, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOGIN = os.environ.get("PROFILE_LOGIN", "ShanudhaTirosh")
QUERY = "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"


def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"l": LOGIN}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-stats"})
    res = json.load(urllib.request.urlopen(req, timeout=30))
    if res.get("errors") or not res["data"]["user"]:
        sys.exit(f"GitHub API error: {res}")
    weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]][-31:]


def draw(days):
    font = base64.b64encode((ROOT / "assets/fonts/sora-600.woff2").read_bytes()).decode()
    body = '<text x="600" y="176" text-anchor="middle">Fills in when the Profile stats workflow runs</text>'
    if days:
        L, R, T, B = 66, 1164, 72, 268
        peak = max(n for _, n in days)
        step = next(s for s in (1, 2, 5, 10, 20, 25, 50, 100, 200, 500, 1000) if s * 4 >= peak)
        X = lambda i: L + (R - L) * i / max(1, len(days) - 1)
        Y = lambda n: B - (B - T) * n / (step * 4)
        body = "".join(f'<path d="M{L} {Y(step * k):.1f}H{R}" stroke="#4A4A4A" stroke-dasharray="2 5"/><text x="{L - 14}" y="{Y(step * k) + 5:.1f}" text-anchor="end">{step * k}</text>' for k in range(5))
        body += "".join(f'<text x="{X(i):.0f}" y="298" text-anchor="middle">{dt.date.fromisoformat(d).day}</text>' for i, (d, _) in enumerate(days) if i % 2 == 0)
        line = "M" + "L".join(f"{X(i):.1f} {Y(n):.1f}" for i, (_, n) in enumerate(days))
        body += f'<path class="a" d="{line}V{B}H{L}Z" fill="#FF922B" fill-opacity=".18"/><path class="l" pathLength="1" d="{line}" fill="none" stroke="#FF922B" stroke-width="3" stroke-linejoin="round"/>'
        body += "".join(f'<circle class="a" cx="{X(i):.1f}" cy="{Y(n):.1f}" r="4.5" fill="#F8F9FA"/>' for i, (_, n) in enumerate(days))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 320" width="1200" height="320" role="img" aria-label="Daily contributions over the last 31 days"><title>Contribution Dynamics</title>
<style>@font-face{{font-family:sora;font-weight:600;src:url(data:font/woff2;base64,{font})}}text{{font:600 15px sora,'Segoe UI',Arial,sans-serif;fill:#C8C8C8}}.h{{font-size:24px;fill:#FF922B}}.l{{stroke-dasharray:1;animation:l 2.4s ease-out both}}@keyframes l{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}.a{{animation:a 1s 1.6s both}}@keyframes a{{from{{opacity:0}}}}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect width="1200" height="320" rx="7" fill="#282828"/><text class="h" x="600" y="42" text-anchor="middle">Contribution Dynamics</text>{body}</svg>'''


if __name__ == "__main__":
    out = ROOT / "assets/stats"
    out.mkdir(parents=True, exist_ok=True)
    days = [] if "--placeholder" in sys.argv else json.loads(os.environ["STATS_JSON"]) if os.environ.get("STATS_JSON") else fetch()
    (out / "activity.svg").write_text(draw(days))
    print("activity graph updated")
