import json
import sys
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import feeds
from catalog import KST
from collect import save, stale

TODAY = date(2026, 12, 15)


def channel(*items):
    return ("<?xml version='1.0' encoding='UTF-8'?><rss version='2.0'><channel><title>공지</title>"
            + "".join(items) + "</channel></rss>").encode()


def item(title, link, posted="Mon, 14 Dec 2026 09:00:00 +0900", description=""):
    return (f"<item><title>{title}</title><link>{link}</link><pubDate>{posted}</pubDate>"
            f"<description><![CDATA[{description}]]></description></item>")


def config(**feed):
    return {"name": "가상 기관", "feed": {"url": "https://example.org/rss", **feed}}


class FakeRobots:
    def __init__(self, allowed=True):
        self.ok = allowed

    def allowed(self, url):
        return self.ok


class PeriodTest(unittest.TestCase):
    def test_range_with_korean_dates_and_time(self):
        text = "□ 신청기간: 2026년 12월 14일(월)~ 2027년 1월 4일(월) 18시 * 접수마감일 18시"
        self.assertEqual(feeds.period(text, TODAY), ("2026-12-14", "2027-01-04T18:00"))

    def test_year_carries_over_and_afternoon_hours(self):
        text = "접수기간 2026. 11. 9 ~ 12. 9 오후5시까지"
        self.assertEqual(feeds.period(text, TODAY), ("2026-11-09", "2026-12-09T17:00"))

    def test_range_is_preferred_over_single_deadline(self):
        text = "공고마감일자 2027-01-15 첨부 ㅇ 신청기간 : 2026.12.14.(월) 10:00~2027.1.15.(금) 17:00"
        self.assertEqual(feeds.period(text, TODAY), ("2026-12-14", "2027-01-15T17:00"))

    def test_deadline_written_after_date(self):
        self.assertEqual(feeds.period("공익단체 인큐베이팅 (2026.12.30 접수마감)", TODAY), ("", "2026-12-30"))

    def test_no_period_words_means_unknown(self):
        self.assertEqual(feeds.period("2026년 12월 14일 등록된 공고", TODAY), ("", ""))
        self.assertEqual(feeds.sensible("", "2031-01-01", TODAY), ("", ""))


class LinkTest(unittest.TestCase):
    def test_session_ids_relative_links_and_fragments(self):
        mogef = {"url": "https://www.mogef.go.kr/rss", "id": "bbtSn"}
        link = feeds.notice_link(
            "http://www.mogef.go.kr/nw/ntc/view.do;jsessionid=AB.c11?mid=news400&bbtSn=711599", mogef)
        self.assertEqual(link, "https://www.mogef.go.kr/nw/ntc/view.do?mid=news400&bbtSn=711599")
        self.assertEqual(feeds.notice_id(link, mogef), "711599")
        ncrc = {"url": "https://www.ncrc.or.kr/ncrc/na/ntt/rss.do", "base": "https://www.ncrc.or.kr/"}
        self.assertEqual(feeds.notice_link("\n ncrc/na/ntt/view.do?nttSn=1\n", ncrc),
                         "https://www.ncrc.or.kr/ncrc/na/ntt/view.do?nttSn=1")
        seoul = {"url": "https://seoulboard.seoul.go.kr/rss", "fragment_id": "nttNo", "id": "nttNo"}
        link = feeds.notice_link(" https://www.seoul.go.kr/news/news_notice.do#view/472160 ", seoul)
        self.assertEqual(link, "https://www.seoul.go.kr/news/news_notice.do?nttNo=472160")
        wordpress = {"url": "https://change.beautifulfund.org/feed/"}
        self.assertEqual(feeds.notice_id("https://change.beautifulfund.org/13756/slug", wordpress), "13756")


class ParseTest(unittest.TestCase):
    def test_keeps_only_institution_calls(self):
        payload = channel(
            item("[공고] 2027년 노인 돌봄 지원사업 수행기관 모집", "https://example.org/n?id=1",
                 description="접수기간 2026.12.14 ~ 2026.12.28 18:00"),
            item("2027년 장애인 지원사업 선정 결과 공고", "https://example.org/n?id=2"),
            item("2027년 청년 생활안정 지원사업", "https://example.org/n?id=3", description="청년 개인에게 지원"),
            item("2026년 아동 지원사업 공모", "https://example.org/n?id=4",
                 description="비영리 단체 대상. 접수기간 2026.11.01 ~ 2026.12.01"),
        )
        rows = feeds.parse_items(payload, "demo", config(id="id"), TODAY)
        self.assertEqual([row["source_id"] for row in rows], ["1"])
        row = rows[0]
        self.assertEqual(row["title"], "2027년 노인 돌봄 지원사업 수행기관 모집")
        self.assertEqual((row["start"], row["end"]), ("2026-12-14", "2026-12-28T18:00"))
        self.assertEqual(row["fields"], "노인")
        self.assertEqual(row["organization"], "가상 기관")

    def test_trusted_feeds_use_default_fields(self):
        payload = channel(item("2027년 입양인 상봉 지원사업 공모 안내", "https://example.org/n?id=7"))
        self.assertEqual(feeds.parse_items(payload, "demo", config(id="id"), TODAY), [])
        row, = feeds.parse_items(payload, "demo", config(id="id", trusted=True, fields=["아동"]), TODAY)
        self.assertEqual(row["fields"], "아동")
        self.assertEqual(row["end"], "")

    def test_korean_dates_and_content_summaries(self):
        old = ("<item><title>2027년 비영리민간단체 공익활동 지원사업 공모</title><link>https://example.org/n?id=3</link>"
               "<pubDate>화, 18 8월 2026 18:54:53 KST</pubDate></item>")
        self.assertEqual(feeds.parse_items(channel(old), "demo", config(id="id"), TODAY), [])
        body = ("<item xmlns:content='http://purl.org/rss/1.0/modules/content/'><title>2027년 노인 지원사업 공모</title>"
                "<link>https://example.org/n?id=4</link><pubDate>월, 14 12월 2026 09:00:00 KST</pubDate>"
                "<content:encoded><![CDATA[비영리법인 대상. 접수기간: 2026. 12. 14. ~ 12. 30.]]></content:encoded></item>")
        row, = feeds.parse_items(channel(body), "demo", config(id="id"), TODAY)
        self.assertEqual(row["end"], "2026-12-30")

    def test_reads_detail_page_only_when_needed(self):
        payload = channel(item("2027년 노인 지원사업 수행기관 모집", "https://example.org/n?id=1"))
        opened = []

        def detail(url):
            opened.append(url)
            return "신청기간: 2026. 12. 10. ~ 12. 31.(목) 17:00"

        cfg = config(id="id", detail=True)
        row, = feeds.parse_items(payload, "demo", cfg, TODAY, detail=detail)
        self.assertEqual(row["end"], "2026-12-31T17:00")
        known = {("demo", "1"): row}
        again, = feeds.parse_items(payload, "demo", cfg, TODAY, known, detail=detail)
        self.assertEqual(again["end"], "2026-12-31T17:00")
        self.assertEqual(len(opened), 1)

    def test_board_period_is_used_only_where_enabled(self):
        payload = channel(item("2027년 노인 지원사업 수행기관 모집", "https://example.org/n?mid=a&amp;id=1"))
        opened = []

        def detail(url):
            opened.append(url)
            return "등록일 2026-12-14 조회수 651 기간 2026-12-14 ~ 2026-12-31 첨부파일"

        row, = feeds.parse_items(payload, "demo", config(id="id", detail=True), TODAY, detail=detail)
        self.assertEqual(row["end"], "")
        cfg = config(id="id", detail=True, posted_period=True, detail_replace=["mid=a", "mid=b"])
        row, = feeds.parse_items(payload, "demo", cfg, TODAY, detail=detail)
        self.assertEqual((row["start"], row["end"]), ("2026-12-14", "2026-12-31"))
        self.assertIn("mid=b", opened[-1])
        self.assertIn("mid=a", row["official_url"])
        self.assertEqual(feeds.posted_period("사업기간 2027-01-01 ~ 2027-12-31"), ("", ""))

    def test_listed_notice_turns_closed_when_deadline_is_found(self):
        payload = channel(item("2027년 노인 지원사업 수행기관 모집", "https://example.org/n?id=1"))
        cfg = config(id="id", detail=True)
        detail = lambda url: "접수기간 2026.11.20 ~ 2026.11.30"
        self.assertEqual(feeds.parse_items(payload, "demo", cfg, TODAY, detail=detail), [])
        known = {("demo", "1"): {"start": "", "end": ""}}
        row, = feeds.parse_items(payload, "demo", cfg, TODAY, known, detail=detail)
        self.assertEqual(row["end"], "2026-11-30")

    def test_old_unknown_posts_are_skipped(self):
        payload = channel(item("2027년 노인 지원사업 수행기관 모집", "https://example.org/n?id=1",
                               posted="Mon, 26 Oct 2026 09:00:00 +0900"))
        self.assertEqual(feeds.parse_items(payload, "demo", config(id="id"), TODAY), [])

    def test_rejects_dtd_but_allows_html_inside_cdata(self):
        html = item("2027년 노인 지원사업 수행기관 모집", "https://example.org/n?id=1",
                    description="<!DOCTYPE html><p>본문</p>")
        self.assertEqual(len(feeds.parse_items(channel(html), "demo", config(id="id"), TODAY)), 1)
        with self.assertRaises(ValueError):
            feeds.parse_items(b'<!DOCTYPE rss [<!ENTITY x "y">]><rss/>', "demo", config(), TODAY)

    def test_detail_respects_robots(self):
        calls = []

        def opener(url, accept=""):
            calls.append(url)
            return "접수기간 2026.12.01 ~ 2026.12.20".encode(), "utf-8"

        self.assertEqual(feeds.detail_text("https://example.org/n", FakeRobots(False), opener), "")
        self.assertEqual(calls, [])
        self.assertIn("접수기간", feeds.detail_text("https://example.org/n", FakeRobots(True), opener))


class SnapshotTest(unittest.TestCase):
    def row(self, source_id, end="", checked="2026-12-15", source="demo"):
        return {"source": source, "source_id": source_id, "title": "t", "organization": "o",
                "fields": "아동", "eligibility": "", "regions": "", "amount": "", "start": "",
                "end": end, "official_url": f"https://example.org/{source_id}", "apply_url": "",
                "checked_on": checked, "conditions": "", "ad_reviewed": ""}

    def test_prunes_old_rows_and_keeps_failed_sources(self):
        self.assertTrue(stale(self.row("a", end="2026-11-10"), TODAY))
        self.assertFalse(stale(self.row("a", end="2026-11-20"), TODAY))
        self.assertTrue(stale(self.row("a", checked="2026-10-30"), TODAY))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "snapshot.json"
            kept = self.row("k", source="other")
            path.write_text(json.dumps({"notices": [kept, self.row("old", end="2026-10-01")],
                                        "last_success": {"other": "2026-12-14T08:17:00+09:00"}}))
            now = datetime(2026, 12, 15, 8, 17, tzinfo=KST)
            save(path, {"demo": [self.row("new")]}, now)
            stored = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(sorted(row["source_id"] for row in stored["notices"]), ["k", "new"])
            self.assertEqual(stored["last_success"]["other"], "2026-12-14T08:17:00+09:00")
            self.assertEqual(stored["last_success"]["demo"], now.isoformat())

    def test_first_listing_date_survives_later_collections(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "snapshot.json"
            old = {**self.row("seen", checked="2026-12-12"), "added_on": "2026-12-10"}
            legacy = self.row("legacy", checked="2026-12-13")  # 이 기능 전에 저장된 공고
            path.write_text(json.dumps({"notices": [old, legacy], "last_success": {}}))
            now = datetime(2026, 12, 15, 8, 17, tzinfo=KST)
            save(path, {"demo": [self.row("seen"), self.row("legacy"), self.row("fresh")]}, now)
            stored = {row["source_id"]: row for row in json.loads(path.read_text(encoding="utf-8"))["notices"]}
            self.assertEqual(stored["seen"]["added_on"], "2026-12-10")
            self.assertEqual(stored["legacy"]["added_on"], "2026-12-13")
            self.assertEqual(stored["fresh"]["added_on"], "2026-12-15")


if __name__ == "__main__":
    unittest.main()
