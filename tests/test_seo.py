import sys
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import json

from build import (APP, FEED_LIMIT, SITE_DESCRIPTION, STATIC_FILES, robots_txt, rss_xml, seo_head, site_url,
                   sitemap_xml, structured_data, verification_meta, web_manifest)
from catalog import KST


def notice(number, end="2026-12-31", checked="2026-12-10", title="아동 돌봄 지원사업 공모"):
    return {"id": f"csv-{number:016x}", "title": title, "organization": "가상 재단", "end": end,
            "eligibility": "", "checked_on": checked}


class SeoTest(unittest.TestCase):
    URL = "https://example.org"

    def test_site_url_accepts_only_plain_addresses(self):
        self.assertEqual(site_url("https://example.org/"), "https://example.org")
        self.assertEqual(site_url("https://user.github.io/support/"), "https://user.github.io/support")
        for bad in ("", "example.org", "javascript:alert(1)", 'https://a.org/"x', "https://a.org/<b>"):
            self.assertEqual(site_url(bad), "", bad)

    def test_verification_tags_need_valid_values(self):
        tags = verification_meta({"NAVER_SITE_VERIFICATION": "a" * 40, "GOOGLE_SITE_VERIFICATION": '"><x'})
        self.assertIn('name="naver-site-verification"', tags)
        self.assertNotIn("google-site-verification", tags)
        self.assertEqual(verification_meta({}), "")

    def test_head_tags_need_public_address(self):
        with_url = seo_head(self.URL, "notices/x/", "제목 & 기관", "설명")
        self.assertIn('<link rel="canonical" href="https://example.org/notices/x/">', with_url)
        self.assertIn('content="https://example.org/og-image.png"', with_url)
        self.assertIn("제목 &amp; 기관", with_url)
        without = seo_head("", "", "제목", "설명")
        self.assertNotIn("canonical", without)
        self.assertNotIn("og:image", without)

    def test_feed_skips_closed_and_keeps_latest(self):
        now = datetime(2026, 12, 14, 9, tzinfo=KST)
        rows = [notice(1, end="2026-12-13"), notice(2, end="2026-12-14T18:00", checked="2026-12-12"),
                notice(3, end="", checked="2026-12-11", title="R&D 아닌 공모")]
        rows += [notice(10 + i) for i in range(FEED_LIMIT + 5)]
        feed = rss_xml(self.URL, rows, now)
        self.assertNotIn(rows[0]["id"], feed)
        self.assertIn(rows[1]["id"], feed)
        self.assertIn("R&amp;D 아닌 공모", feed)
        self.assertEqual(feed.count("<item>"), FEED_LIMIT)
        self.assertLess(feed.index(rows[1]["id"]), feed.index(rows[2]["id"]))
        self.assertLess(feed.index(rows[2]["id"]), feed.index(rows[-1]["id"]))

    def test_sitemap_and_robots(self):
        rows = [notice(1)]
        sitemap = sitemap_xml(self.URL, rows, "2026-12-14")
        self.assertIn("<loc>https://example.org/</loc><lastmod>2026-12-14</lastmod>", sitemap)
        self.assertIn(f"<loc>https://example.org/notices/{rows[0]['id']}/</loc><lastmod>2026-12-10</lastmod>",
                      sitemap)
        self.assertIn("Sitemap: https://example.org/sitemap.xml", robots_txt(self.URL))
        self.assertNotIn("Sitemap", robots_txt(""))
        daum = "#DaumWebMasterTool:" + "a" * 64 + ":NL+/hHI9BCi+CkEzk7qTug=="
        self.assertTrue(robots_txt(self.URL, daum).startswith(daum + "\n"))
        self.assertNotIn("Daum", robots_txt(self.URL, "#DaumWebMasterTool:x\nDisallow: /"))

    def test_structured_data_names_site_and_logo(self):
        tag = structured_data(self.URL)
        data = json.loads(tag.split(">", 1)[1].rsplit("<", 1)[0])
        types = {item["@type"]: item for item in data["@graph"]}
        self.assertEqual(types["WebSite"]["name"], "복지공모 모아")
        self.assertEqual(types["Organization"]["logo"]["url"], "https://example.org/icon-512.png")
        self.assertEqual(structured_data(""), "")

    def test_brand_files_exist_and_manifest_points_to_them(self):
        for filename in STATIC_FILES:
            self.assertTrue((APP / filename).is_file(), filename)
        icons = [icon["src"] for icon in json.loads(web_manifest())["icons"]]
        self.assertTrue(all(src in STATIC_FILES for src in icons))
        self.assertLessEqual(len(SITE_DESCRIPTION), 120)


if __name__ == "__main__":
    unittest.main()
