"""기업마당 API, 국고보조사업 공모 API, 기관 RSS를 가져와 공개 가능한 공고 필드만 갱신한다."""
import json
import os
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode, urljoin, urlsplit
from urllib.request import Request, urlopen

from catalog import KST, ROOT, normalize, notice_key, official_url, read_json
import feeds
import moef
from rules import EXCLUDES, INSTITUTIONS, PROGRAMS, text_only, topics_in

BASE = "https://www.bizinfo.go.kr"
ENDPOINT = BASE + "/uss/rss/bizinfoApi.do"
SNAPSHOT = ROOT / "data" / "automatic.json"
MAX_BYTES = 24 * 1024 * 1024
SOURCES = ROOT / "data" / "sources.json"
KEEP_CLOSED_DAYS = 30
KEEP_UNKNOWN_DAYS = 45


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
        fields = topics_in(title)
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


def stale(row, today):
    """마감 뒤 30일이 지났거나, 마감일을 모르는 채로 45일 넘게 다시 확인되지 않은 공고."""
    if row["end"]:
        return date.fromisoformat(row["end"][:10]) < today - timedelta(days=KEEP_CLOSED_DAYS)
    return date.fromisoformat(row["checked_on"]) < today - timedelta(days=KEEP_UNKNOWN_DAYS)


def save(path, results, now):
    """성공한 출처의 공고만 덮어쓰고 성공 시각을 남긴다. 실패한 출처의 기존 공고는 그대로 둔다."""
    previous = read_json(path)
    notices = {notice_key(row): row for row in previous["notices"]}
    today = now.astimezone(KST).date()
    for rows in results.values():
        for row in rows:
            key = notice_key(row)
            # 처음 올라온 날은 한 번 정하면 바꾸지 않는다. 새 공고는 오늘, 예전 공고는 기존 값.
            previous_row = notices.get(key)
            if previous_row:
                first = previous_row.get("added_on") or previous_row["checked_on"]
            else:
                first = today.isoformat()
            notices[key] = {**row, "added_on": first}
    stamp = now.astimezone(KST).isoformat()
    snapshot = {
        "notices": [row for row in notices.values() if not stale(row, today)],
        "last_success": {**previous["last_success"], **{source: stamp for source in results}},
    }
    # 쓰기 도중 실패해도 기존 파일은 그대로 남는다.
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as file:
        temp_path = Path(file.name)
        try:
            json.dump(snapshot, file, indent=2, ensure_ascii=False)
            file.write("\n")
            file.close()
            temp_path.replace(path)
        finally:
            temp_path.unlink(missing_ok=True)


def update(path, key, now, fetch_feed=fetch):
    fetched = parse_feed(fetch_feed(key), now.astimezone(KST).date().isoformat())
    save(path, {"bizinfo": fetched}, now)
    return len(fetched)


def main():
    now = datetime.now(KST).replace(microsecond=0)
    today = now.date()
    results, failures = {}, []
    key = os.getenv("BIZINFO_API_KEY", "").strip()
    if key:
        try:
            results["bizinfo"] = parse_feed(fetch(key), today.isoformat())
        except (OSError, ValueError, ET.ParseError) as error:
            # URL and response body may contain the key. Report only the exception type/status.
            failures.append(f"기업마당({type(error).__name__})")
    else:
        print("기업마당 인증키가 없어 기업마당 수집은 건너뜁니다.")

    key = os.getenv("DATA_GO_KR_API_KEY", "").strip()
    if key:
        try:
            results["bojo"] = moef.collect(key, today)
        except (OSError, ValueError) as error:
            # 요청 주소에 인증키가 들어 있으므로 예외 종류와 결과 코드만 남긴다.
            detail = str(error) if isinstance(error, moef.ApiError) else ""
            failures.append(f"국고보조사업 공모({type(error).__name__}{' ' + detail if detail else ''})")
    else:
        print("공공데이터포털 인증키가 없어 국고보조사업 공모 수집은 건너뜁니다.")

    known = {notice_key(row): row for row in read_json(SNAPSHOT)["notices"]}
    robots = feeds.Robots()
    for code, config in read_json(SOURCES).items():
        if not config.get("feed"):
            continue
        try:
            results[code] = feeds.collect(code, config, today, known, robots=robots)
        except (OSError, ValueError, ET.ParseError) as error:
            failures.append(f"{config['name']}({type(error).__name__})")

    if results:
        save(SNAPSHOT, results, now)
    for code, rows in results.items():
        print(f"수집 성공 · {code} · 조건에 맞는 공고 {len(rows)}건")
    if failures:
        print("수집 실패 · " + ", ".join(failures) + " · 해당 출처는 기존 공고를 유지합니다.", file=sys.stderr)
    # 한 곳이라도 성공하면 저장한 결과를 배포한다. 시도한 곳이 모두 실패했을 때만 실패로 알린다.
    return 0 if results or not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
