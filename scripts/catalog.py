"""공고 CSV와 자동 수집 데이터가 함께 사용하는 형식."""
import csv
import hashlib
import json
import re
import unicodedata
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
KST = timezone(timedelta(hours=9))
FIELDS = (
    "source", "source_id", "title", "organization", "fields", "eligibility",
    "regions", "amount", "start", "end", "official_url", "apply_url",
    "checked_on", "conditions", "ad_reviewed", "added_on", "end_note",
)
TOPICS = (
    "사회복지", "청소년", "장애인", "아동", "노인", "가족·여성",
    "다문화", "문화예술", "디지털·IT", "지역공동체", "고용·일자리",
)
REGIONS = (
    "전국", "서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종",
    "경기", "강원", "충북", "충남", "전북", "전남", "경북", "경남", "제주",
)
# 예전에 따로 두었던 지역 이름은 시·도로 바꿔 받는다(군산은 전북).
REGION_ALIASES = {"군산": "전북"}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if reader.fieldnames != list(FIELDS):
            raise ValueError(f"{path.name}: CSV 머리글을 확인하세요.")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}:{reader.line_num}: 열 개수가 맞지 않습니다.")
            try:
                yield normalize(row)
            except ValueError as error:
                raise ValueError(f"{path.name}:{reader.line_num}: {error}") from error


def official_url(value):
    url = urlsplit(value.strip())
    if (url.scheme != "https" or not url.hostname or url.username or url.password
            or any(c.isspace() or ord(c) < 32 for c in value) or "\\" in value):
        raise ValueError("공식 사이트의 https 주소를 입력하세요.")
    return url.geturl()


def url_identity(value):
    url = urlsplit(value)
    pairs = [(key, val) for key, val in parse_qsl(url.query, keep_blank_values=True)
             if not key.lower().startswith("utm_") and key.lower() not in {"fbclid", "gclid"}]
    return urlunsplit((url.scheme, url.netloc.lower(), url.path.rstrip("/"),
                       urlencode(sorted(pairs)), ""))


def date_value(value):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(T\d{2}:\d{2})?", value):
        raise ValueError(f"날짜 형식을 확인하세요 ({value}).")
    datetime.fromisoformat(value)
    return value


def normalize(raw):
    row = {key: str(raw.get(key) or "").strip() for key in FIELDS}
    for key in ("source", "source_id", "title", "organization", "official_url", "checked_on"):
        if not row[key]:
            raise ValueError(f"{key} 값은 필수입니다.")
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", row["source"]):
        raise ValueError("source는 영문 소문자, 숫자, 하이픈, 밑줄을 사용하세요.")
    for key, options in (("fields", TOPICS), ("regions", REGIONS)):
        values = [part.strip() for part in row[key].split("|") if part.strip()]
        if key == "regions":
            values = [REGION_ALIASES.get(part, part) for part in values]
        if any(part not in options for part in values):
            raise ValueError(f"{key} 값은 {', '.join(options)} 중에서 골라 주세요.")
        row[key] = "|".join(dict.fromkeys(values))
    if not row["fields"]:
        raise ValueError("사업 분야를 한 개 이상 지정하세요.")
    for key in ("official_url", "apply_url"):
        if row[key]:
            row[key] = official_url(row[key])
    for key in ("start", "end"):
        if row[key]:
            date_value(row[key])
    if row["start"] and row["end"]:
        if row["start"] > (row["end"] if "T" in row["end"] else row["end"] + "T23:59"):
            raise ValueError("접수 마감이 시작보다 앞섭니다.")
    if date.fromisoformat(row["checked_on"]).isoformat() != row["checked_on"]:
        raise ValueError("마지막 확인일은 YYYY-MM-DD 형식입니다.")
    # added_on: 이 사이트에 처음 올라온 날. 비어 있으면 마지막 확인일을 쓴다("NEW" 표시 기준).
    if row["added_on"] and date.fromisoformat(row["added_on"]).isoformat() != row["added_on"]:
        raise ValueError("처음 등록일은 YYYY-MM-DD 형식입니다.")
    row["added_on"] = row["added_on"] or row["checked_on"]
    if row["ad_reviewed"] not in ("", "yes"):
        raise ValueError("ad_reviewed는 비워 두거나 yes를 입력하세요.")
    # end_note: 정해진 마감일이 없는 공고의 안내(예: 모집이 차면 마감). 카드에 그대로 나온다.
    if row["end"]:
        row["end_note"] = ""
    if len(row["end_note"]) > 20:
        raise ValueError("end_note는 20자 안으로 적어 주세요.")
    return row


def notice_key(row):
    return row["source"], row["source_id"]


# 제목 비교에서 빼는 말: 말머리, (수정)·(재공고) 같은 표시, "공고", "안내", "년도"의 "도".
TITLE_NOISE = re.compile(r"\[[^\]]{0,10}\]|\((수정|정정|연장|변경|재공고|추가)\)|공고문?|안내|알림")
FILL = ("eligibility", "regions", "amount", "start", "end", "apply_url", "conditions")


def title_key(title):
    """띄어쓰기·문장부호·말머리가 달라도 같은 공고면 같은 값이 나오게 줄인 제목."""
    text = TITLE_NOISE.sub("", unicodedata.normalize("NFKC", title).lower()).replace("년도", "년")
    return re.sub(r"[^0-9a-z가-힣]", "", text)


def same_notice(left, right):
    """제목이 같고, 기관이 같거나 마감일이 겹치면(한쪽이 모르면 겹친 것으로 본다) 같은 공고다."""
    if title_key(left["title"]) != title_key(right["title"]):
        return False
    if left["organization"] == right["organization"]:
        return True
    return not left["end"] or not right["end"] or left["end"][:10] == right["end"][:10]


def richness(row, manual):
    """여럿 중 화면에 쓸 공고: 직접 확인한 CSV > 마감일 있는 것 > 정보가 많은 것."""
    return (notice_key(row) in manual, bool(row["end"]), sum(bool(row[key]) for key in FILL))


def merge_rows(rows, manual=()):
    """같은 공고를 하나로 합친다. 처음 본 공고의 공유 주소(id)는 바뀌지 않는다.

    - 같은 출처 ID나 같은 공식 링크: 뒤의 행(CSV 정정)이 앞의 행을 그대로 대신한다.
    - 출처가 달라도 제목이 같은 공고(API·RSS·CSV에 함께 있는 공고): 더 믿을 만한 행을 쓰고
      그 행에 없는 마감일·자격 같은 값은 다른 행에서 채운다.
    manual은 사람이 확인해 CSV에 넣은 공고의 (출처, 출처 ID) 목록이다.
    """
    result = {}
    aliases = {}
    urls = {}
    for row in rows:
        key = notice_key(row)
        url = url_identity(row["official_url"])
        canonical = aliases.get(key) or urls.get(url)
        if canonical:
            aliases[key] = canonical
            urls[url] = canonical
            result[canonical] = {**row, "id": stable_id(canonical)}
            continue
        canonical = next((other for other, kept in result.items() if same_notice(kept, row)), None)
        aliases[key] = urls[url] = canonical or key
        if not canonical:
            result[key] = {**row, "id": stable_id(key)}
            continue
        kept = result[canonical]
        better, other = (row, kept) if richness(row, manual) > richness(kept, manual) else (kept, row)
        merged = {**better, "id": stable_id(canonical)}
        for field in FILL:
            if not merged[field] and other[field]:
                merged[field] = other[field]
        if field_start_after_end(merged):
            merged["start"] = better["start"] if not field_start_after_end(better) else ""
        merged["fields"] = "|".join(dict.fromkeys(better["fields"].split("|") + other["fields"].split("|")))
        merged["added_on"] = min(filter(None, (kept.get("added_on"), row.get("added_on"))), default="")
        result[canonical] = merged
    return list(result.values())


def field_start_after_end(row):
    return bool(row["start"] and row["end"]
                and row["start"] > (row["end"] if "T" in row["end"] else row["end"] + "T23:59"))


def stable_id(key):
    return f"{key[0]}-{hashlib.sha256(json.dumps(key).encode()).hexdigest()[:16]}"
