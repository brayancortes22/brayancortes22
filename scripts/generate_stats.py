#!/usr/bin/env python3
"""
Recopila estadísticas públicas de repositorios de un usuario GitHub
y genera una tarjeta SVG oscura estilo Obsidian Tech (assets/code_stats.svg).

Uso:
  python scripts/generate_stats.py --user brayancortes22 --output assets/code_stats.svg
"""
import argparse
import html
import os
from collections import Counter, defaultdict
import requests

LANG_COLORS = {
    "TypeScript": "#3178C6",
    "JavaScript": "#F7DF1E",
    "C#": "#68217A",
    "Python": "#3572A5",
    "Java": "#B07219",
    "PHP": "#4F5D95",
    "Kotlin": "#A97BFF",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "Rust": "#DEA584",
    "Shell": "#89E051",
    "GDScript": "#355570",
}


def fetch_repos(user: str, headers: dict) -> list:
    repos = []
    page = 1
    while True:
        url = f"https://api.github.com/users/{user}/repos?per_page=100&page={page}"
        r = requests.get(url, headers=headers, timeout=20)
        if r.status_code != 200:
            print(f"Error fetching repos: {r.status_code}")
            break
        data = r.json()
        if not data:
            break
        repos.extend(data)
        page += 1
    return repos


def fetch_repo_languages(languages_url: str, headers: dict) -> dict:
    r = requests.get(languages_url, headers=headers, timeout=15)
    return r.json() if r.status_code == 200 else {}


def fetch_tree(owner: str, repo_name: str, default_branch: str, headers: dict) -> list:
    url = f"https://api.github.com/repos/{owner}/{repo_name}/git/trees/{default_branch}?recursive=1"
    r = requests.get(url, headers=headers, timeout=15)
    return r.json().get("tree", []) if r.status_code == 200 else []


def build_svg(user: str, repo_count: int, top_langs: list, total_bytes: int, top_ext: list) -> str:
    width = 860
    height = 310
    rows_langs = []
    max_lang = top_langs[0][1] if top_langs else 1

    for idx, (lang, val) in enumerate(top_langs):
        y = 92 + idx * 25
        pct = (val / total_bytes * 100) if total_bytes > 0 else 0
        bar_w = max(8, int((val / max_lang) * 230))
        color = LANG_COLORS.get(lang, "#38BDF8")
        safe_lang = html.escape(lang)
        rows_langs.append(
            f'<text x="34" y="{y}" fill="#E2E8F0" font-family="ui-monospace,monospace" font-size="12">{safe_lang}</text>'
            f'<rect x="135" y="{y - 10}" width="230" height="8" rx="4" fill="#1E293B"/>'
            f'<rect x="135" y="{y - 10}" width="{bar_w}" height="8" rx="4" fill="{color}"/>'
            f'<text x="375" y="{y}" fill="#94A3B8" font-family="ui-monospace,monospace" font-size="11">{pct:.1f}%</text>'
        )

    rows_ext = []
    max_ext = top_ext[0][1] if top_ext else 1
    for idx, (ext, val) in enumerate(top_ext):
        y = 92 + idx * 25
        bar_w = max(8, int((val / max_ext) * 210))
        safe_ext = html.escape(ext)
        rows_ext.append(
            f'<text x="465" y="{y}" fill="#E2E8F0" font-family="ui-monospace,monospace" font-size="12">{safe_ext}</text>'
            f'<rect x="555" y="{y - 10}" width="210" height="8" rx="4" fill="#1E293B"/>'
            f'<rect x="555" y="{y - 10}" width="{bar_w}" height="8" rx="4" fill="url(#barGrad)"/>'
            f'<text x="776" y="{y}" fill="#94A3B8" font-family="ui-monospace,monospace" font-size="11">{val}</text>'
        )

    return f'''<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="cardBg" x1="0" y1="0" x2="{width}" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#090D16"/>
      <stop offset="100%" stop-color="#0F172A"/>
    </linearGradient>
    <linearGradient id="barGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="100%" stop-color="#818CF8"/>
    </linearGradient>
  </defs>
  <rect width="{width}" height="{height}" rx="16" fill="url(#cardBg)" stroke="#38BDF8" stroke-opacity="0.28" stroke-width="1.2"/>
  <text x="34" y="38" fill="#38BDF8" font-family="ui-monospace,monospace" font-size="13" font-weight="700">// CODE TELEMETRY — @{html.escape(user)} ({repo_count} REPOS PÚBLICOS)</text>
  <line x1="34" y1="52" x2="826" y2="52" stroke="#FFFFFF" stroke-opacity="0.08"/>
  <text x="34" y="70" fill="#94A3B8" font-family="ui-monospace,monospace" font-size="11" font-weight="600">TOP LENGUAJES (BYTES)</text>
  <text x="465" y="70" fill="#94A3B8" font-family="ui-monospace,monospace" font-size="11" font-weight="600">TOP EXTENSIONES (ARCHIVOS)</text>
  <line x1="435" y1="62" x2="435" y2="286" stroke="#FFFFFF" stroke-opacity="0.08"/>
  {"".join(rows_langs)}
  {"".join(rows_ext)}
</svg>'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    token = os.getenv("GITHUB_TOKEN")
    headers = {"Authorization": f"token {token}"} if token else {}

    repos = fetch_repos(args.user, headers)
    languages_total: dict[str, int] = defaultdict(int)
    ext_counter: Counter = Counter()

    for repo in repos:
        if repo.get("fork"):
            continue
        name = repo.get("name")
        default_branch = repo.get("default_branch") or "main"
        langs = fetch_repo_languages(repo.get("languages_url", ""), headers)
        for k, v in langs.items():
            languages_total[k] += v

        owner = repo.get("owner", {}).get("login")
        for item in fetch_tree(owner, name, default_branch, headers):
            if item.get("type") != "blob":
                continue
            _, ext = os.path.splitext(item.get("path", ""))
            if ext:
                ext_counter[ext.lower()] += 1

    langs_sorted = sorted(languages_total.items(), key=lambda x: x[1], reverse=True)
    total_bytes = sum(v for _, v in langs_sorted)
    top_langs = langs_sorted[:8]
    top_ext = ext_counter.most_common(8)

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    svg = build_svg(args.user, len(repos), top_langs, total_bytes, top_ext)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated dark SVG stats at {args.output}")


if __name__ == "__main__":
    main()
