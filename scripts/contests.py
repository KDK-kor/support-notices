"""공모전 데이터(data/contests.csv) 형식과 공모전 목록 화면.

지원사업·공모사업은 기관이 신청하고, 공모전은 주로 개인·팀이 작품을 낸다.
섞이면 찾기 어려우므로 파일도 화면(/contests/)도 따로 둔다.
"""
import csv
import hashlib
import html
import re
from datetime import date

from catalog import date_value, official_url, url_identity

FIELDS = (
    "contest_id", "title", "organization", "fields", "audience", "eligibility", "prize",
    "start", "end", "official_url", "summary", "welfare", "checked_on", "added_on",
)
TOPICS = (
    "기획·아이디어", "영상·영화", "사진", "디자인·캐릭터", "웹툰·만화", "글·문학", "이름·표어",
    "미술·공예", "음악·공연", "광고·마케팅", "IT·AI", "논문·과학", "건축·공간", "기타",
)
# "누구나"는 나이·신분 제한이 없는 공모전이다. 나이 제한이 있으면 해당하는 대상을 모두 적는다.
AUDIENCES = ("누구나", "어린이", "청소년", "대학생", "성인", "기관·단체")
# 마감 뒤 이 기간이 지난 공모전은 화면을 만들지 않는다(사이트 크기가 계속 늘지 않게).
KEEP_DAYS = 60


def normalize(raw):
    row = {key: str(raw.get(key) or "").strip() for key in FIELDS}
    for key in ("contest_id", "title", "organization", "fields", "official_url", "checked_on"):
        if not row[key]:
            raise ValueError(f"{key} 값은 필수입니다.")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", row["contest_id"]):
        raise ValueError("contest_id는 영문 소문자, 숫자, 하이픈을 사용하세요.")
    for key, options in (("fields", TOPICS), ("audience", AUDIENCES)):
        values = [part.strip() for part in row[key].split("|") if part.strip()]
        if any(part not in options for part in values):
            raise ValueError(f"{key} 값은 {', '.join(options)} 중에서 골라 주세요.")
        row[key] = "|".join(dict.fromkeys(values))
    row["official_url"] = official_url(row["official_url"])
    for key in ("start", "end"):
        if row[key]:
            date_value(row[key])
    if row["start"] and row["end"] and row["start"] > (row["end"] if "T" in row["end"] else row["end"] + "T23:59"):
        raise ValueError("접수 마감이 시작보다 앞섭니다.")
    row["added_on"] = row["added_on"] or row["checked_on"]
    for key in ("checked_on", "added_on"):
        if date.fromisoformat(row[key]).isoformat() != row[key]:
            raise ValueError(f"{key}는 YYYY-MM-DD 형식입니다.")
    if row["welfare"] not in ("", "yes"):
        raise ValueError("welfare는 비워 두거나 yes를 입력하세요.")
    # 공고 카드·달력 코드를 함께 쓰기 위한 값.
    digest = hashlib.sha256(row["contest_id"].encode()).hexdigest()[:12]
    return {**row, "id": f"c-{digest}", "path": "contests", "regions": "", "amount": row["prize"]}


def read_contests(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if reader.fieldnames != list(FIELDS):
            raise ValueError(f"{path.name}: CSV 머리글을 확인하세요.")
        rows, seen = [], set()
        for raw in reader:
            if None in raw or None in raw.values():
                raise ValueError(f"{path.name}:{reader.line_num}: 열 개수가 맞지 않습니다.")
            try:
                row = normalize(raw)
                for key in (row["contest_id"], url_identity(row["official_url"])):
                    if key in seen:
                        raise ValueError(f"이미 등록된 공모전입니다 ({key}).")
                    seen.add(key)
            except ValueError as error:
                raise ValueError(f"{path.name}:{reader.line_num}: {error}") from error
            rows.append(row)
    return rows


def keep(row, today):
    """아직 안 끝났거나 끝난 지 얼마 안 된 공모전."""
    return not row["end"] or (today - date.fromisoformat(row["end"][:10])).days <= KEEP_DAYS


def card_data(row):
    """목록 화면에 넣는 값. 크기를 줄이려고 검색과 카드에 쓰는 것만 남긴다."""
    return {key: row[key] for key in (
        "id", "path", "title", "organization", "fields", "audience", "eligibility", "regions", "amount",
        "start", "end", "welfare", "checked_on", "added_on")}


def hub(rows, cards, scripts, partner=""):
    """공모전 목록. rows는 마감되지 않은 공모전, cards는 미리 그린 카드 HTML."""
    esc = html.escape
    counts = {name: sum(name in row["fields"].split("|") for row in rows) for name in TOPICS}
    topics = '<button type="button" class="topic" data-field="" aria-pressed="true">전체</button>' + "".join(
        f'<button type="button" class="topic" data-field="{esc(name)}" aria-pressed="false">{esc(name)}</button>'
        for name in TOPICS if counts[name])
    audiences = '<option value="">참가 대상 전체</option>' + "".join(
        f'<option value="{esc(name)}">{esc(name)}</option>' for name in AUDIENCES if name != "누구나")
    return f"""
<main id="main" class="frame content">
<div class="page-head">
<h1>공모전 모아보기</h1>
<p>영상·디자인·글·아이디어 등 개인이나 팀이 참가하는 공모전이에요. 주최 측 안내를 확인한 것만 올려요. 지금 참가할 수 있는 공모전 <strong id="open-count">{len(rows)}건</strong></p>
</div>
<form id="filters" class="filters" role="search" aria-label="공모전 검색">
<div class="search-field"><label class="sr-only" for="search">공모전 검색</label><span class="search-icon" aria-hidden="true"></span><input id="search" type="search" placeholder="공모전 이름, 주최, 참가 자격으로 검색" autocomplete="off"></div>
<div class="filter-bar">
<label class="sr-only" for="audience">참가 대상</label><select id="audience" class="pill-select">{audiences}</select>
<button type="button" id="urgent" class="toggle" aria-pressed="false">마감 임박</button>
<button type="button" id="welfare" class="toggle" aria-pressed="false">복지·공익 주제</button>
<button type="button" id="saved-only" class="toggle" aria-pressed="false">찜한 공모전 <span id="saved-count"></span></button>
<button class="toggle reset" type="reset">초기화</button>
<label class="sr-only" for="sort">정렬</label><select id="sort" class="pill-select sort"><option value="deadline">마감 임박순</option><option value="recent">최근 등록순</option></select>
</div>
<div class="topic-bar topic-wrap" id="topics" role="group" aria-label="공모전 분야"><span class="topic-label">분야</span>{topics}</div>
</form>
<section class="results" aria-labelledby="results-title">
<h2 id="results-title" class="result-count">공모전 <span id="result-count" aria-live="polite">{len(rows)}건</span></h2>
<div id="results">{cards}</div>
</section>
{partner}
<p class="contest-note">참가 전에 주최 측 안내에서 작품 저작권, 상금 지급 조건, 참가비가 있는지 꼭 확인하세요.</p>
</main>
{scripts}
"""
