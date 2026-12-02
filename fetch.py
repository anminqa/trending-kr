"""구글 트렌드 한국 급상승 검색어 RSS를 받아 trends.json 으로 저장한다.

사용법: python fetch.py [저장할 경로]   (기본값: 이 파일 옆의 trends.json)
"""
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path

URL = "https://trends.google.com/trending/rss?geo=KR"
NS = {"ht": "https://trends.google.com/trending/rss"}


def text(node, path):
    el = node.find(path, NS)
    return (el.text or "").strip() if el is not None else ""


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("trends.json")
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (trends-board)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())

    items = []
    for it in root.iter("item"):
        try:
            started = parsedate_to_datetime(text(it, "pubDate")).astimezone(timezone.utc).isoformat()
        except (TypeError, ValueError):
            started = ""
        items.append({
            "keyword": text(it, "title"),
            "traffic": text(it, "ht:approx_traffic"),
            "started": started,
            "news": [
                {
                    "title": unescape(text(n, "ht:news_item_title")),
                    "source": text(n, "ht:news_item_source"),
                    "url": text(n, "ht:news_item_url"),
                }
                for n in it.findall("ht:news_item", NS)
            ],
        })

    if not items:
        sys.exit("검색어를 하나도 받지 못했습니다. 기존 trends.json 을 그대로 둡니다.")

    data = {
        "updated": datetime.now(timezone.utc).isoformat(),
        "source": "Google Trends (KR)",
        "items": items,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: {len(items)} keywords -> {out}")


if __name__ == "__main__":
    main()
