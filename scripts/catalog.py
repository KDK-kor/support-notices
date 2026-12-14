"""공고 CSV와 자동 수집 데이터가 함께 사용하는 형식."""
import csv
import hashlib
import json
import re
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
KST = timezone(timedelta(hours=9))
FIELDS = (
    "source", "source_id", "title", "organization", "fields", "eligibility",
    "regions", "amount", "start", "end", "official_url", "apply_url",
    "checked_on", "conditions", "ad_reviewed",
)
TOPICS = (
    "사회복지", "청소년", "장애인", "아동", "노인", "가족·여성",
    "다문화", "문화예술", "디지털·IT", "지역공동체",
)
REGIONS = (
    "전국", "서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종",
    "경기", "강원", "충북", "충남", "전북", "군산", "전남", "경북", "경남", "제주",
)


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
    if row["ad_reviewed"] not in ("", "yes"):
        raise ValueError("ad_reviewed는 비워 두거나 yes를 입력하세요.")
    return row


def notice_key(row):
    return row["source"], row["source_id"]


def merge_rows(rows):
    """같은 출처 ID 또는 동일한 공식 링크를 합치고 처음의 공유 주소를 보존한다."""
    result = {}
    aliases = {}
    urls = {}
    for row in rows:
        key = notice_key(row)
        url = url_identity(row["official_url"])
        canonical = aliases.get(key) or urls.get(url) or key
        aliases[key] = canonical
        urls[url] = canonical
        result[canonical] = {**row, "id": stable_id(canonical)}
    return list(result.values())


def stable_id(key):
    return f"{key[0]}-{hashlib.sha256(json.dumps(key).encode()).hexdigest()[:16]}"
