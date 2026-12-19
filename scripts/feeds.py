"""기관 RSS에서 기관·단체가 신청하는 공모·지원사업만 골라낸다.

본문은 저장하지 않는다. 제목, 공식 링크, 접수 기간(날짜)만 쓴다. 접수 기간이 RSS에 없으면
robots.txt가 허용하는 공식 상세 페이지에서 날짜만 읽는다.
"""
import re
import time
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from email.utils import parsedate_to_datetime
from urllib import robotparser
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from catalog import KST, normalize, official_url
from rules import EXCLUDES, INSTITUTIONS, PROGRAMS, text_only, topics_in

USER_AGENT = "SupportNotices/1.0 (+https://bokjigongmo.kr/)"
MAX_BYTES = 5 * 1024 * 1024
DETAIL_LIMIT = 10        # 출처 하나당 하루에 여는 상세 페이지 수
OLDEST_DAYS = 90         # 이보다 오래된 RSS 글은 보지 않는다
FRESH_DAYS = 45          # 마감일을 모르는 공고는 게시 후 이 기간만 둔다
SUMMARY_CHARS = 2000     # RSS 요약에서 읽는 글자 수(저장하지 않고 선별·날짜 찾기에만 쓴다)
CONTENT = "{http://purl.org/rss/1.0/modules/content/}encoded"
PREFIX = re.compile(r"^\s*\[(공고|안내|모집|공지|공모)\]\s*")

# 날짜: 2026. 12. 14 / 2026-12-14 / 2026년 12월 14일 / (연도 생략) 12. 24
DATE = re.compile(r"(?:(20\d{2})\s*(?:[./-]|년)\s*)?(\d{1,2})\s*(?:[./-]|월)\s*(\d{1,2})(?!\d)\s*일?")
# 날짜 바로 뒤의 시각: .(월) 18시 / 17:00 / 오후5시
CLOCK = re.compile(r"\s*\.?\s*(?:\([^)]{1,4}\)\s*)?(?:(오전|오후)\s*)?(\d{1,2})\s*(?::\s*(\d{2})|시)")
PERIOD_WORDS = re.compile(r"(접수|신청|공모|모집|제출)\s*(기간|기한|일정|마감)|마감\s*일(자|시)?")
# 부처 게시판 표의 "기간" 칸(2026-12-11 ~ 2026-12-18). 사업 기간과 헷갈리지 않게 출처마다 켠다.
POSTED_PERIOD = re.compile(r"(?:^|\s)기간\s+(20\d{2}-\d{2}-\d{2})\s*~\s*(20\d{2}-\d{2}-\d{2})(?!\d)")
DEADLINE_AFTER = re.compile(DATE.pattern + r"\s*\.?\s*(?:\([^)]{1,4}\)\s*)?(?:접수\s*)?마감")


def dates_in(text, today):
    """글 안의 날짜를 (날짜, 시각, 시작 위치, 끝 위치)로 돌려준다. 연도가 없으면 앞 날짜의 연도를 쓴다."""
    found = []
    year = None
    for match in DATE.finditer(text):
        written, month, day = match.groups()
        if written:
            year = int(written)
        try:
            value = date(year or today.year, int(month), int(day))
        except ValueError:
            continue
        if year is None and value < today - timedelta(days=180):
            value = value.replace(year=value.year + 1)
        clock = CLOCK.match(text, match.end())
        stamp = None
        if clock:
            hour, minute = int(clock[2]), int(clock[3] or 0)
            if clock[1] == "오후" and hour < 12:
                hour += 12
            if hour < 24 and minute < 60:
                stamp = f"{hour:02d}:{minute:02d}"
        found.append((value, stamp, match.start(), match.end()))
    return found


def period(text, today):
    """'접수기간', '신청기간', '마감일' 같은 말 뒤의 날짜로 접수 시작·마감을 찾는다. 못 찾으면 빈 값."""
    single = None
    for word in PERIOD_WORDS.finditer(text):
        window = text[word.end(): word.end() + 90]
        found = dates_in(window, today)
        if len(found) >= 2 and re.search(r"[~～∼]", window[found[0][3]:found[1][2]]):
            start, end = found[0], found[1]
            if start[0] <= end[0]:
                return start[0].isoformat(), stamp(end)
        if found and single is None:
            single = found[0]
    if single is None:
        match = DEADLINE_AFTER.search(text)
        if match:
            found = dates_in(match.group(0), today)
            single = found[0] if found else None
    return ("", stamp(single)) if single else ("", "")


def posted_period(text):
    """게시판 표의 "기간" 칸. 공고문에 적힌 접수 기간과 같은 것을 확인한 출처에만 쓴다."""
    match = POSTED_PERIOD.search(text)
    if not match:
        return "", ""
    try:
        start, end = (date.fromisoformat(value) for value in match.groups())
    except ValueError:
        return "", ""
    return (start.isoformat(), end.isoformat()) if start <= end else ("", "")


def stamp(item):
    value, clock = item[0], item[1]
    return value.isoformat() + (f"T{clock}" if clock else "")


def sensible(start, end, today):
    """터무니없는 날짜(1년 넘게 지난 것·먼 미래)는 버린다."""
    if not end:
        return "", ""
    day = date.fromisoformat(end[:10])
    if not today - timedelta(days=400) <= day <= today + timedelta(days=400):
        return "", ""
    return start, end


def posted_on(item):
    raw = (item.findtext("pubDate") or item.findtext("{http://purl.org/dc/elements/1.1/}date") or "").strip()
    if not raw:
        return None
    try:
        return parsedate_to_datetime(raw).astimezone(KST).date()
    except (TypeError, ValueError):
        match = re.match(r"(\d{4})-(\d{2})-(\d{2})", raw)
        if match:
            return date(*map(int, match.groups()))
        # 행정안전부처럼 한글로 적은 날짜: "금, 18 12월 2026 18:54:53 KST"
        match = re.search(r"(\d{1,2})\s+(\d{1,2})월\s+(20\d{2})", raw)
        try:
            return date(int(match[3]), int(match[2]), int(match[1])) if match else None
        except ValueError:
            return None


def notice_link(raw, feed):
    """상대 주소·세션 ID·주소 끝(#view/번호)을 정리해 공식 https 주소로 만든다."""
    link = urljoin(feed.get("base") or feed["url"], (raw or "").strip())
    parts = urlsplit(link)
    path = re.sub(r";jsessionid=[^/?#]*", "", parts.path, flags=re.IGNORECASE)
    query = parts.query
    view = re.fullmatch(r"view/(\d+)", parts.fragment)
    if view and feed.get("fragment_id") and not query:
        query = urlencode({feed["fragment_id"]: view[1]})
    return official_url(urlunsplit(("https", parts.netloc, path, query, "")))


def notice_id(link, feed):
    parts = urlsplit(link)
    params = dict(parse_qsl(parts.query))
    if feed.get("id") and params.get(feed["id"]):
        return params[feed["id"]]
    number = re.match(r"/(\d+)(/|$)", parts.path)
    return number[1] if number else parts.path.rstrip("/") + ("?" + parts.query if parts.query else "")


def fetch(url, accept="application/rss+xml, application/xml, text/xml"):
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
    with urlopen(request, timeout=30) as response:
        payload = response.read(MAX_BYTES + 1)
        charset = response.headers.get_content_charset()
    if len(payload) > MAX_BYTES:
        raise ValueError("응답 크기 초과")
    return payload, charset


class Robots:
    """사이트별 robots.txt를 한 번만 읽고, 이 수집기의 이름으로 열어도 되는지 판단한다."""

    def __init__(self, reader=None):
        self.cache = {}
        self.reader = reader or self.read

    @staticmethod
    def read(origin):
        parser = robotparser.RobotFileParser(origin + "/robots.txt")
        parser.read()
        return parser

    def allowed(self, url):
        parts = urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        if origin not in self.cache:
            try:
                self.cache[origin] = self.reader(origin)
            except OSError:
                self.cache[origin] = None
        parser = self.cache[origin]
        return bool(parser) and parser.can_fetch(USER_AGENT, url)


def detail_text(url, robots, opener=fetch):
    if not robots.allowed(url):
        return ""
    payload, charset = opener(url, accept="text/html")
    for encoding in filter(None, (charset, "utf-8", "euc-kr")):
        try:
            return text_only(payload.decode(encoding))
        except (UnicodeDecodeError, LookupError):
            continue
    return ""


def parse_items(payload, code, config, today, known=None, detail=None):
    """RSS 문서에서 조건에 맞는 공고 행을 만든다. detail(url)은 상세 페이지 글자를 돌려주는 함수."""
    # 외부 개체(DTD)를 쓰는 문서는 열지 않는다. 글 본문(CDATA) 안의 HTML은 검사에서 뺀다.
    bare = re.sub(br"<!\[CDATA\[.*?\]\]>", b"", payload, flags=re.DOTALL)
    if re.search(br"<!\s*(DOCTYPE|ENTITY)\b", bare, flags=re.IGNORECASE):
        raise ValueError("RSS 문서 형식 오류")
    root = ET.fromstring(payload)
    if root.tag != "rss":
        raise ValueError("RSS 문서가 아닙니다.")
    feed = config["feed"]
    known = known or {}
    budget = DETAIL_LIMIT if feed.get("detail") and detail else 0
    rows = {}
    for item in root.iter("item"):
        title = PREFIX.sub("", text_only(item.findtext("title")))
        raw_link = item.findtext("link") or item.findtext("guid")
        if not title or not raw_link:
            continue
        posted = posted_on(item)
        if posted and posted < today - timedelta(days=OLDEST_DAYS):
            continue
        summary = text_only(item.findtext("description") or item.findtext(CONTENT))[:SUMMARY_CHARS]
        fields = topics_in(title) or list(feed.get("fields", []))
        if not fields or EXCLUDES.search(title) or not PROGRAMS.search(title):
            continue
        if not feed.get("trusted") and not INSTITUTIONS.search(title + " " + summary):
            continue
        try:
            link = notice_link(raw_link, feed)
        except ValueError:
            continue
        source_id = notice_id(link, feed)
        start, end = sensible(*period(title + " " + summary, today), today)
        previous = known.get((code, source_id))
        if not end and previous and previous.get("end"):
            start, end = previous["start"], previous["end"]
        elif not end and budget:
            budget -= 1
            try:
                text = detail(link.replace(*feed["detail_replace"]) if feed.get("detail_replace") else link)
                found = period(text, today)
                if not found[1] and feed.get("posted_period"):
                    found = posted_period(text)
                start, end = sensible(*found, today)
            except (OSError, ValueError):
                start, end = "", ""
        # 마감된 공고는 새로 받지 않는다. 이미 올라온 공고는 마감일을 채워 "마감"으로 바뀌게 한다.
        if end and end[:10] < today.isoformat() and not previous:
            continue
        if not end and posted and posted < today - timedelta(days=FRESH_DAYS):
            continue
        rows[source_id] = normalize({
            "source": code, "source_id": source_id, "title": title,
            "organization": feed.get("organization") or config["name"],
            "fields": "|".join(fields), "start": start, "end": end,
            "official_url": link, "checked_on": today.isoformat(),
        })
    return list(rows.values())


def collect(code, config, today, known=None, opener=fetch, robots=None, pause=1.0):
    """출처 하나의 RSS를 받아 공고 행을 돌려준다. 실패하면 예외를 그대로 올린다."""
    payload, _ = opener(config["feed"]["url"])
    robots = robots or Robots()

    def detail(url):
        time.sleep(pause)
        return detail_text(url, robots, opener)

    return parse_items(payload, code, config, today, known, detail)


def today_kst():
    return datetime.now(KST).date()
