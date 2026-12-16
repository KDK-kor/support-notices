import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import pages


class InfoPagesTest(unittest.TestCase):
    def test_privacy_covers_adsense_requirements(self):
        body = pages.privacy("복지공모 모아", {})
        for must in ("쿠키", "Google", "adssettings.google.com", "policies.google.com/technologies/ads",
                     "localStorage", "개인정보침해신고센터", pages.POLICY_DATE):
            self.assertIn(must, body)
        self.assertNotIn("공고 제보 양식", body)  # 제보 양식이 없으면 그 항목도 없음

    def test_contact_from_settings_is_escaped(self):
        settings = {"contact_email": "a@example.org", "report_url": "https://forms.example/x?a=1&b=2"}
        body = pages.privacy("복지공모 모아", settings)
        self.assertIn('href="mailto:a@example.org"', body)
        self.assertIn("a=1&amp;b=2", body)
        self.assertIn("6. 공고 제보 양식", body)
        about = pages.about("복지공모 모아", settings, 51)
        self.assertIn("51곳", about)
        self.assertIn("<h2>문의</h2>", about)
        self.assertNotIn("<h2>문의</h2>", pages.about("복지공모 모아", {}, 51))


if __name__ == "__main__":
    unittest.main()
