"""Change only the total and its date range in the original streak service SVG."""
import json
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

calendar = json.load(sys.stdin)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
total = sum(d["contributionCount"] for week in calendar["weeks"]
            for d in week["contributionDays"] if d["date"].startswith("2026-"))
svg = Path(sys.argv[1]).read_text()
ET.fromstring(svg)
for section, value in (("big number", f"{total:,}"), ("range", "Jan 1, 2026 - Present")):
    pattern = rf"(<!-- Total Contributions {section} -->.*?<text\b[^>]*>\s*)[^<]*?(\s*</text>)"
    svg, matches = re.subn(pattern, lambda m: m[1] + value + m[2], svg, flags=re.S)
    assert matches == 1, f"Missing or ambiguous total {section} in streak service SVG"
sys.stdout.write(svg)
