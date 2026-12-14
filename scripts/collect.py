"""기업마당 공식 지원사업 RSS를 가져와 공개 가능한 공고 필드만 갱신한다."""
import json
import os
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode, urljoin, urlsplit
from urllib.request import Request, urlopen

from catalog import KST, ROOT, TOPICS, normalize, notice_key, official_url, read_json

BASE = "https://www.bizinfo.go.kr"
ENDPOINT = BASE + "/uss/rss/bizinfoApi.do"
SNAPSHOT = ROOT / "data" / "automatic.json"
MAX_BYTES = 24 * 1024 * 1024
TOPIC_WORDS = {
    "사회복지": ("사회복지", "복지시설", "통합돌봄", "사회서비스", "복지사업"),
    "청소년": ("청소년", "학교밖청소년"),
    "장애인": ("장애인", "장애아동", "발달장애", "장애청소년"),
    "아동": ("아동", "어린이", "지역아동센터", "다함께돌봄"),
    "노인": ("노인", "어르신", "고령자", "시니어", "경로당", "노인일자리"),
    "가족·여성": ("가족", "한부모", "여성", "경력단절", "아이돌봄", "출산", "보육"),
    "다문화": ("다문화", "이주민", "이주배경", "외국인주민", "결혼이민", "북한이탈", "탈북"),
    "문화예술": ("문화예술", "예술", "문화복지", "생활문화", "문화누리", "공연", "전시"),
    "디지털·IT": ("디지털", "정보화", "ICT", "인공지능", "AI", "소프트웨어", "정보통신", "스마트돌봄"),
    "지역공동체": ("지역공동체", "마을공동체", "공동체", "주민자치", "지역사회", "자원봉사", "사회적경제"),
}
INSTITUTIONS = re.compile(r"비영리|사회복지법인|복지시설|재단법인|사단법인|청소년(수련시설|기관)|"
                          r"지역아동센터|수행기관|수탁기관|운영기관|복지기관|사회복지기관|복지관|"
                          r"노인복지|시니어클럽|가족센터|다문화가족지원센터|문화예술단체|예술단체|"
                          r"민간단체|시민단체|자원봉사센터|마을공동체|공익활동|사회적협동조합")
PROGRAMS = re.compile(r"지원사업|지원\s*공모|공모사업|보조사업|배분사업|지원금|"
                      r"(수행|운영|수탁|제공)\s*기관.{0,18}(모집|공모|선정 공고)")
EXCLUDES = re.compile(r"채용|합격|선정\s*결과|심사\s*결과|행사\s*안내|참가자\s*모집|설명회|"
                      r"공모전|의견\s*수렴|입법예고|공고\s*취소|모집\s*취소")


class TextOnly(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def text_only(value):
    parser = TextOnly()
    parser.feed(value)
    parser.close()
    return " ".join(" ".join(parser.parts).split())


def request_dates(value):
    # Only use a complete and unambiguous range. Rolling or multiple deadlines remain unknown.
    dates = r"(\d{4})[-./]?(\d{2})[-./]?(\d{2})(?:[T ](\d{2}:\d{2}))?"
    match = re.fullmatch(dates + r"\s*[~～]\s*" + dates, value.strip())
    if not match:
        return "", ""

    def date_part(parts):
        year, month, day, time = parts
        return f"{year}-{month}-{day}" + ("T" + time if time else "")

    start, end = date_part(match.groups()[:4]), date_part(match.groups()[4:])
    try:
        latest = end if "T" in end else end + "T23:59"
        if datetime.fromisoformat(latest) < datetime.fromisoformat(start):
            return "", ""
    except ValueError:
        return "", ""
    return start, end


def parse_feed(payload, checked_on):
    # RSS supplied by the endpoint has no DTD or entity declarations.
    if re.search(br"<!\s*(DOCTYPE|ENTITY)\b", payload, flags=re.IGNORECASE):
        raise ValueError("RSS 문서 형식 오류")
    root = ET.fromstring(payload)
    channel = root.find("channel")
    if root.tag != "rss" or channel is None or "지원사업" not in (channel.findtext("title") or ""):
        raise ValueError("지원사업 RSS 응답이 아닙니다.")
    candidates = []
    for item in channel.findall("item"):
        def get(*keys):
            for key in keys:
                value = (item.findtext(key) or "").strip()
                if value:
                    return value
            return ""

        source_id = get("pblancId", "seq")
        title = text_only(get("pblancNm", "title"))
        notice = get("pblancUrl", "link")
        if not source_id or not title or not notice:
            raise ValueError("RSS 공고의 필수값이 누락되었습니다.")
        overview = text_only(get("bsnsSumryCn", "description"))
        audience = text_only(get("trgetNm"))
        scope = title + " " + overview + " " + audience
        fields = [topic for topic in TOPICS if any(word in title for word in TOPIC_WORDS[topic])]
        if not fields or EXCLUDES.search(title) or not PROGRAMS.search(title) or not INSTITUTIONS.search(scope):
            continue
        start, end = request_dates(get("reqstDt"))
        organization = text_only(get("jrsdInsttNm", "author", "excInsttNm"))
        if not organization:
            raise ValueError("RSS 공고의 주최 기관이 누락되었습니다.")
        notice = official_url(urljoin(BASE, notice))
        if urlsplit(notice).hostname not in {"www.bizinfo.go.kr", "bizinfo.go.kr"}:
            raise ValueError("RSS에 예상하지 못한 공고 도메인이 반환되었습니다.")
        apply = get("rceptEngnHmpgUrl")
        try:
            apply = official_url(apply) if apply else ""
        except ValueError:
            apply = ""
        # API hashtags describe indexing, so they do not establish applicant geography.
        candidates.append(normalize({
            "source": "bizinfo", "source_id": source_id, "title": title,
            "organization": organization, "fields": "|".join(fields),
            "start": start, "end": end, "official_url": notice, "apply_url": apply,
            "checked_on": checked_on,
        }))
    return candidates


def fetch(key):
    params = urlencode({"crtfcKey": key, "dataType": "rss", "searchCnt": "0"})
    request = Request(ENDPOINT + "?" + params, headers={
        "User-Agent": "SupportNotices/1.0", "Accept": "application/rss+xml, application/xml, text/xml",
    })
    with urlopen(request, timeout=45) as response:
        payload = response.read(MAX_BYTES + 1)
    if len(payload) > MAX_BYTES:
        raise ValueError("RSS 응답 크기 초과")
    return payload


def update(path, key, now, fetch_feed=fetch):
    fetched = parse_feed(fetch_feed(key), now.astimezone(KST).date().isoformat())
    previous = read_json(path)
    notices = {notice_key(row): row for row in previous["notices"]}
    notices.update({notice_key(row): row for row in fetched})
    snapshot = {
        "notices": list(notices.values()),
        "last_success": {**previous["last_success"], "bizinfo": now.astimezone(KST).isoformat()},
    }
    # A failed fetch or parser leaves the prior snapshot byte-for-byte intact.
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as file:
        temp_path = Path(file.name)
        try:
            json.dump(snapshot, file, indent=2, ensure_ascii=False)
            file.write("\n")
            file.close()
            temp_path.replace(path)
        finally:
            temp_path.unlink(missing_ok=True)
    return len(fetched)


def main():
    key = os.getenv("BIZINFO_API_KEY", "").strip()
    if not key:
        print("기업마당 인증키가 없어 수집을 건너뜁니다. 기존 공고를 사용합니다.")
        return 0
    try:
        count = update(SNAPSHOT, key, datetime.now(KST).replace(microsecond=0))
    except (OSError, ValueError, ET.ParseError) as error:
        # URL and response body may contain the key. Report only the exception type/status.
        print(f"기업마당 수집 실패 ({type(error).__name__}). 기존 공고와 성공 시각을 유지합니다.",
              file=sys.stderr)
        return 1
    print(f"기업마당 수집 성공 · 이 사이트의 조건에 맞는 공고 {count}건")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
