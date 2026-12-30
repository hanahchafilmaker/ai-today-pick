#!/usr/bin/env python3
"""Refresh the app's embedded rankings from the GenRank.com API v2.

Run: python3 ~/workspace/genrank-contest/app/scripts/refresh_data.py

The API key stays in Muse's Secure Vault (custom.genrank). This script
only attaches a surrogate; Muse swaps in the real credential on the
approved request to www.genrank.com. The key never enters the browser,
this file, arguments, or logs.

API routes used:
  GET /api/v2/categories?language=ko&limit=1000   (find category keys)
  GET /api/v2/categories/{key}/rankings?language=ko&limit=3  (top 3 + week)

Writes data.json and rewrites the EMBEDDED_RANKINGS block in index.html
between the DATA-START / DATA-END markers.
"""
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

BASE = "https://www.genrank.com/api/v2"
APP_DIR = Path(__file__).resolve().parent.parent

# App slot key -> exact GenRank category name (name_ko)
WANTED = {
    "cafe": "카페 및 베이커리",
    "dining": "외식 프랜차이즈",
    "social": "사교 활동",
    "thrill": "라이프 이벤트 및 경험",
    "store": "편의점",
    "drama": "K-드라마",
    "anime": "애니메이션 시리즈",
    "sleep": "수면 용품",
    "sauna": "사우나 및 목욕 시설",
}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def get(path, params):
    url = BASE + path + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url)
    add_surrogate_to_request(request, "custom.genrank", allowed_hosts=["www.genrank.com"])
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=90) as response:
        return read_json_response(response)


def main():
    listing = get("/categories", {"language": "ko", "limit": 1000})
    by_name = {}
    for cat in listing["categories"]:
        by_name.setdefault(cat["name_ko"], cat)

    categories = {}
    week_start = None
    for app_key, name_ko in WANTED.items():
        cat = by_name.get(name_ko)
        if not cat:
            raise SystemExit(f"category not found in API: {name_ko}")
        key = cat["key"]
        ranking = get(f"/categories/{urllib.parse.quote(key, safe='')}/rankings",
                      {"language": "ko", "limit": 3})
        rows = sorted(ranking["rankings"], key=lambda r: r["rank"])[:3]
        if len(rows) < 3:
            raise SystemExit(f"fewer than 3 ranked brands: {name_ko}")
        week_start = week_start or ranking["week_start"]
        if ranking["week_start"] != week_start:
            raise SystemExit(f"week mismatch: {name_ko} {ranking['week_start']} != {week_start}")
        categories[app_key] = {
            "name": name_ko,
            "slug": key,
            "brands": [{"name": r["name"], "slug": r["slug"]} for r in rows],
        }
        print(f"{name_ko} ({key}): " + " > ".join(r["name"] for r in rows))

    data = {
        "week": f"{week_start} 시작 주",
        "week_start": week_start,
        "source": "GenRank.com",
        "categories": categories,
    }
    (APP_DIR / "data.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    html_path = APP_DIR / "index.html"
    html = html_path.read_text(encoding="utf-8")
    block = "const EMBEDDED_RANKINGS = " + json.dumps(
        {"week": data["week"], "week_start": week_start, "categories": categories},
        ensure_ascii=False, indent=2) + ";"
    new_html, count = re.subn(
        r"/\*DATA-START\*/.*?/\*DATA-END\*/",
        "/*DATA-START*/\n" + block + "\n/*DATA-END*/",
        html, flags=re.S)
    if count != 1:
        raise SystemExit("DATA markers not found exactly once in index.html")
    html_path.write_text(new_html, encoding="utf-8")
    print(f"week_start={week_start} data.json and index.html updated")


if __name__ == "__main__":
    main()
