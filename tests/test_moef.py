import json
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import moef

TODAY = date(2026, 12, 15)
LINK = "https://www.bojo.go.kr/bojo.do?popShareUrl=/ia/getIA005100Popup.do?&nttId=777&pid=POPUP"


def item(**changes):
    row = {
        "PBLANC_NM": "2027년 노인맞춤돌봄서비스 수행기관 공모", "JRSD_NM": "보건복지부",
        "DDTLBZ_NM": "노인맞춤돌봄서비스", "SPORT_TRGET_CN": "사회복지법인, 비영리법인",
        "RCEPT_BEGIN_DE": "20261210", "RCEPT_END_DE": "20261231", "PBLANC_POPUP_URL": LINK,
        "CTPRVN_NM": "전북특별자치도", "SPORT_BGAMT": "1000000000",
    }
    row.update(changes)
    return row


def page(rows, total=None, code="00"):
    return json.dumps({"response": {"header": {"resultCode": code, "resultMsg": "OK"}, "body": {
        "items": {"item": rows}, "totalCount": len(rows) if total is None else total,
        "pageNo": 1, "numOfRows": 1000}}}).encode()


class MoefTest(unittest.TestCase):
    def test_title_decides_when_target_only_points_to_attachment(self):
        vague = item(PBLANC_NM="2027년 장애인 문화예술 지원사업 공모", SPORT_TRGET_CN="※ 첨부된 공고문 확인")
        self.assertEqual(len(moef.parse([vague], TODAY, "2026-12-15")), 1)
        person = item(PBLANC_NM="2027년 장애인 문화예술 지원사업 공모",
                      SPORT_TRGET_CN="만 19세 이상 등록 장애인 개인 예술인으로서 활동 실적이 있는 사람")
        self.assertEqual(moef.parse([person], TODAY, "2026-12-15"), [])

    def test_keeps_only_confirmed_fields(self):
        row, = moef.parse([item()], TODAY, "2026-12-15")
        self.assertEqual(row["source"], "bojo")
        self.assertEqual(row["source_id"], "777")
        self.assertEqual(row["fields"], "노인")
        self.assertEqual((row["start"], row["end"]), ("2026-12-10", "2026-12-31"))
        self.assertEqual(row["official_url"], LINK)
        # 시도명·예산·지원대상은 신청 자격 근거가 아니므로 저장하지 않는다.
        self.assertEqual((row["regions"], row["amount"], row["eligibility"]), ("", "", ""))

    def test_cdata_values(self):
        # 실제 응답은 값마다 <![CDATA[...]]>로 감싸여 온다.
        wrapped = {key: f"<![CDATA[{value}]]>" for key, value in item().items()}
        row, = moef.parse([wrapped], TODAY, "2026-12-15")
        self.assertEqual((row["source_id"], row["title"], row["official_url"]),
                         ("777", "2027년 노인맞춤돌봄서비스 수행기관 공모", LINK))

    def test_merges_rows_of_one_notice(self):
        rows = moef.parse([item(), item(CTPRVN_NM="서울특별시", PBLANC_NM="2027년 노인맞춤돌봄서비스 수행기관 공모")],
                          TODAY, "2026-12-15")
        self.assertEqual(len(rows), 1)

    def test_filters(self):
        # 지자체만 신청하는 공모, 마감된 공모, 결과 발표, 분야가 없는 공모, 다른 도메인 링크는 제외
        for changes in ({"SPORT_TRGET_CN": "광역자치단체", "PBLANC_NM": "2027년 노인 여가 지원사업 공모"},{"RCEPT_END_DE": "20261201"},
                        {"PBLANC_NM": "노인맞춤돌봄서비스 수행기관 선정 결과"},
                        {"PBLANC_NM": "도로 정비 공모", "DDTLBZ_NM": "도로"},
                        {"PBLANC_POPUP_URL": "https://example.org/x?nttId=1"}):
            self.assertEqual(moef.parse([item(**changes)], TODAY, "2026-12-15"), [], changes)

    def test_relative_link_and_fallback_id(self):
        row, = moef.parse([item(PBLANC_POPUP_URL="/ia/view.do?x=1")], TODAY, "2026-12-15")
        self.assertEqual(row["official_url"], "https://www.bojo.go.kr/ia/view.do?x=1")
        self.assertTrue(row["source_id"].startswith("moef-"))

    def test_unknown_end_kept_only_while_fresh(self):
        self.assertEqual(len(moef.parse([item(RCEPT_END_DE="", RCEPT_BEGIN_DE="2026-12-01")], TODAY, "2026-12-15")), 1)
        self.assertEqual(moef.parse([item(RCEPT_END_DE="", RCEPT_BEGIN_DE="20260901")], TODAY, "2026-12-15"), [])

    def test_dates(self):
        self.assertEqual(moef.day("2026-12-31 18:00:00"), "2026-12-31T18:00")
        self.assertEqual(moef.day("20261231235900"), "2026-12-31")
        self.assertEqual(moef.day("상시"), "")

    def test_paging_and_errors(self):
        calls = []

        def fetch(key, year, number, word):
            calls.append((key, year, number, word))
            if word != "공모":
                return page([])
            # 전체 1,500행이면 두 쪽을 받는다.
            return page([item()] if number == 1 else [item(PBLANC_POPUP_URL=LINK.replace("777", "778"))], total=1500)

        rows = moef.collect("a%2Bb", TODAY, fetch, log=lambda _: None)
        self.assertEqual(len(rows), 2)
        self.assertEqual(calls[0][0], "a+b")
        self.assertEqual([c[1:3] for c in calls if c[3] == "공모"], [(2026, 1), (2026, 2), (2027, 1), (2027, 2)])
        self.assertEqual(len(calls), 2 * len(moef.WORDS) + 2)

        single = json.dumps({"response": {"header": {"resultCode": "00"}, "body": {
            "items": {"item": item()}, "totalCount": 1}}}).encode()
        self.assertEqual(len(moef.items(single)[0]), 1)
        with self.assertRaisesRegex(moef.ApiError, "30"):
            moef.items(b"<OpenAPI_ServiceResponse><cmmMsgHeader><returnReasonCode>30</returnReasonCode>"
                       b"</cmmMsgHeader></OpenAPI_ServiceResponse>")
        with self.assertRaises(moef.ApiError):
            moef.items(page([], code="99"))


if __name__ == "__main__":
    unittest.main()
