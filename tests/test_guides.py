import sys
import unittest
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import guides
import pages


class ContactPagesTest(unittest.TestCase):
    SETTINGS = {"contact_email": "help@example.org"}

    def test_contact_page_has_prefilled_mail_per_topic(self):
        body = pages.contact("복지공모 모아", self.SETTINGS)
        for key, name, _, _ in pages.CONTACT_TOPICS:
            self.assertIn(f'id="{key}"', body)
            self.assertIn(f"{name} 메일 보내기", body)
        self.assertIn("mailto:help@example.org?subject=", body)
        self.assertIn("신청·자격·선정 결과 문의는 받지 않아요", body)
        self.assertNotIn("mailto:", pages.contact("복지공모 모아", {}))

    def test_fix_request_names_the_notice(self):
        link = pages.fix_request("복지공모 모아", "help@example.org", "노인 돌봄 & 공모", "https://x.org/notices/a/")
        self.assertTrue(link.startswith("mailto:help@example.org?subject="))
        self.assertNotIn(" ", link)
        text = unquote(link)
        self.assertIn("정보 수정 요청: 노인 돌봄 & 공모", text)
        self.assertIn("https://x.org/notices/a/", text)

    def test_email_check(self):
        self.assertTrue(pages.valid_email("a.b@example.co.kr"))
        for bad in ("", "a@b", "a b@example.org", '"><x@example.org'):
            self.assertFalse(pages.valid_email(bad), bad)

    def test_privacy_explains_mail_inquiries_only_when_email_is_set(self):
        with_mail = pages.privacy("복지공모 모아", self.SETTINGS)
        self.assertIn("문의 메일을 보내는 경우", with_mail)
        self.assertIn("개인정보 보호책임자", with_mail)
        self.assertNotIn("문의 메일을 보내는 경우", pages.privacy("복지공모 모아", {}))

    def test_terms_and_safety(self):
        terms = pages.terms("복지공모 모아", self.SETTINGS)
        for must in ("제1조", "공식 공고가 우선", "저작권", "광고", "대한민국", pages.TERMS_DATE):
            self.assertIn(must, terms)
        safety = pages.safety("복지공모 모아", self.SETTINGS)
        for must in ("비용도 요구하지 않아요", "go.kr", "112", "118", "1398"):
            self.assertIn(must, safety)


class GuidesTest(unittest.TestCase):
    def test_guides_have_unique_slugs_and_enough_text(self):
        slugs = [guide["slug"] for guide in guides.GUIDES]
        self.assertEqual(len(slugs), len(set(slugs)))
        self.assertGreaterEqual(len(slugs), 5)
        for guide in guides.GUIDES:
            body = guides.article(guide, "복지공모 모아")
            self.assertNotIn("{site}", body)
            self.assertGreater(len(guide["body"]), 1000, guide["slug"])
            for other in slugs:
                if other != guide["slug"]:
                    self.assertIn(f'href="../{other}/"', body)

    def test_index_links_every_guide(self):
        body = guides.index("복지공모 모아")
        for guide in guides.GUIDES:
            self.assertIn(f'href="{guide["slug"]}/"', body)
        self.assertNotIn("{site}", body)


if __name__ == "__main__":
    unittest.main()
