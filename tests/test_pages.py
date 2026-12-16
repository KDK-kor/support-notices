import json
import sys
import unittest
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from build import (active_only, browse_html, card_html, landing, service_worker, web_manifest, calendar_links, ics, is_new, landing_groups, sitemap_xml,
                   status_for, weekly_groups, weekly_text)
from catalog import KST

NOW = datetime(2026, 12, 15, 9, 0, tzinfo=KST)


def notice(number, end="2026-12-31", start="2026-12-01", fields="노인", regions="서울",
           checked="2026-12-10", added="2026-12-10", title="노인 돌봄 공모"):
    return {"id": f"csv-{number:016x}", "title": title, "organization": "가상 재단, 복지;회", "end": end,
            "start": start, "fields": fields, "regions": regions, "amount": "", "checked_on": checked,
            "added_on": added, "official_url": "https://example.org/notice?id=1", "source": "csv"}


class PagesTest(unittest.TestCase):
    def test_status_matches_site_script(self):
        self.assertEqual(status_for(notice(1), NOW), "open")
        self.assertEqual(status_for(notice(1, start=""), NOW), "open")
        self.assertEqual(status_for(notice(1, end="2026-12-14"), NOW), "closed")
        self.assertEqual(status_for(notice(1, end="2026-12-15T08:00"), NOW), "closed")
        self.assertEqual(status_for(notice(1, start="2026-12-20"), NOW), "soon")
        self.assertEqual(status_for(notice(1, end=""), NOW), "unknown")

    def test_note_replaces_unknown_deadline(self):
        row = {**notice(1, end=""), "end_note": "모집이 차면 마감"}
        page = card_html(row, NOW, "")
        self.assertIn("모집이 차면 마감", page)
        self.assertIn("모집 중", page)
        self.assertNotIn("원문 확인", page)

    def test_new_lasts_three_days_from_first_listing(self):
        self.assertTrue(is_new(notice(1, added="2026-12-13"), NOW))
        self.assertFalse(is_new(notice(1, added="2026-12-12"), NOW))

    def test_landing_pages_keep_recent_closed_notices(self):
        rows = [notice(1), notice(2, fields="아동", regions="군산"),
                notice(3, fields="장애인", end="2026-12-01"),     # 최근 마감: 페이지는 남김
                notice(4, fields="다문화", end="2026-09-01")]     # 오래전 마감: 페이지 없음
        fields, regions = landing_groups(rows, NOW)
        self.assertEqual(set(fields), {"노인", "아동", "장애인"})
        self.assertEqual(set(regions), {"서울", "전북"})  # 군산 공고는 전북 페이지에
        self.assertEqual(set(active_only(fields, NOW)), {"노인", "아동"})
        chips = browse_html(active_only(fields, NOW), active_only(regions, NOW), "../../", current="노인")
        self.assertIn('href="../../field/elderly/"', chips)
        self.assertIn('aria-current=\'page\'', chips)
        self.assertIn('href="../../region/jeonbuk/"', chips)
        self.assertNotIn("field/disability/", chips)  # 신청 가능 0건이면 링크에서 뺌

    def test_landing_page_shows_closed_below(self):
        rows = [notice(1, title="열린 공고"), notice(2, end="2026-12-01", title="지난 공고")]
        _, _, body = landing("field", "노인", rows, NOW, None, "")
        self.assertLess(body.index("열린 공고"), body.index('id="past"'))
        self.assertIn('notice-card closed', body)
        self.assertIn('지난 공고 <span id="past-count">1건</span>', body)
        _, _, only_open = landing("field", "노인", rows[:1], NOW, None, "")
        self.assertIn('id="past" aria-labelledby="past-title" hidden', only_open)

    def test_sitemap_lists_collection_pages(self):
        xml = sitemap_xml("https://example.org", [notice(1)], "2026-12-15", ["field/elderly/", "weekly/"])
        self.assertIn("<loc>https://example.org/field/elderly/</loc>", xml)
        self.assertIn("<loc>https://example.org/weekly/</loc>", xml)

    def test_calendar_link_uses_korean_time(self):
        query = parse_qs(urlparse(calendar_links(notice(1, end="2026-12-31T18:00"))).query)
        self.assertEqual(query["dates"], ["20261231T170000/20261231T180000"])
        self.assertEqual(query["ctz"], ["Asia/Seoul"])
        day = parse_qs(urlparse(calendar_links(notice(1))).query)
        self.assertEqual(day["dates"], ["20261231/20270101"])

    def test_ics_is_valid_and_escaped(self):
        text = ics(notice(1, end="2026-12-31T18:00", title="아주 긴 " * 20), NOW)
        self.assertTrue(text.endswith("\r\n"))
        self.assertIn("DTEND:20261231T090000Z", text)  # 18:00 KST
        self.assertIn("TRIGGER:-P1D", text)
        self.assertIn("가상 재단\\, 복지\;회\\n", text.replace("\r\n ", ""))
        for line in text.split("\r\n"):
            self.assertLessEqual(len(line.encode("utf-8")), 75)
        whole = ics(notice(1), NOW)
        self.assertIn("DTSTART;VALUE=DATE:20261231", whole)
        self.assertIn("DTEND;VALUE=DATE:20270101", whole)

    def test_weekly_groups(self):
        rows = [notice(1, end="2026-12-18", title="이번 주"), notice(2, end="2026-12-22", added="2026-12-01", title="다음 주"),
                notice(3, end="2027-01-30", added="2026-12-14", title="새 공고"), notice(4, end="2026-12-14")]
        closing, fresh = weekly_groups(rows, NOW)
        self.assertEqual([row["title"] for row in closing], ["이번 주"])
        self.assertEqual([row["title"] for row in fresh], ["새 공고"])
        text = weekly_text(rows, NOW, "https://example.org")
        self.assertIn("■ 이번 주 마감", text)
        self.assertIn("https://example.org/notices/csv-0000000000000003/", text)

    def test_installable_app_files(self):
        manifest = json.loads(web_manifest())
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(manifest["start_url"], "./")
        self.assertTrue(any(icon.get("purpose") == "maskable" for icon in manifest["icons"]))
        worker = service_worker("abc123")
        self.assertIn('"site.css?v=abc123"', worker)
        self.assertIn("url.origin !== self.location.origin", worker)  # 광고 등 다른 사이트 요청은 건드리지 않음


if __name__ == "__main__":
    unittest.main()
