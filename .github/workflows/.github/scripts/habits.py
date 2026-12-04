
import json, os, urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone

USER = "vl-Arafat"
DHAKA = timezone(timedelta(hours=6))
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

def fetch():
    url = f"https://api.github.com/search/commits?q=author:{USER}&sort=author-date&order=desc&per_page=100"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {os.environ['GH_TOKEN']}",
        "Accept": "application/vnd.github+json", "User-Agent": USER})
    with urllib.request.urlopen(req, timeout=30) as r:
        items = json.load(r)["items"]
    # Leave out the profile repo, where bots and README edits would skew the numbers
    return [i["commit"]["author"]["date"] for i in items if i["repository"]["name"] != USER]

def render(dates):
    times = [datetime.fromisoformat(d.replace("Z", "+00:00")).astimezone(DHAKA) for d in dates]
    hours, days = Counter(t.hour for t in times), Counter(t.weekday() for t in times)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="290" viewBox="0 0 800 290" font-family="Segoe UI, Arial, sans-serif">',
           '<rect width="800" height="290" rx="10" fill="#0d1117"/>']
    def text(x, y, s, size=12, color="#8b949e", anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{s}</text>')
    text(24, 34, "Recent coding habits", 20, "#58a6ff")
    if not times:
        text(24, 70, "No recent public commits found.", 14)
    else:
        h, d = hours.most_common(1)[0][0], days.most_common(1)[0][0]
        text(24, 58, f"Last {len(times)} public commits · busiest hour {h:02d}:00 · busiest day {DAYS[d]} · Dhaka time", 13, "#c9d1d9")
        def chart(x0, width, counts, labels, title):
            text(x0, 94, title, 14, "#c9d1d9")
            top = max(counts.values())
            step = width / len(labels)
            for i, label in enumerate(labels):
                bar = 140 * counts[i] / top
                out.append(f'<rect x="{x0 + i * step:.1f}" y="{250 - bar:.1f}" width="{step * 0.7:.1f}" height="{bar:.1f}" rx="2" fill="#1f6feb"/>')
                if label:
                    text(f"{x0 + i * step + step * 0.35:.1f}", 270, label, 11, anchor="middle")
        chart(24, 460, hours, [str(i) if i % 3 == 0 else "" for i in range(24)], "By hour")
        chart(528, 250, days, DAYS, "By day")
    out.append("</svg>")
    return "\n".join(out)

if __name__ == "__main__":
    with open("metrics.habits.svg", "w", encoding="utf-8") as f:
        f.write(render(fetch()))
