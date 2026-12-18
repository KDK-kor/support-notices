"""기획예산처 국고보조사업 공모 OpenAPI(공공데이터포털)에서 기관 대상 공모만 골라낸다.

공고명, 소관 부처, 접수 기간, 공식 공고 링크만 저장한다. 지원대상·지원조건은 기관 대상인지
가려낼 때만 읽고 저장하지 않는다. 시도명은 신청 자격 지역의 근거가 아니어서 쓰지 않는다.
"""
import hashlib
import json
import os
import re
import time
from collections import Counter
from datetime import date, timedelta
from urllib.parse import parse_qsl, unquote, urlencode, urljoin, urlsplit
from urllib.request import Request, urlopen

from catalog import normalize, official_url
from rules import EXCLUDES, INSTITUTIONS, PROGRAMS, text_only, topics_in

ENDPOINT = "https://apis.data.go.kr/1051000/MoefOpenAPI2025/T_OPD_ASBS_PBNS_UNITY"
PORTAL = "https://www.bojo.go.kr"
HOSTS = {"www.bojo.go.kr", "bojo.go.kr"}
ROWS = 1000          # 한 번에 받을 수 있는 최대 건수
MAX_PAGES = 10       # 검색어 하나당 최대 페이지
# 전체 21만여 행 중 공고가 달린 행은 1할 남짓이다. 공고명 조건(부분 일치)으로 공모 표현이 든 공고만 받고
# 분야는 받은 뒤 고른다. 요청 한 번에 15초가량 걸려 검색어를 적게 둔다(분야 단어 58개로는 30분).
WORDS = ("공모", "모집", "기관", "지원사업")
MAX_BYTES = 32 * 1024 * 1024
FRESH_DAYS = 45      # 접수 마감을 모르는 공고는 공고 시작 후 이 기간만 둔다
DAY = re.compile(r"(\d{4})[-./]?(\d{2})[-./]?(\d{2})(?:[T ]?(\d{2}):?(\d{2}))?")


CDATA = re.compile(r"<!\[CDATA\[(.*?)\]\]>", re.S)


def raw(row, key):
    """값이 <![CDATA[...]]>로 감싸여 오므로 벗긴다."""
    return CDATA.sub(r"\1", str(row.get(key) or "")).strip()


class ApiError(ValueError):
    """응답 코드만 담는다. 응답 본문과 요청 주소에는 인증키가 들어 있을 수 있다."""


def day(value):
    """'20261215', '2026-12-15', '2026-12-15 18:00' 같은 값을 ISO 날짜로 바꾼다. 모르면 빈 값."""
    match = DAY.match((value or "").strip())
    if not match:
        return ""
    year, month, dd, hour, minute = match.groups()
    try:
        value = date(int(year), int(month), int(dd)).isoformat()
    except ValueError:
        return ""
    if hour and (hour, minute) not in (("00", "00"), ("23", "59")) and int(hour) < 24 and int(minute) < 60:
        value += f"T{hour}:{minute}"
    return value


def items(payload):
    """JSON 응답에서 공고 행과 전체 건수를 꺼낸다. 오류 응답이면 결과 코드만 알린다."""
    text = payload.decode("utf-8-sig", errors="replace").strip()
    if not text.startswith("{"):
        code = re.search(r"<(?:returnReasonCode|resultCode)>\s*([^<]{1,40})<", text)
        raise ApiError("API 오류 응답" + (f" {code.group(1).strip()}" if code else ""))
    data = json.loads(text)
    data = data.get("response", data)
    header = data.get("header") or {}
    code = str(header.get("resultCode", "00")).strip()
    if code not in ("00", "0", "000", "INFO-000"):
        raise ApiError(f"API 오류 응답 {code[:40]}")
    body = data.get("body") or {}
    found = body.get("items") or []
    if isinstance(found, dict):
        found = found.get("item") or []
    if isinstance(found, dict):
        found = [found]
    if not isinstance(found, list):
        raise ValueError("API 응답 형식 오류")
    try:
        total = int(body.get("totalCount") or 0)
    except (TypeError, ValueError):
        total = 0
    return [row for row in found if isinstance(row, dict)], total


def notice_link(value):
    """공고 팝업 주소를 보조금통합포털의 https 주소로 만든다. 다른 도메인은 받지 않는다."""
    value = (value or "").strip()
    if not value:
        return ""
    url = urlsplit(urljoin(PORTAL + "/", value))
    if url.hostname not in HOSTS:
        return ""
    try:
        return official_url(url._replace(scheme="https").geturl())
    except ValueError:
        return ""


def notice_id(link, row):
    """주소의 공고 번호(nttId)를 쓰고, 없으면 공고명·부처·공고일로 고정 ID를 만든다."""
    for key, value in parse_qsl(urlsplit(link).query + "&" + unquote(urlsplit(link).query)):
        if key.lower() in ("nttid", "pbancid", "pblancid") and re.fullmatch(r"[\w-]{1,64}", value):
            return value
    basis = "|".join(raw(row, key) for key in ("JRSD_NM", "PBLANC_NM", "PBLANC_BEGIN_DE"))
    return "moef-" + hashlib.sha256(basis.encode()).hexdigest()[:16]


def parse(rows, today, checked_on, why=None, samples=None):
    """같은 공고가 지역·보조사업별로 여러 행이므로 공고 하나로 합친다. why에 뺀 이유를 센다."""
    found = {}
    why = Counter() if why is None else why
    for row in rows:
        def get(key):
            return text_only(raw(row, key))

        title = get("PBLANC_NM")
        link = notice_link(raw(row, "PBLANC_POPUP_URL"))
        organization = get("JRSD_NM")
        if not title or not organization:
            why["공고명·부처 없음"] += 1
            continue
        if not link:
            why["공고 링크 없음·다른 도메인"] += 1
            continue
        if EXCLUDES.search(title):
            why["결과·행사 등 제외어"] += 1
            continue
        fields = topics_in(title) or topics_in(get("DDTLBZ_NM") + " " + get("DTLBZ_NM"))
        scope = " ".join((title, get("SPORT_TRGET_CN"), get("SPORT_CND_CN")))
        if not fields:
            why["분야 단어 없음"] += 1
            continue
        # 지원대상 칸에 "첨부된 공고문 확인"만 적힌 공고가 많다. 그때는 공고명이 기관 공모 표현이면 받는다.
        target = get("SPORT_TRGET_CN")
        unclear = not target or "공고문" in target or "첨부" in target
        if not INSTITUTIONS.search(scope) and not (unclear and PROGRAMS.search(title)):
            why["기관 대상 아님"] += 1
            if samples is not None and len(samples) < 5:
                samples.append(get("SPORT_TRGET_CN")[:60])
            continue
        start = day(get("RCEPT_BEGIN_DE")) or day(get("PBLANC_BEGIN_DE"))
        end = day(get("RCEPT_END_DE")) or day(get("PBLANC_END_DE"))
        if start and end and start > (end if "T" in end else end + "T23:59"):
            start, end = "", ""
        if end and date.fromisoformat(end[:10]) < today:
            why["마감 지남"] += 1
            continue
        if not end and (not start or date.fromisoformat(start[:10]) < today - timedelta(days=FRESH_DAYS)):
            why["날짜 모름·오래됨"] += 1
            continue
        why["통과"] += 1
        source_id = notice_id(link, row)
        notice = found.setdefault(source_id, {
            "source": "bojo", "source_id": source_id, "title": title, "organization": organization,
            "fields": [], "start": start, "end": end, "official_url": link, "checked_on": checked_on,
        })
        notice["fields"] += [field for field in fields if field not in notice["fields"]]
    return [normalize({**row, "fields": "|".join(row["fields"])}) for row in found.values()]


def fetch_page(key, year, page, word):
    params = urlencode({"serviceKey": key, "pageNo": page, "numOfRows": ROWS,
                        "resultType": "json", "bsnsyear": year, "pblanc_nm": word})
    request = Request(ENDPOINT + "?" + params, headers={
        "User-Agent": "SupportNotices/1.0", "Accept": "application/json"})
    for attempt in range(3):
        # 요청이 많아 한두 번의 연결 오류로 전체를 버리지 않도록 잠시 쉬었다 다시 시도한다.
        try:
            with urlopen(request, timeout=60) as response:
                payload = response.read(MAX_BYTES + 1)
            break
        except OSError:
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))
    if len(payload) > MAX_BYTES:
        raise ValueError("API 응답 크기 초과")
    return payload


def notice(message):
    """GitHub Actions에서는 로그인 없이 보이는 실행 요약에 남긴다."""
    print(("::notice title=국고보조사업 공모::" if os.getenv("GITHUB_ACTIONS") else "") + message)


def collect(key, today, fetch=fetch_page, log=notice):
    """올해와 내년 사업연도에서 공고명에 분야 단어가 든 공모를 받아 고른다. 12월에는 다음 해 공모가 먼저 나온다."""
    key = unquote(key.strip())  # 인코딩된 키를 넣어도 한 번만 인코딩되게 한다.
    rows, calls = [], 0
    for year in (today.year, today.year + 1):
        received = 0
        for word in WORDS:
            page = 1
            while page <= MAX_PAGES:
                found, total = items(fetch(key, year, page, word))
                calls += 1
                rows += found
                received += len(found)
                if not found or page * ROWS >= total:
                    break
                page += 1
        log(f"국고보조사업 공모 · {year}년도 {received}행")
    if rows:
        # 공개 데이터의 형식만 남긴다(인증키는 들어 있지 않다).
        sample = urlsplit(str(rows[0].get("PBLANC_POPUP_URL") or ""))
        hosts = Counter(urlsplit(raw(row, "PBLANC_POPUP_URL")).netloc or "(빈 값·상대)" for row in rows)
        log(f"국고보조사업 공모 · 링크 {dict(hosts.most_common(3))} 예 {sample.path} "
            f"변수 {sorted(k for k, _ in parse_qsl(sample.query))} · 접수마감 예 "
            f"{[raw(row, 'RCEPT_END_DE') for row in rows[:3]]} 공고종료 예 "
            f"{[raw(row, 'PBLANC_END_DE') for row in rows[:3]]}")
    why, samples = Counter(), []
    result = parse(rows, today, today.isoformat(), why, samples)
    log(f"국고보조사업 공모 · 요청 {calls}회 · 행 {len(rows)} → 공고 {len(result)}건 · {dict(why.most_common())} · 기관 대상 아님 예 {samples}")
    return result
