"""Collect source records for review. Keep source links when displaying deals."""
import json
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

today = datetime.now(ZoneInfo("Asia/Seoul")).date().isoformat()
folder = Path("data/deals")
folder.mkdir(parents=True, exist_ok=True)


def witratio(raw):
    for card in BeautifulSoup(raw, "html.parser").select("article.card.deal"):
        end = card.get("data-ends")
        if end and end < today:
            continue
        link = card.select_one(".deal-title a")
        yield dict(vendor=card.select_one(".deal-vendor").get_text(strip=True),
                   title=link.get_text(" ", strip=True), source_url=link["href"],
                   category=card.get("data-cats"), offer_type=card["data-type"],
                   ends=end or None, last_verified=card.get("data-verified"))


def perq(raw):
    data = json.loads(raw)
    if len(data["offers"]) != data["count"]:
        raise ValueError("Incomplete Perq response")
    for item in data["offers"]:
        if item["status"] == "live":
            yield {key: item[key] for key in (
                "id", "vendor", "category", "offer_type", "credit_value",
                "eligibility", "code", "source_url", "last_verified", "page_url")}


failed = []
for parse, url, attribution in [
    (witratio, "https://witratio.com/en/deals/", "https://witratio.com/en/deals/"),
    (perq, "https://perq.sh/api/offers.json", "https://perq.sh/"),
]:
    name = parse.__name__
    try:
        raw = subprocess.check_output(["curl", "-fsSL", "--compressed", "--retry",
                                       "2", "--max-time", "40", url])
        rows = list(parse(raw))
        if not rows:
            raise ValueError("Empty results")
        unique = {json.dumps(row, sort_keys=True): row for row in rows}
        payload = dict(source=name, attribution=attribution, count=len(unique),
                       offers=[unique[k] for k in sorted(unique)])
        path = folder / (name + ".json")
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
        temp.replace(path)
        print(name, len(unique))
    except Exception as exc:
        failed.append(name)
        print(name, exc)
if failed:
    raise SystemExit("Failed sources: " + ", ".join(failed))
