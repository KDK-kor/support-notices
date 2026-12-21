import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from catalog import merge_rows, normalize, stable_id, title_key


def notice(source, source_id, title, organization="보건복지부", end="", **extra):
    return normalize({"source": source, "source_id": source_id, "title": title,
                      "organization": organization, "fields": extra.pop("fields", "노인"), "end": end,
                      "official_url": f"https://{source}.example.org/n?id={source_id}",
                      "checked_on": "2026-12-15", **extra})


class MergeTest(unittest.TestCase):
    def test_title_key_ignores_prefixes_and_spacing(self):
        self.assertEqual(title_key("[공고] 2027년도 입양인 상봉 지원사업 공모 안내"),
                         title_key("2027년 입양인 상봉 지원사업 공모"))
        self.assertEqual(title_key("(수정)2027년 청년세대 성별균형 문화확산 사업 수행기관 모집 공고"),
                         title_key("2027년 청년세대 성별균형 문화확산 사업 수행기관 모집"))
        self.assertNotEqual(title_key("2027년 노인실명예방 사업"), title_key("2027년 노인 무릎 수술 사업"))

    def test_api_and_rss_copies_become_one_notice(self):
        rss = notice("mohw", "1492886", "2027년도 노인실명예방 사업 수행기관 재공모")
        api = notice("bojo", "B1", "2027년 노인실명예방 사업 수행기관 재공모", end="2026-12-28",
                     start="2026-12-11")
        merged, = merge_rows([rss, api])
        self.assertEqual(merged["id"], stable_id(("mohw", "1492886")))  # 먼저 있던 공유 주소 유지
        self.assertEqual(merged["source"], "bojo")                       # 마감일이 있는 쪽을 씀
        self.assertEqual(merged["end"], "2026-12-28")

    def test_manual_csv_wins_and_borrows_missing_values(self):
        api = notice("bojo", "B2", "2027년 지역아동센터 프로그램 지원사업 공모", end="2027-01-10",
                     fields="아동")
        csv = notice("jeonju", "77", "2027년 지역아동센터 프로그램 지원사업 공모 안내", organization="전주시",
                     eligibility="전주 소재 지역아동센터", fields="아동|사회복지")
        merged, = merge_rows([api, csv], {("jeonju", "77")})
        self.assertEqual(merged["source"], "jeonju")
        self.assertEqual(merged["eligibility"], "전주 소재 지역아동센터")
        self.assertEqual(merged["end"], "2027-01-10")
        self.assertEqual(merged["fields"], "아동|사회복지")

    def test_same_title_from_different_places_stays_apart(self):
        first = notice("gunsan", "1", "2027년 경로당 프로그램 지원사업 공모", organization="군산시",
                       end="2027-01-05")
        second = notice("jeonju", "2", "2027년 경로당 프로그램 지원사업 공모", organization="전주시",
                        end="2027-01-20")
        self.assertEqual(len(merge_rows([first, second])), 2)

    def test_same_source_correction_still_replaces(self):
        original = notice("seoul", "9", "장애인 자립생활주택 운영사업자 모집", end="2026-12-17")
        corrected = notice("seoul", "9", "장애인 자립생활주택 운영사업자 모집", end="2026-12-24")
        merged, = merge_rows([original, corrected])
        self.assertEqual(merged["end"], "2026-12-24")


    def test_gunsan_region_becomes_jeonbuk(self):
        row = notice("gunsan", "9", "군산 경로당 지원", regions="군산|전북")
        self.assertEqual(row["regions"], "전북")


if __name__ == "__main__":
    unittest.main()
