import json
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from catalog import KST, ROOT, merge_rows, normalize, read_csv
from collect import parse_feed, request_dates, update


def rss(end="20261212", title="장애아동 돌봄 지원사업 수행기관 모집", summary="사회복지법인을 지원합니다."):
    return f"""<rss version="2.0"><channel><title>기업마당 지원사업정보</title>
      <item><pblancNm>{title}</pblancNm><pblancId>PBLN_SAMPLE</pblancId>
      <jrsdInsttNm>가상 기관</jrsdInsttNm>
      <pblancUrl>/web/view.do?pblancId=PBLN_SAMPLE</pblancUrl>
      <rceptEngnHmpgUrl>https://example.org/apply</rceptEngnHmpgUrl>
      <reqstDt>20261210 ~ {end}</reqstDt><hashTags>전북,서울</hashTags>
      <bsnsSumryCn>&lt;p&gt;{summary}&lt;/p&gt;</bsnsSumryCn>
      </item></channel></rss>""".encode()


class CollectionTest(unittest.TestCase):
    def test_rss_maps_only_confirmed_fields(self):
        row, = parse_feed(rss(), "2026-12-10")
        self.assertEqual(row["fields"], "장애인|아동")
        self.assertEqual(row["regions"], "")
        self.assertEqual(row["eligibility"], "")
        self.assertEqual(row["amount"], "")
        self.assertEqual(row["start"], "2026-12-10")
        self.assertEqual(row["end"], "2026-12-12")
        self.assertEqual(row["apply_url"], "https://example.org/apply")
        self.assertEqual(parse_feed(rss(title="장애아동 돌봄 지원사업 선정 결과"), "2026-12-10"), [])

    def test_expanded_welfare_fields(self):
        row, = parse_feed(rss(title="다문화 어르신 디지털 교육 지원사업 공모"), "2026-12-10")
        self.assertEqual(row["fields"], "노인|다문화|디지털·IT")
        # 일반 기업 대상 IT 공고는 기관 조건이 없어 제외한다.
        self.assertEqual(parse_feed(rss(title="AI 소프트웨어 기업 지원사업 공고",
                                        summary="중소기업의 기술개발을 지원합니다."), "2026-12-10"), [])

    def test_unknown_dates_and_status_boundaries(self):
        self.assertEqual(request_dates("20261210 ~ 모집완료시"), ("", ""))
        self.assertEqual(request_dates("2026-12-10 18:00 ~ 2026-12-10 09:00"), ("", ""))
        self.assertEqual(request_dates("2026-12-10 09:00 ~ 2026-12-10 18:00"),
                         ("2026-12-10T09:00", "2026-12-10T18:00"))

    def test_upsert_and_preserve_last_success_on_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "snapshot.json"
            path.write_text('{"notices": [], "last_success": {}}')
            first = datetime(2026, 12, 10, 8, 17, tzinfo=KST)
            second = first.replace(day=11)
            self.assertEqual(update(path, "fake-key", first, lambda _: rss()), 1)
            self.assertEqual(update(path, "fake-key", second, lambda _: rss("20261218")), 1)
            stored = json.loads(path.read_bytes())
            self.assertEqual(len(stored["notices"]), 1)
            self.assertEqual(stored["notices"][0]["end"], "2026-12-18")
            self.assertEqual(stored["last_success"]["bizinfo"], second.isoformat())
            previous = path.read_bytes()
            with self.assertRaises(ValueError):
                update(path, "fake-key", second, lambda _: b"<error/>")
            self.assertEqual(path.read_bytes(), previous)

            def outage(_):
                raise TimeoutError

            with self.assertRaises(TimeoutError):
                update(path, "fake-key", second, outage)
            self.assertEqual(path.read_bytes(), previous)

    def test_csv_override_and_stable_detail(self):
        original = next(read_csv(ROOT / "data" / "notices.csv"))
        corrected = normalize({**original, "end": "2026-12-24",
                               "official_url": original["official_url"] + "&utm_source=test"})
        before, = merge_rows([original])
        after, = merge_rows([original, corrected])
        same_url, = merge_rows([original, {**corrected, "source_id": "alias"}])
        self.assertEqual(after["end"], "2026-12-24")
        self.assertEqual(before["id"], after["id"])
        self.assertEqual(before["id"], same_url["id"])


if __name__ == "__main__":
    unittest.main()
