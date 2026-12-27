"""Draws the GitHub Stats cards for the profile README, using only Python's standard library."""
import json
import os
import sys
import urllib.parse
import urllib.request

USER = os.environ.get("GITHUB_REPOSITORY_OWNER", "yvuuus")
OUT = "dist"

# Generated, bundled or notebook files that would drown out hand-written code.
HIDE = {"Jupyter Notebook", "CMake", "Batchfile", "Dockerfile", "Shell", "Objective-C", "TeX"}
# Most of this repo is the SDL library, so only the size of src/algo.c counts.
OVERRIDE = {"algo-project-sdll": {"C": 8087}}
COLORS = ["#8f5bff", "#cbb8ff", "#6236c9", "#a98bff", "#4b358c", "#e6dcff"]


def get(path):
    request = urllib.request.Request("https://api.github.com/" + path)
    request.add_header("Accept", "application/vnd.github+json")
    if os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def count(kind, query):
    return get(f"search/{kind}?per_page=1&q=" + urllib.parse.quote(query))["total_count"]


def languages(repos):
    total = {}
    for repo in repos:
        if repo["fork"]:
            continue
        found = OVERRIDE.get(repo["name"]) or get(f"repos/{USER}/{repo['name']}/languages")
        if "Dart" in found:  # the rest of a Flutter project is generated
            found = {"Dart": found["Dart"]}
        for name, size in found.items():
            if name not in HIDE:
                total[name] = total.get(name, 0) + size
    return sorted(total.items(), key=lambda item: -item[1])


def card(title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="210" viewBox="0 0 420 210" role="img" aria-label="{title}">
<style>text{{font-family:"Segoe UI",Ubuntu,"Helvetica Neue",Arial,sans-serif;fill:#e9e2ff;font-size:15px}}.t{{font-size:18px;font-weight:700;fill:#cbb8ff}}.n{{font-weight:700;fill:#f7f3ff;font-size:17px}}</style>
<rect width="420" height="210" rx="10" fill="#0b0614"/>
<rect x="1" y="1" width="418" height="208" rx="9" fill="none" stroke="#fff" stroke-opacity=".4" stroke-width="1.5"/>
<path d="M20 4H110M300 206H390" stroke="#fff" stroke-opacity=".6" stroke-width="2" stroke-linecap="round"/>
<text class="t" x="26" y="42">{title}</text>
{body}
</svg>
'''


def stats_card(rows):
    body = ""
    for i, (label, value) in enumerate(rows):
        y = 78 + i * 34
        body += f'<rect x="26" y="{y - 11}" width="10" height="10" rx="5" fill="#8f5bff"/><text x="48" y="{y}">{label}</text><text class="n" x="394" y="{y}" text-anchor="end">{value}</text>\n'
    return card("GitHub stats", body)


def language_card(items):
    top = items[:6]
    whole = sum(size for _, size in top)
    x, bar, legend = 26.0, "", ""
    for i, (name, size) in enumerate(top):
        width = 368 * size / whole
        bar += f'<rect x="{x:.1f}" y="62" width="{width:.1f}" height="12" fill="{COLORS[i]}"/>'
        x += width
        lx, ly = 26 + (i % 2) * 192, 112 + (i // 2) * 32
        legend += f'<rect x="{lx}" y="{ly - 11}" width="10" height="10" rx="5" fill="{COLORS[i]}"/><text x="{lx + 20}" y="{ly}">{name}</text><text class="n" style="font-size:14px" x="{lx + 176}" y="{ly}" text-anchor="end">{100 * size / whole:.1f}%</text>\n'
    clip = '<clipPath id="b"><rect x="26" y="62" width="368" height="12" rx="6"/></clipPath>'
    return card("Top languages", f'{clip}<g clip-path="url(#b)">{bar}</g>\n{legend}')


def main():
    repos = get(f"users/{USER}/repos?per_page=100&type=owner")
    langs = languages(repos)
    rows = [
        ("Commits", count("commits", f"author:{USER}")),
        ("Pull requests", count("issues", f"author:{USER} type:pr")),
        ("Public repositories", len(repos)),
        ("Languages used", len(langs)),
    ]
    os.makedirs(OUT, exist_ok=True)
    for name, svg in (("stats.svg", stats_card(rows)), ("languages.svg", language_card(langs))):
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as file:
            file.write(svg)
    print(rows, langs)


if __name__ == "__main__":
    sys.exit(main())
