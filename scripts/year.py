"""Render calendar-year contribution totals and daily streaks from GitHub JSON."""
import json
import sys
from datetime import date

calendar = json.load(sys.stdin)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
today = date.today()
days = sorted((date.fromisoformat(d["date"]), d["contributionCount"])
              for week in calendar["weeks"] for d in week["contributionDays"]
              if d["date"].startswith("2026-") and date.fromisoformat(d["date"]) <= today)
assert days and days[0][0] == date(2026, 1, 1), "Incomplete annual calendar"
total = sum(n for _, n in days)
longest = current = 0
for day, count in days:
    # A day still in progress does not break an ongoing streak.
    if day == today and not count:
        continue
    current = current + 1 if count else 0
    longest = max(longest, current)

print('''<svg xmlns="http://www.w3.org/2000/svg" width="495" height="195" viewBox="0 0 495 195">
<title>2026 GitHub contributions and streaks</title>
<rect width="495" height="195" rx="5" fill="#181932"/>
<path d="M165 26V169M330 26V169" stroke="#b799ef" stroke-opacity=".5"/>
<circle cx="247.5" cy="73" r="38" fill="none" stroke="#ffa371" stroke-width="4"/>
<g font-family="Segoe UI,Arial,sans-serif" text-anchor="middle">''')
for x, value, label, detail, color in (
    (82.5, total, "2026 Contributions", "Jan 1, 2026 – Present", "#b799ef"),
    (247.5, current, "Current Streak", "days", "#ffa371"),
    (412.5, longest, "Longest Streak", "days in 2026", "#b799ef"),
):
    print(f'<text x="{x}" y="82" fill="#fff4ce" font-size="28" font-weight="700">{value:,}</text>')
    print(f'<text x="{x}" y="120" fill="{color}" font-size="14">{label}</text>')
    print(f'<text x="{x}" y="156" fill="#e0c9ed" font-size="12">{detail}</text>')
print('</g></svg>')
