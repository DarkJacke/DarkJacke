#!/usr/bin/env python3
"""Render a lightweight, animated SVG from the public GitHub contribution calendar."""
import argparse
import calendar
import datetime as dt
import json
import os
from pathlib import Path
import urllib.request
from xml.sax.saxutils import escape

COLORS = ["#201d29", "#59417d", "#7954b1", "#b58ee8", "#e5d1ff"]
QUERY = """query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}"""
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
          "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def get_calendar(login):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN to retrieve the public contribution calendar.")
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "Darkjack-profile-activity"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise SystemExit("GitHub did not return a contribution calendar.")
    source = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [{"date": day["date"], "count": day["contributionCount"],
             "level": LEVELS[day["contributionLevel"]]}
            for week in source["weeks"] for day in week["contributionDays"]]
    return {"days": days, "total": source["totalContributions"]}


def render(data):
    days = sorted(data["days"], key=lambda day: day["date"])
    if not days:
        raise ValueError("Activity calendar is empty")
    start = dt.date.fromisoformat(days[0]["date"])
    end = dt.date.fromisoformat(days[-1]["date"])
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)
    cols = (end - start).days // 7 + 1
    if cols > 54 or cols < 1:
        raise ValueError("Unexpected contribution calendar size")
    width = 900
    x0, y0, pitch, cell = 43, 67, 15, 11
    if cols > 53:
        pitch = 14.8
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 202" width="{width}" height="202" role="img" aria-labelledby="title">',
             f'<title id="title">GitHub contribution calendar, {int(data["total"])} contributions</title>',
             '<defs><clipPath id="grid"><rect x="42" y="66" width="815" height="104" rx="3"/></clipPath><linearGradient id="sweep"><stop stop-color="#9a67ca" stop-opacity="0"/><stop offset=".85" stop-color="#c79af5" stop-opacity=".14"/><stop offset="1" stop-color="#e0c0ff" stop-opacity=".6"/></linearGradient></defs>',
             '<rect x=".5" y=".5" width="899" height="201" rx="10" fill="#100f15" stroke="#40354e"/>',
             '<path d="M1 1H230L209 16H1Z" fill="#24182f"/><path d="M899 201H728L749 188H899Z" fill="#24182f"/>',
             '<path d="M18 10V10H64M882 192H836" stroke="#a51d35" stroke-width="2"/>',
             '<g font-family="system-ui, -apple-system, sans-serif">',
             '<text x="42" y="36" font-size="18" font-weight="700" fill="#efebf4">Contribution calendar</text>',
             f'<text x="856" y="36" text-anchor="end" font-size="15" fill="#cbb3ea">{int(data["total"])} contributions</text>',
             '<g fill="#a49bab" font-size="10">']
    seen_months = set()
    for day in days:
        date = dt.date.fromisoformat(day["date"])
        month = (date.year, date.month)
        col = (date - start).days // 7
        if month not in seen_months and (not seen_months or date.day < 8):
            seen_months.add(month)
            if col < cols - 1:
                parts.append(f'<text x="{x0 + col * pitch:.1f}" y="59">{calendar.month_abbr[date.month]}</text>')
    parts.append('</g>')
    for day in days:
        date = dt.date.fromisoformat(day["date"])
        offset = (date - start).days
        col, row = divmod(offset, 7)
        level = max(0, min(4, int(day["level"])))
        count = int(day["count"])
        parts.append(f'<rect x="{x0 + col*pitch:.1f}" y="{y0 + row*pitch:.1f}" width="{cell}" height="{cell}" rx="2" fill="{COLORS[level]}"><title>{escape(date.isoformat())}: {count} contributions</title></rect>')
    parts.extend(['<g clip-path="url(#grid)"><rect x="-40" y="66" width="42" height="104" fill="url(#sweep)" opacity="0"><animate attributeName="x" values="-40;900;900;-40" keyTimes="0;.76;.96;1" dur="8s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.06;.7;.76;1" dur="8s" repeatCount="indefinite"/></rect></g>',
                  f'<text x="43" y="188" font-size="11" fill="#a49bab">{escape(days[0]["date"])} - {escape(days[-1]["date"])}</text>',
                  '<text x="724" y="188" font-size="11" fill="#a49bab">Less</text>'])
    for i, color in enumerate(COLORS):
        parts.append(f'<rect x="{755+i*14}" y="178" width="11" height="11" rx="2" fill="{color}"/>')
    parts.extend(['<text x="827" y="188" font-size="11" fill="#a49bab">More</text>', '</g></svg>'])
    return "\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--login", default="DarkJacke")
    parser.add_argument("--snapshot", type=Path, help="Use an existing calendar snapshot instead of the API")
    parser.add_argument("--output", type=Path, default=Path("assets/activity.svg"))
    args = parser.parse_args()
    data = json.loads(args.snapshot.read_text()) if args.snapshot else get_calendar(args.login)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(data), encoding="utf-8")


if __name__ == "__main__":
    main()
