"""Render the last 12 seven-day periods using only GitHub's signed-out calendar."""
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen

DAY = timedelta(days=1)


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dates = {}
        self.counts = {}
        self.target = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "td" and "data-date" in fields:
            self.dates[fields["id"]] = fields["data-date"]
        if tag == "tool-tip":
            self.target = fields.get("for")

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.target = None

    def handle_data(self, data):
        if self.target in self.dates and " contribution" in data:
            amount = data.split()[0]
            self.counts[self.dates[self.target]] = 0 if amount == "No" else int(amount.replace(",", ""))


def render(counts, end):
    start = end - 83 * DAY
    dates = [start + i * DAY for i in range(84)]
    # Fail before writing if GitHub changed its markup or returned a partial page.
    daily = [counts[d.isoformat()] for d in dates]
    weekly = [sum(daily[i:i+7]) for i in range(0, 84, 7)]
    weekdays = [sum(n for d, n in zip(dates, daily) if d.weekday() == i) for i in range(7)]
    period = f'{start:%d %b %Y} – {end:%d %b %Y}'
    summary = f'{sum(daily):,} contributions  /  {sum(n > 0 for n in daily)} active days'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="324" viewBox="0 0 1000 324">',
           f'<title>{period} · {summary}</title>',
           '<rect width="1000" height="324" fill="#181932"/>',
           '<g font-family="Menlo,Consolas,monospace" fill="#fff4ce">']

    def label(x, y, value, size=17, anchor="start", color="#fff4ce"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}">{value}</text>')

    def bar(x, y, width, height, color):
        svg.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{color}"/>')

    label(30, 41, summary, 24)
    label(970, 40, period, 19, "end", "#e0c9ed")
    bar(30, 61, 940, 2, "#423164")
    label(30, 94, "WEEKLY TOTALS", 18, color="#ffa371")
    label(630, 94, "BY WEEKDAY", 18, color="#ffa371")
    for i, n in enumerate(weekly):
        x = 32 + i * 47
        height = round(n * 132 / max(1, max(weekly)))
        bar(x, 272-height, 32, height, "#ffa371" if n == max(weekly) else "#e56a7c")
        label(x+16, 263-height, n, anchor="middle")
    bar(30, 272, 553, 2, "#924881")
    label(30, 302, f'{start:%d %b}', 16)
    label(583, 302, f'{end:%d %b}', 16, "end")
    for i, n in enumerate(weekdays):
        y = 129 + i * 28
        label(630, y, "Mon Tue Wed Thu Fri Sat Sun".split()[i])
        bar(678, y-13, round(224*n/max(1, max(weekdays))), 13,
            "#ffa371" if n == max(weekdays) else "#b799ef")
        label(970, y, n, anchor="end")
    return "\n".join(svg + ["</g></svg>\n"])


if __name__ == "__main__":
    calendar = Calendar()
    with urlopen("https://github.com/users/yuslama/contributions", timeout=30) as response:
        calendar.feed(response.read().decode())
    chart = render(calendar.counts, datetime.now(timezone.utc).date() - DAY)
    Path("assets/activity.svg").write_text(chart, encoding="utf-8")
