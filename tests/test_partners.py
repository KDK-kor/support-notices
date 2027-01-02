import json
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import pages
import partners

CONFIG = json.loads((ROOT / "data" / "partners.json").read_text(encoding="utf-8"))


def ad(**changes):
    return {"id": "x", "places": ["home"], "title": "가 & 나", "text": "설명", "button": "신청",
            "url": "https://poery.me/abc", "end": "2027-01-30", "mobile_only": True, **changes}


class PartnersTest(unittest.TestCase):
    def test_shown_until_last_day_only_when_enabled(self):
        config = {"enabled": True, "ads": [ad()]}
        self.assertEqual(len(partners.pick(config, "home", date(2027, 1, 30))), 1)
        self.assertEqual(partners.pick(config, "home", date(2027, 1, 31)), [])
        self.assertEqual(partners.pick(config, "guide", date(2027, 1, 30)), [])
        self.assertEqual(partners.pick({**config, "enabled": False}, "home", date(2027, 1, 2)), [])

    def test_card_is_labelled_and_escaped(self):
        body = partners.html(ad())
        for must in ("<strong>광고</strong>", 'rel="sponsored', "가 &amp; 나", "mobile-only"):
            self.assertIn(must, body)

    def test_required_note_only_where_campaign_asks(self):
        self.assertIn('<strong>광고</strong></p>', partners.html(ad()))
        elihigh = next(item for item in CONFIG["ads"] if item["id"] == "elihigh")
        self.assertIn("일정액의 수수료를 제공받을 수 있습니다.", partners.html(elihigh))
        self.assertIn("10일", elihigh["title"] + elihigh["text"])

    def test_bad_link_is_rejected(self):
        with self.assertRaises(ValueError):
            partners.check(ad(url="https://example.com/abc"))

    def test_saved_ads_follow_campaign_rules(self):
        for item in CONFIG["ads"]:
            partners.check(item)
        adjuster = next(item for item in CONFIG["ads"] if item["id"] == "loss-adjuster")
        words = adjuster["title"] + adjuster["text"]
        self.assertIn("합격시 수강료 환불", words)
        for banned in ("취업", "무료", "공짜", "전액", "정부지원", "국비", "교재"):
            self.assertNotIn(banned, words)

    def test_policies_name_tenping(self):
        self.assertIn("텐핑", pages.privacy("복지공모 모아", {}))
        self.assertIn("텐핑", pages.terms("복지공모 모아", {}))


if __name__ == "__main__":
    unittest.main()
