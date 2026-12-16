import sys
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from build import check_size, contest_detail, sitemap_xml, static_cards, status_for
from catalog import KST
from contests import FIELDS, card_data, hub, keep, normalize, read_contests

NOW = datetime(2026, 12, 16, 9, 0, tzinfo=KST)


def contest(**changes):
    return normalize({"contest_id": "sample-1", "title": "가상 영상 공모전", "organization": "가상 재단",
                      "fields": "영상·영화|IT·AI", "audience": "청소년|성인", "prize": "총상금 100만 원",
                      "start": "2026-12-01", "end": "2027-01-05T18:00", "official_url": "https://example.org/c/1",
                      "checked_on": "2026-12-16", **changes})


class ContestTest(unittest.TestCase):
    def test_rejects_unknown_values(self):
        for changes in ({"fields": "없는 분야"}, {"audience": "아무나"}, {"official_url": "http://example.org"},
                        {"start": "2027-02-01"}, {"welfare": "y"}, {"contest_id": "한글"}):
            with self.assertRaises(ValueError):
                contest(**changes)

    def test_same_address_or_id_is_rejected(self):
        line = "{},제목,주최,사진,누구나,,,,,{},,,2026-12-16,\n"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "contests.csv"
            path.write_text(",".join(FIELDS) + "\n" + line.format("a", "https://example.org/1?utm_source=x")
                            + line.format("b", "https://example.org/1"), encoding="utf-8")
            with self.assertRaises(ValueError):
                read_contests(path)

    def test_old_contests_are_dropped(self):
        today = date(2026, 12, 16)
        self.assertTrue(keep(contest(), today))
        self.assertTrue(keep(contest(end=""), today))
        self.assertTrue(keep(contest(start="", end="2026-10-17"), today))
        self.assertFalse(keep(contest(start="", end="2026-10-16"), today))

    def test_pages_link_to_contest_folder(self):
        row = contest(title="<b>공모전</b>")
        cards = static_cards([row], NOW, "../")
        self.assertIn(f'href="../contests/{row["id"]}/"', cards)
        self.assertNotIn("<b>공모전", cards + contest_detail(row))
        self.assertIn("https://example.org/c/1", contest_detail(row))
        self.assertNotIn("official_url", card_data(row))
        self.assertIn(f"/contests/{row['id']}/", sitemap_xml("https://a.kr", [row], "2026-12-16"))

    def test_open_without_start_date(self):
        self.assertEqual(status_for(contest(start=""), NOW), "open")
        self.assertEqual(status_for(contest(start="", end=""), NOW), "unknown")
        self.assertEqual(status_for(contest(start="2026-12-20"), NOW), "soon")

    def test_hub_shows_only_fields_in_use(self):
        page = hub([contest()], "", "")
        self.assertIn('data-field="영상·영화"', page)
        self.assertNotIn('data-field="사진"', page)

    def test_published_file_is_valid(self):
        self.assertTrue(read_contests(Path(__file__).resolve().parents[1] / "data" / "contests.csv"))

    def test_size_is_measured(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.txt").write_bytes(b"0" * 1024 ** 2)
            self.assertAlmostEqual(check_size(Path(folder)), 1.0)


if __name__ == "__main__":
    unittest.main()
