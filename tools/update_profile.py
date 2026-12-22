#!/usr/bin/env python3
"""Refresh GitHub-backed values embedded in the profile SVGs."""

import base64
import datetime as dt
import html
import json
import math
import os
import re
import urllib.request
from pathlib import Path
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
LOGIN = "aryandevcodes"
QUERY = """
query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) {
    name login avatarUrl followers { totalCount }
    repositories(first:100, ownerAffiliations:OWNER, isFork:false,
      privacy:PUBLIC, orderBy:{field:PUSHED_AT,direction:DESC}) {
      totalCount
      nodes {
        name stargazerCount pushedAt
        languages(first:10, orderBy:{field:SIZE,direction:DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection(from:$from, to:$to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
  }
}
"""

AVATAR_ID = re.compile(
    r'(<image\b(?=[^>]*\bid="profile-avatar")[^>]*\bhref=")[^"]+(")', re.DOTALL
)


def request(url, token=None):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "aryandevcodes-profile-refresh",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read(), response.headers


def fetch_data():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN is required to fetch contribution data.")

    profile_bytes, _ = request(f"https://api.github.com/users/{LOGIN}")
    profile = json.loads(profile_bytes)

    today = dt.datetime.now(dt.timezone.utc).date()
    start = today - dt.timedelta(days=365)
    payload = json.dumps({
        "query": QUERY,
        "variables": {
            "login": LOGIN,
            "from": f"{start.isoformat()}T00:00:00Z",
            "to": f"{today.isoformat()}T23:59:59Z",
        },
    }).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "aryandevcodes-profile-refresh",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError(f"GitHub GraphQL returned errors: {result['errors']}")
    user = result.get("data", {}).get("user")
    if not user:
        raise RuntimeError(f"GitHub returned no profile for {LOGIN}.")

    avatar_url = profile["avatar_url"]
    separator = "&" if "?" in avatar_url else "?"
    avatar, headers = request(f"{avatar_url}{separator}s=128")
    content_type = headers.get_content_type()
    if content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise RuntimeError(f"Unsupported GitHub avatar content type: {content_type}")

    return profile, user, avatar, content_type, today


def replace_text(svg, element_id, value, tag="text"):
    replacement = html.escape(str(value), quote=False)
    matches = 0
    pattern = re.compile(
        rf'(<{re.escape(tag)}\b(?=[^>]*\bid="([^"]+)")[^>]*>)(.*?)(</{re.escape(tag)}>)',
        re.DOTALL,
    )

    def replace(match):
        nonlocal matches
        if match.group(2) != element_id:
            return match.group(0)
        matches += 1
        return f"{match.group(1)}{replacement}{match.group(4)}"

    result = pattern.sub(replace, svg)
    if matches != 1:
        raise ValueError(f"Expected one SVG text element with id={element_id!r}, found {matches}.")
    return result


def replace_marker(svg, name, content):
    start = f"<!-- GITHUB-DATA:{name}:START -->"
    end = f"<!-- GITHUB-DATA:{name}:END -->"
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    replacement = f"{start}\n{content}\n    {end}"
    result, count = pattern.subn(lambda _: replacement, svg, count=1)
    if count != 1:
        raise ValueError(f"Expected one GitHub data marker for {name}.")
    return result


def contribution_data(calendar):
    weeks = calendar["weeks"]
    if len(weeks) > 54:
        raise ValueError(f"Contribution calendar exceeds the SVG grid: {len(weeks)} weeks.")
    days = [
        day
        for week in weeks
        for day in week["contributionDays"]
    ]
    if not days:
        raise ValueError("GitHub returned an empty contribution calendar.")
    total = calendar["totalContributions"]
    active_days = sum(day["contributionCount"] > 0 for day in days)
    peak = max((day["contributionCount"] for day in days), default=0) or 1

    cells = []
    weekly = []
    months = []
    seen_months = set()
    column_spacing = 520 / max(1, len(weeks) - 1)
    for week_index, week in enumerate(weeks):
        week_total = 0
        for day in week["contributionDays"]:
            month = day["date"][:7]
            if month not in seen_months:
                seen_months.add(month)
                x = week_index * column_spacing + 8
                anchor = "end" if x >= 500 else "start"
                month_label = dt.date.fromisoformat(day["date"]).strftime("%b").upper()
                months.append(
                    f'<text x="{x:.2f}" y="177" text-anchor="{anchor}">'
                    f'{month_label}</text>'
                )
            count = day["contributionCount"]
            week_total += count
            if not count:
                continue
            level = min(4, 1 + int(3.999 * count / peak))
            label = "contribution" if count == 1 else "contributions"
            cells.append(
                f'<rect x="{week_index * column_spacing:.2f}" y="{day["weekday"] * 10}" '
                f'width="7.5" height="7.5" rx="1.1" fill="var(--lv{level})">'
                f'<title>{count} {label} on {html.escape(day["date"])}</title></rect>'
            )
        weekly.append(week_total)

    first = min(day["date"] for day in days)
    last = max(day["date"] for day in days)
    date_range = (
        f'{dt.date.fromisoformat(first):%d %b %Y} – '
        f'{dt.date.fromisoformat(last):%d %b %Y}'
    ).upper()
    return total, active_days, date_range, cells, weekly, months


def radar_markup(weekly):
    maximum = max(weekly, default=0) or 1
    classes = ("weekly-low", "weekly-mid", "weekly-high")
    paths = {name: [] for name in classes}
    points = []
    size = len(weekly)
    for index, count in enumerate(weekly):
        if count <= 0:
            continue
        angle = (2 * 3.141592653589793 * index / size) - (3.141592653589793 / 2)
        inner = 42
        outer = inner + 84 * (count / maximum)
        x1, y1 = inner * math.cos(angle), inner * math.sin(angle)
        x2, y2 = outer * math.cos(angle), outer * math.sin(angle)
        ratio = count / maximum
        group = 0 if ratio < 0.34 else 1 if ratio < 0.68 else 2
        paths[classes[group]].append(f"M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}")
        points.append((index, x2, y2))

    output = []
    for class_name in classes:
        if paths[class_name]:
            output.append(
                f'<path class="{class_name}" d="{" ".join(paths[class_name])}"/>'
            )
    for _, x, y in points[-2:]:
        output.append(
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.8" fill="var(--lime)"/>'
        )
    return "\n      ".join(output)


def top_languages(repositories):
    sizes = {}
    for repo in repositories:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            sizes[name] = sizes.get(name, 0) + edge["size"]
    leaders = sorted(sizes.items(), key=lambda item: (-item[1], item[0]))[:6]
    if not leaders:
        raise ValueError("GitHub returned no language data for public repositories.")
    return "LANGUAGES / " + " / ".join(name.upper() for name, _ in leaders)


def update_assets(profile, user, avatar, content_type, today):
    repository_connection = user["repositories"]
    repositories = repository_connection["nodes"]
    if repository_connection["totalCount"] > len(repositories):
        raise ValueError(
            f"GitHub returned {len(repositories)} of "
            f"{repository_connection['totalCount']} public repositories; "
            "refusing to publish incomplete language and project metrics."
        )
    repos_by_name = {repo["name"].lower(): repo for repo in repositories}
    required = (
        "double-ledger-banking-system",
        "syncora",
        "civiguard",
        "workzen-hr-management-system",
    )
    missing = [name for name in required if name not in repos_by_name]
    if missing:
        raise ValueError(f"Featured GitHub repositories not found: {', '.join(missing)}")

    metrics = f'{profile["public_repos"]} REPOS / {user["followers"]["totalCount"]} FOLLOWERS'
    display_name = user.get("name") or user["login"]
    encoded_avatar = base64.b64encode(avatar).decode("ascii")
    avatar_uri = f"data:{content_type};base64,{encoded_avatar}"
    files = {}
    hero = (ROOT / "hero.svg").read_text()
    for element_id in ("profile-name", "profile-name-cyan", "profile-name-pink"):
        hero = replace_text(hero, element_id, display_name.upper())
    files["hero.svg"] = hero

    about = (ROOT / "about.svg").read_text()
    files["about.svg"] = replace_text(about, "github-profile-metrics", metrics)
    connect = (ROOT / "connect.svg").read_text()
    files["connect.svg"] = replace_text(connect, "github-network-metrics", metrics)
    stack = (ROOT / "stack.svg").read_text()
    files["stack.svg"] = replace_text(
        stack, "github-top-languages", top_languages(repositories)
    )
    closing = (ROOT / "closing.svg").read_text()
    files["closing.svg"] = replace_text(
        closing, "profile-last-sync", f'GITHUB SYNC / {today.isoformat()}'
    )

    calendar = user["contributionsCollection"]["contributionCalendar"]
    total, active_days, date_range, cells, weekly, months = contribution_data(calendar)
    activity = (ROOT / "activity.svg").read_text()
    activity = replace_text(activity, "github-contributions", total)
    activity = replace_text(activity, "github-active-days", active_days)
    activity = replace_text(activity, "github-contribution-range", date_range)
    activity = replace_marker(activity, "CALENDAR", "\n      ".join(cells))
    activity = replace_marker(activity, "MONTHS", "\n      ".join(months))
    activity = replace_marker(activity, "RADAR", radar_markup(weekly))
    activity = replace_text(
        activity,
        "desc",
        f'GitHub contribution calendar from {date_range}, with {total} '
        f'contributions across {active_days} active days.',
        tag="desc",
    )
    files["activity.svg"] = activity

    for repo_name, file_name, element_id in (
        ("double-ledger-banking-system", "project-double-ledger.svg", "project-double-ledger-meta"),
        ("syncora", "project-syncora.svg", "project-syncora-meta"),
        ("civiguard", "project-civiguard.svg", "project-civiguard-meta"),
    ):
        repo = repos_by_name[repo_name]
        pushed = (repo.get("pushedAt") or "NO PUSH DATA")[:10]
        card = (ROOT / file_name).read_text()
        files[file_name] = replace_text(
            card,
            element_id,
            f'★ {repo["stargazerCount"]} / PUSHED {pushed}',
        )

    workzen = repos_by_name["workzen-hr-management-system"]
    workzen_svg = (ROOT / "workzen.svg").read_text()
    workzen_stars = workzen["stargazerCount"]
    workzen_svg = replace_text(
        workzen_svg,
        "workzen-github-stars",
        f'WORKZEN / {workzen_stars} STAR{"S" if workzen_stars != 1 else ""}',
    )
    files["workzen.svg"] = workzen_svg

    files["hero.svg"] = replace_text(
        files["hero.svg"], "title", f'{display_name} · @{user["login"]}', tag="title"
    )
    outputs = {}
    for name, updated in files.items():
        if name in {"hero.svg", "connect.svg"}:
            updated, count = AVATAR_ID.subn(
                lambda match: f"{match.group(1)}{avatar_uri}{match.group(2)}",
                updated,
                count=1,
            )
            if count != 1:
                raise ValueError(f"Expected one profile-avatar image in {name}.")
        ElementTree.fromstring(updated)
        outputs[name] = updated

    # Validate every output before touching the working tree, then replace
    # each changed file atomically so an interrupted write cannot truncate SVGs.
    for name, updated in outputs.items():
        path = ROOT / name
        if updated == path.read_text():
            continue
        temporary = path.with_name(path.name + ".tmp")
        try:
            temporary.write_text(updated)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
        print(f"Updated {name}")


def main():
    profile, user, avatar, content_type, today = fetch_data()
    update_assets(profile, user, avatar, content_type, today)


if __name__ == "__main__":
    main()
