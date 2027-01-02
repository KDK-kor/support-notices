"""CSV와 마지막 수집 결과로 공개용 정적 HTML을 생성한다."""
import argparse
import hashlib
import html
import json
import os
import re
import shutil
from datetime import date, datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import urlencode

import contests
import guides
import pages as info
import partners
from catalog import KST, REGIONS, ROOT, TOPICS, merge_rows, normalize, notice_key, read_csv, read_json

APP = ROOT / "app"
DATA = ROOT / "data"
UNKNOWN = "원문 확인"
SITE_NAME = "복지공모 모아"
# 홈 화면 제목: 검색 결과에 이름과 함께 사람들이 실제로 찾는 말이 보이게 한다.
HOME_TITLE = f"{SITE_NAME} | 사회복지기관·비영리단체 지원사업·공모사업 한곳에서"
# 검색 결과 제목 아래에 보이는 소개글. 구글은 대략 80~110자(한글)까지 보여 준다.
SITE_DESCRIPTION = ("사회복지기관·비영리단체를 위한 공모사업·지원사업 공고를 매일 모아 보여 줍니다. "
                    "아동·청소년·노인·장애인·다문화·지역공동체 분야를 마감일·지역별로 찾고 공식 공고로 바로 이동하세요.")
SITE_ALTERNATE_NAMES = ["복지공모모아", "bokjigongmo"]
THEME_COLOR = "#243b53"
# app/에서 그대로 복사하는 파일. 로고 원본은 logo.svg.
STATIC_FILES = ("site.css", "site.js", "favicon.ico", "favicon.png", "favicon.svg", "logo.svg",
                "apple-touch-icon.png", "icon-192.png", "icon-512.png", "icon-maskable.png", "og-image.png",
                "paperlogy-regular.woff2", "paperlogy-bold.woff2", "paperlogy-black.woff2",
                "paperlogy-regular-ext.woff2", "paperlogy-bold-ext.woff2", "paperlogy-black-ext.woff2", "paperlogy-OFL.txt")
BRAND_MARK = ('<svg class="brand-mark" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
              '<rect width="64" height="64" rx="14" fill="#243b53"/>'
              '<rect x="14" y="12" width="30" height="40" rx="4" fill="#fff"/>'
              '<rect x="20" y="22.25" width="18" height="3.5" rx="1.75" fill="#243b53"/>'
              '<rect x="20" y="29.25" width="18" height="3.5" rx="1.75" fill="#243b53"/>'
              '<rect x="20" y="36.25" width="11" height="3.5" rx="1.75" fill="#243b53"/>'
              '<circle cx="45" cy="17" r="8.5" fill="#f4845f" stroke="#243b53" stroke-width="3"/></svg>')
FEED_LIMIT = 50
# 분야·지역 페이지 아래에 흐리게 보여 줄 지난 공고: 마감 뒤 이 기간 안, 최근 마감순으로 최대 이 건수.
CLOSED_DAYS = 60
CLOSED_LIMIT = 24
NEW_DAYS = 3           # 처음 올라온 뒤 이 기간 동안 "NEW"로 표시
WEEK_DAYS = 7
FIELD_SLUGS = {
    "사회복지": "welfare", "청소년": "youth", "장애인": "disability", "아동": "children",
    "노인": "elderly", "가족·여성": "family-women", "다문화": "multicultural",
    "문화예술": "arts", "디지털·IT": "digital", "지역공동체": "community",
    "고용·일자리": "employment",
}
# 군산은 전북 페이지에 함께 보여 준다.
REGION_SLUGS = {
    "전국": "nationwide", "서울": "seoul", "부산": "busan", "대구": "daegu", "인천": "incheon",
    "광주": "gwangju", "대전": "daejeon", "울산": "ulsan", "세종": "sejong", "경기": "gyeonggi",
    "강원": "gangwon", "충북": "chungbuk", "충남": "chungnam", "전북": "jeonbuk", "전남": "jeonnam",
    "경북": "gyeongbuk", "경남": "gyeongnam", "제주": "jeju",
}
VERIFICATIONS = (("GOOGLE_SITE_VERIFICATION", "google-site-verification"),
                 ("NAVER_SITE_VERIFICATION", "naver-site-verification"))


def esc(value):
    return html.escape(value, quote=True)


def site_url(value):
    """공개 주소(https://도메인[/경로])만 받아 끝의 /를 뗀다. 형식이 틀리면 빈 값."""
    value = (value or "").strip().rstrip("/")
    pattern = r"https?://[A-Za-z0-9.-]+(:\d+)?(/[A-Za-z0-9_.~-]+)*"
    return value if re.fullmatch(pattern, value) else ""


def verification_meta(env):
    """검색엔진 소유 확인 태그. 값은 저장소 변수로만 받고 형식이 맞을 때만 넣는다."""
    tags = []
    for key, name in VERIFICATIONS:
        value = (env.get(key) or "").strip()
        if re.fullmatch(r"[A-Za-z0-9_-]{8,128}", value):
            tags.append(f'<meta name="{name}" content="{value}">')
    return "\n".join(tags)


def seo_head(url, path, title, description, kind="website"):
    """정식 주소, 공유 미리보기(OG), RSS 안내 태그. 공개 주소를 모르면 주소가 필요한 태그는 뺀다."""
    tags = [
        f'<meta property="og:type" content="{kind}">',
        f'<meta property="og:site_name" content="{SITE_NAME}">',
        '<meta property="og:locale" content="ko_KR">',
        f'<meta property="og:title" content="{esc(title)}">',
        f'<meta property="og:description" content="{esc(description)}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if url:
        full = f"{url}/{path}"
        tags = [f'<link rel="canonical" href="{esc(full)}">',
                f'<meta property="og:url" content="{esc(full)}">',
                f'<meta property="og:image" content="{esc(url)}/og-image.png">',
                '<meta property="og:image:width" content="1200">',
                '<meta property="og:image:height" content="630">',
                f'<link rel="alternate" type="application/rss+xml" title="{SITE_NAME} 새 공고" '
                f'href="{esc(url)}/rss.xml">'] + tags
    return "\n".join(tags)


def structured_data(url):
    """홈 화면용 구조화 데이터. 구글 검색 결과의 사이트 이름과 로고에 쓰인다."""
    if not url:
        return ""
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": f"{url}/#website", "url": f"{url}/", "name": SITE_NAME,
             "alternateName": SITE_ALTERNATE_NAMES, "description": SITE_DESCRIPTION, "inLanguage": "ko-KR",
             "publisher": {"@id": f"{url}/#organization"}},
            {"@type": "Organization", "@id": f"{url}/#organization", "name": SITE_NAME, "url": f"{url}/",
             "logo": {"@type": "ImageObject", "url": f"{url}/icon-512.png", "width": 512, "height": 512}},
        ],
    }
    body = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return f'<script type="application/ld+json">{body}</script>'


def web_manifest():
    """홈 화면에 추가할 때 쓰는 앱 정보."""
    return json.dumps({
        "id": "./", "name": SITE_NAME, "short_name": SITE_NAME, "description": SITE_DESCRIPTION, "lang": "ko",
        "start_url": "./", "scope": "./", "display": "standalone", "categories": ["productivity", "business"],
        "shortcuts": [{"name": "이번 주 마감", "url": "weekly/"}, {"name": "공모전", "url": "contests/"},
                      {"name": "찜한 공고", "url": "./?saved=1"}],
        "background_color": "#ffffff", "theme_color": THEME_COLOR,
        "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "icon-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
    }, ensure_ascii=False, indent=2) + "\n"


def service_worker(version):
    """오프라인에서도 마지막으로 본 화면이 열리게 하는 서비스 워커.
    페이지는 늘 새로 받아 오고(실패하면 저장본), CSS·JS·아이콘은 저장본을 먼저 쓴다.
    광고 등 다른 사이트 요청은 건드리지 않는다."""
    return f"""const CACHE = "bokji-{version}";
const CORE = ["./", "site.css?v={version}", "site.js?v={version}", "favicon.svg", "icon-192.png", "site.webmanifest"];

self.addEventListener("install", event => {{
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(CORE)).then(() => self.skipWaiting()));
}});

self.addEventListener("activate", event => {{
  event.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(key => key.startsWith("bokji-") && key !== CACHE).map(key => caches.delete(key))))
    .then(() => self.clients.claim()));
}});

self.addEventListener("fetch", event => {{
  const request = event.request;
  const url = new URL(request.url);
  if (request.method !== "GET" || url.origin !== self.location.origin) return;
  if (request.mode === "navigate") {{
    event.respondWith(fetch(request).then(response => {{
      if (response.ok) {{
        const copy = response.clone();
        caches.open(CACHE).then(cache => cache.put(request, copy));
      }}
      return response;
    }}).catch(() => caches.match(request, {{ ignoreSearch: true }})
      .then(saved => saved || caches.match(new URL("./", self.registration.scope).href))));
    return;
  }}
  event.respondWith(caches.match(request).then(saved => saved || fetch(request).then(response => {{
    if (response.ok && /[.](css|js|png|svg|ico|webmanifest|woff2)$/.test(url.pathname)) {{
      const copy = response.clone();
      caches.open(CACHE).then(cache => cache.put(request, copy));
    }}
    return response;
  }})));
}});
"""


def deadline_text(row):
    return row["end"].replace("T", " ") if row["end"] else row.get("end_note") or UNKNOWN


def detail_description(row):
    lead = f'{row["organization"]} · 접수 마감 {deadline_text(row)}.'
    return f'{lead} {row["eligibility"] or "신청 조건은 공식 공고에서 확인하세요."}'


def rss_xml(url, rows, now):
    """마감이 지나지 않은 공고를 최근 확인 순으로 최대 FEED_LIMIT건 담는다."""
    today = now.date().isoformat()
    live = [row for row in rows if not row["end"] or row["end"][:10] >= today]
    live.sort(key=lambda row: (row["checked_on"], row["id"]), reverse=True)
    items = []
    for row in live[:FEED_LIMIT]:
        link = esc(f'{url}/notices/{row["id"]}/')
        checked = datetime.fromisoformat(row["checked_on"]).replace(tzinfo=KST)
        items.append(
            f"<item><title>{esc(row['title'])}</title><link>{link}</link>"
            f'<guid isPermaLink="true">{link}</guid>'
            f"<description>{esc(detail_description(row))}</description>"
            f"<pubDate>{format_datetime(checked)}</pubDate></item>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
        f"<title>{SITE_NAME}</title><link>{esc(url)}/</link>"
        f"<description>{esc(SITE_DESCRIPTION)}</description><language>ko</language>"
        f"<lastBuildDate>{format_datetime(now)}</lastBuildDate>"
        + "".join(items) + "</channel></rss>\n")


def sitemap_xml(url, rows, today, pages=()):
    """홈, 모아보기 페이지(pages: 사이트 안 경로), 공고·공모전 상세 주소."""
    entries = [(f"{url}/", today)] + [(f"{url}/{path}", today) for path in pages] + [
        (f'{url}/{row.get("path", "notices")}/{row["id"]}/', row["checked_on"]) for row in rows]
    body = "".join(f"<url><loc>{esc(loc)}</loc><lastmod>{day}</lastmod></url>" for loc, day in entries)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n')


def robots_txt(url, daum=""):
    lines = []
    # 다음 웹마스터도구 소유 확인 줄(data/site.json의 daum_webmaster). 형식이 맞을 때만 넣는다.
    if re.fullmatch(r"#DaumWebMasterTool:[0-9a-f]{64}:[A-Za-z0-9+/=]{8,64}", daum):
        lines.append(daum)
    lines += ["User-agent: *", "Allow: /"]
    if url:
        lines.append(f"Sitemap: {url}/sitemap.xml")
    return "\n".join(lines) + "\n"


def asset_version():
    """CSS·JS 내용이 바뀌면 주소 끝의 ?v= 값도 바뀌어 브라우저가 옛 파일을 쓰지 않는다."""
    digest = hashlib.sha256()
    for filename in ("site.css", "site.js"):
        digest.update((APP / filename).read_bytes())
    return digest.hexdigest()[:10]


def page(title, description, body, base="./", verification="", page_id="", head="", report=""):
    version = asset_version()
    report_link = (f'<a class="footer-link" href="{esc(report)}" target="_blank" rel="noopener noreferrer">'
                   '놓친 공고 제보하기</a>' if report else "")
    verify = (f'<meta name="google-adsense-account" content="{verification}">'
              if verification else "")
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{esc(description)}">
{verify}
{head}
<title>{esc(title)}</title>
<meta name="theme-color" content="{THEME_COLOR}">
<link rel="icon" href="{base}favicon.ico" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="{base}favicon.svg">
<link rel="apple-touch-icon" href="{base}apple-touch-icon.png">
<link rel="manifest" href="{base}site.webmanifest">
<link rel="stylesheet" href="{base}site.css?v={version}">
<script defer src="{base}site.js?v={version}"></script>
</head>
<body data-page="{page_id}" data-base="{base}">
<a class="skip" href="#main">본문으로 이동</a>
<header class="site-header"><div class="frame header-inner">
<a class="brand" href="{base}">{BRAND_MARK}<span>{SITE_NAME}</span></a>
<nav class="site-nav" aria-label="주 메뉴"><a href="{base}"><span class="nav-long">지원·</span>공모사업</a><a href="{base}weekly/">이번 주 마감</a><a class="nav-contests" href="{base}contests/">공모전</a><a href="{base}guide/">가이드</a><a href="{base}?saved=1">찜한 공고</a><button type="button" id="install-app" class="install-app" hidden>앱 설치</button></nav>
</div></header>
{body}
<footer class="site-footer"><div class="frame"><strong>{SITE_NAME}</strong><p>신청과 문의는 각 주최 기관의 공식 공고를 확인해 주세요.</p>{report_link}<nav class="footer-nav" aria-label="사이트 안내"><a href="{base}about/">소개</a><a href="{base}guide/">실무 가이드</a><a href="{base}safety/">안전하게 이용하기</a><a href="{base}contact/">문의하기</a><a href="{base}terms/">이용약관</a><a href="{base}privacy/"><strong>개인정보처리방침</strong></a></nav></div></footer>
</body>
</html>
"""


def kst_time(value, end=False):
    """'2026-12-28' 또는 '2026-12-28T18:00'을 한국 시각으로. 마감일만 있으면 그날 23:59:59."""
    if "T" in value:
        return datetime.fromisoformat(value).replace(tzinfo=KST)
    day = datetime.fromisoformat(value).replace(tzinfo=KST)
    return day.replace(hour=23, minute=59, second=59) if end else day


def status_for(row, now):
    """site.js의 statusFor와 같은 규칙."""
    if not row["end"]:
        return "unknown"
    if now > kst_time(row["end"], end=True):
        return "closed"
    # 게시된 뒤에 올리므로 마감일만 알고 시작일을 모르면 접수 중으로 본다.
    return "soon" if row["start"] and now < kst_time(row["start"]) else "open"


def is_active(row, now):
    return status_for(row, now) != "closed"


def days_left(row, now):
    return (date.fromisoformat(row["end"][:10]) - now.astimezone(KST).date()).days


def is_new(row, now):
    added = row.get("added_on") or row["checked_on"]
    return (now.astimezone(KST).date() - date.fromisoformat(added)).days < NEW_DAYS


STATES = {"open": "접수 중", "soon": "접수 예정", "closed": "마감", "unknown": "마감일 확인"}


def deadline_label(end, now, note=""):
    if not end:
        return note or "마감일 원문 확인"
    day = date.fromisoformat(end[:10])
    year = "" if day.year == now.astimezone(KST).year else f"{day.year}년 "
    clock = " " + end[11:] if "T" in end else ""
    return f"{year}{day.month}월 {day.day}일{clock} 마감"


def badge_html(row, status, now):
    if status != "open":
        text = "모집 중" if status == "unknown" and row.get("end_note") else STATES[status]
        return f'<span class="badge {status}">{text}</span>'
    days = days_left(row, now)
    text = "오늘 마감" if days == 0 else f"D-{days}"
    return f'<span class="badge open{" urgent" if days <= 3 else ""}">{text}</span>'


def card_html(row, now, base):
    """site.js의 card()와 같은 모양. 검색엔진이 자바스크립트 없이도 공고를 읽게 HTML로 미리 넣는다."""
    status = status_for(row, now)
    new = '<span class="new-tag">NEW</span>' if is_new(row, now) else ""
    regions = " · ".join(filter(None, row["regions"].split("|")))
    meta = " · ".join(filter(None, (row["organization"], regions)))
    amount = f'<span class="card-amount">{esc(row["amount"])}</span>' if row["amount"] else ""
    return (f'<article class="notice-card {status}"><div class="card-top">{new}'
            f'<span class="card-field">{esc(" · ".join(row["fields"].split("|")))}</span>'
            f'{badge_html(row, status, now)}</div>'
            f'<h3><a class="card-link" href="{base}{row.get("path", "notices")}/{row["id"]}/">{esc(row["title"])}</a></h3>'
            f'<p class="card-meta">{esc(meta)}</p>'
            f'<p class="card-foot"><span class="card-deadline">{deadline_label(row["end"], now, row.get("end_note", ""))}</span>{amount}</p>'
            '</article>')


def by_deadline(rows):
    return sorted(rows, key=lambda row: (row["end"] == "", row["end"], row["title"]))


def static_cards(rows, now, base):
    return '<div class="result-chunk">' + "".join(card_html(row, now, base) for row in rows) + "</div>"


def in_region(row, region):
    regions = row["regions"].split("|")
    return region in regions or (region == "전북" and "군산" in regions)


def recently_closed(row, now):
    return (status_for(row, now) == "closed"
            and (now.astimezone(KST).date() - date.fromisoformat(row["end"][:10])).days <= CLOSED_DAYS)


def landing_groups(rows, now):
    """분야·지역별 공고(신청 가능 + 최근 마감). 공고가 1건이라도 있는 분야·지역만 페이지를 만든다.
    모든 공고가 마감돼도 페이지는 남겨 두어 검색엔진에 올라간 주소가 사라지지 않게 한다."""
    shown = [row for row in rows if is_active(row, now) or recently_closed(row, now)]
    fields = {name: [row for row in shown if name in row["fields"].split("|")] for name in FIELD_SLUGS}
    regions = {name: [row for row in shown if in_region(row, name)] for name in REGION_SLUGS}
    return ({name: found for name, found in fields.items() if found},
            {name: found for name, found in regions.items() if found})


def active_only(groups, now):
    """모아보기 링크에는 지금 신청할 수 있는 공고 수를 보여 주고, 0건인 곳은 뺀다."""
    counted = {name: [row for row in found if is_active(row, now)] for name, found in groups.items()}
    return {name: found for name, found in counted.items() if found}


def browse_html(fields, regions, base, current=""):
    def chips(kind, names, slugs):
        return "".join(
            f'<a class="browse-chip{" current" if name == current else ""}" href="{base}{kind}/{slugs[name]}/"'
            f'{" aria-current=\'page\'" if name == current else ""}>{esc(name)}<small>{len(names[name])}</small></a>'
            for name in slugs if name in names)
    parts = []
    if fields:
        parts.append(f'<h2>분야별 모아보기</h2><div class="browse-chips">{chips("field", fields, FIELD_SLUGS)}</div>')
    if regions:
        parts.append(f'<h2>지역별 모아보기</h2><div class="browse-chips">{chips("region", regions, REGION_SLUGS)}</div>')
    return f'<nav class="browse" aria-label="분야별·지역별 모아보기">{"".join(parts)}</nav>' if parts else ""


def landing(kind, name, rows, now, ads, browse):
    if kind == "field":
        heading = f"{name} 분야 지원사업·공모사업"
        lead = (f"{name} 분야에서 복지기관·비영리단체가 신청할 수 있는 지원사업·공모사업과 "
                "수행기관 모집 공고를 마감 임박순으로 모았어요.")
    elif name == "전국":
        heading = "전국 대상 지원사업·공모사업"
        lead = "지역 제한 없이 전국의 복지기관·비영리단체가 신청할 수 있는 공고를 마감 임박순으로 모았어요."
    else:
        heading = f"{name} 지원사업·공모사업"
        lead = (f"{name}의 복지기관·비영리단체가 신청할 수 있는 지원사업·공모사업을 마감 임박순으로 모았어요. "
                f'전국 대상 공고는 <a href="../nationwide/">전국 모아보기</a>에서 볼 수 있어요.')
    ordered = by_deadline([row for row in rows if is_active(row, now)])
    past = sorted((row for row in rows if not is_active(row, now)),
                  key=lambda row: row["end"], reverse=True)[:CLOSED_LIMIT]
    cards = (static_cards(ordered, now, "../../") if ordered else
             '<p class="empty-note">지금 신청할 수 있는 공고가 없어요. 아래 지난 공고를 참고해 다음 공모를 준비해 보세요.</p>')
    return heading, lead, f"""
<main id="main" class="frame content">
<p class="crumbs"><a href="../../">전체 공고</a> › {"분야" if kind == "field" else "지역"}</p>
<div class="page-head">
<h1>{esc(heading)}</h1>
<p>{lead} 지금 신청할 수 있는 공고 <strong id="open-count">{len(ordered)}건</strong></p>
</div>
<section class="results" aria-labelledby="results-title">
<h2 id="results-title" class="result-count">공고 <span id="result-count">{len(ordered)}건</span></h2>
<div id="results">{cards}</div>
</section>
<section class="past" id="past" aria-labelledby="past-title"{"" if past else " hidden"}>
<h2 id="past-title">지난 공고 <span id="past-count">{len(past)}건</span></h2>
<p>접수가 끝난 공고예요. 해마다 비슷한 시기에 다시 열리는 공모가 많으니 다음 준비에 참고하세요.</p>
<div id="past-results" class="result-chunk">{"".join(card_html(row, now, "../../") for row in past)}</div>
</section>
{browse}
</main>
{json_script("notices", ordered + past)}
{json_script("ads", ads)}
"""


def calendar_links(row):
    """마감일을 구글 캘린더에 넣는 주소. 마감 시각이 있으면 그 전 1시간, 없으면 하루 종일 일정."""
    title = f'[마감] {row["title"]}'
    details = f'{row["organization"]}\n공식 공고: {row["official_url"]}'
    if "T" in row["end"]:
        end = kst_time(row["end"])
        dates = f"{(end - timedelta(hours=1)):%Y%m%dT%H%M%S}/{end:%Y%m%dT%H%M%S}"
    else:
        day = date.fromisoformat(row["end"])
        dates = f"{day:%Y%m%d}/{day + timedelta(days=1):%Y%m%d}"
    return "https://calendar.google.com/calendar/render?" + urlencode({
        "action": "TEMPLATE", "text": title, "dates": dates, "details": details,
        "ctz": "Asia/Seoul"})


def ics_escape(value):
    return value.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def ics_fold(line):
    """iCalendar는 한 줄을 75바이트 이하로 접는다. 한글이 잘리지 않게 글자 단위로 자른다."""
    out, current = [], ""
    for char in line:
        if len((current + char).encode("utf-8")) > (75 if not out else 74):
            out.append(current)
            current = ""
        current += char
    out.append(current)
    return "\r\n ".join(out)


def ics(row, now):
    """마감 하루 전 알림이 들어간 캘린더 파일(.ics). 아이폰·아웃룩 등 대부분의 달력에서 열린다."""
    if "T" in row["end"]:
        end = kst_time(row["end"]).astimezone(timezone.utc)
        start = end - timedelta(hours=1)
        when = [f"DTSTART:{start:%Y%m%dT%H%M%SZ}", f"DTEND:{end:%Y%m%dT%H%M%SZ}"]
    else:
        day = date.fromisoformat(row["end"])
        when = [f"DTSTART;VALUE=DATE:{day:%Y%m%d}", f"DTEND;VALUE=DATE:{day + timedelta(days=1):%Y%m%d}"]
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//support-notices//KO", "CALSCALE:GREGORIAN",
        "BEGIN:VEVENT", f'UID:{row["id"]}@support-notices',
        f"DTSTAMP:{now.astimezone(timezone.utc):%Y%m%dT%H%M%SZ}", *when,
        "SUMMARY:" + ics_escape(f'[마감] {row["title"]}'),
        "DESCRIPTION:" + ics_escape(f'{row["organization"]}\n공식 공고: {row["official_url"]}'),
        "URL:" + row["official_url"],
        "BEGIN:VALARM", "ACTION:DISPLAY", "TRIGGER:-P1D", "DESCRIPTION:" + ics_escape("내일 접수 마감"), "END:VALARM",
        "END:VEVENT", "END:VCALENDAR",
    ]
    return "\r\n".join(ics_fold(line) for line in lines) + "\r\n"


def weekly_text(rows, now, url):
    """카카오톡 채널·블로그에 그대로 붙여 넣을 주간 소식 글."""
    today = now.astimezone(KST).date()
    until = today + timedelta(days=WEEK_DAYS - 1)
    link = (lambda row: f'{url}/notices/{row["id"]}/') if url else (lambda row: f'notices/{row["id"]}/')
    closing, fresh = weekly_groups(rows, now)
    lines = [f"[{SITE_NAME}] 이번 주 마감·새 공고 ({today.month}월 {today.day}일~{until.month}월 {until.day}일)", ""]
    for title, group in (("■ 이번 주 마감", closing), ("■ 새로 올라온 공고", fresh)):
        if not group:
            continue
        lines.append(title)
        for row in group:
            lines.append(f'· {row["title"]} ({row["organization"]}) — {deadline_label(row["end"], now, row.get("end_note", ""))}')
            lines.append(f"  {link(row)}")
        lines.append("")
    lines.append(f"전체 공고 보기: {url + '/' if url else '사이트 홈'}")
    return "\n".join(lines)


def weekly_groups(rows, now):
    active = [row for row in rows if is_active(row, now)]
    closing = by_deadline([row for row in active if row["end"] and days_left(row, now) < WEEK_DAYS])
    fresh = sorted([row for row in active if (now.astimezone(KST).date()
                    - date.fromisoformat(row.get("added_on") or row["checked_on"])).days < WEEK_DAYS
                    and row not in closing], key=lambda row: row.get("added_on") or "", reverse=True)
    return closing, fresh


def weekly(rows, now, url, ads):
    closing, fresh = weekly_groups(rows, now)
    today = now.astimezone(KST).date()
    until = today + timedelta(days=WEEK_DAYS - 1)

    def section(title, group, empty):
        body = static_cards(group, now, "../") if group else f'<p class="empty-note">{empty}</p>'
        return f'<section class="weekly-section"><h2>{title} <span>{len(group)}건</span></h2>{body}</section>'

    return f"""
<main id="main" class="frame content">
<div class="page-head">
<h1>이번 주 마감·새 공고</h1>
<p>{today.month}월 {today.day}일부터 {until.month}월 {until.day}일까지 접수가 끝나는 공고와 최근 7일 동안 새로 올라온 공고예요. 매일 아침 새로 정리돼요.</p>
</div>
{section("이번 주 마감", closing, "이번 주에 마감하는 공고가 없어요.")}
{section("새로 올라온 공고", fresh, "최근 7일 동안 새로 올라온 공고가 없어요.")}
<section class="share-text">
<h2>소식 글 복사</h2>
<p>카카오톡 채널, 단체 대화방, 블로그에 그대로 붙여 넣을 수 있어요.</p>
<textarea id="weekly-text" readonly rows="10">{esc(weekly_text(rows, now, url))}</textarea>
<button type="button" class="button secondary" data-copy="weekly-text">글 복사하기</button>
</section>
</main>
{json_script("ads", ads)}
"""


def json_script(identifier, value):
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return f'<script type="application/json" id="{identifier}">{text}</script>'


def options(values, label):
    return f'<option value="">{label}</option>' + "".join(
        f'<option value="{esc(item)}">{esc(item)}</option>' for item in values
    )


def report_box(report):
    if not report:
        return ""
    target = ' target="_blank" rel="noopener noreferrer"' if report.startswith("https://") else ""
    return ('<aside class="report-box"><p><strong>놓친 공고가 있나요?</strong> 알려 주시면 확인해서 올릴게요.</p>'
            f'<a class="button secondary" href="{esc(report)}"{target}>공고 제보하기</a></aside>')


def home(rows, ads, demo, now, browse, report, partner=""):
    status_options = (
        '<option value="active" selected>신청 가능</option>'
        '<option value="open">접수 중</option><option value="soon">접수 예정</option>'
        '<option value="unknown">마감일 확인</option>'
    )
    topics = '<button type="button" class="topic" data-field="" aria-pressed="true">전체</button>' + "".join(
        f'<button type="button" class="topic" data-field="{esc(item)}" aria-pressed="false">{esc(item)}</button>'
        for item in TOPICS)
    banner = '<p class="demo-banner">개발용 미리보기 · 가상 공고가 포함되어 있습니다.</p>' if demo else ""
    return f"""
<main id="main" class="frame content">
{banner}
<div class="page-head">
<h1>지원사업·공모사업 모아보기</h1>
<p>사회복지·아동·청소년·노인·장애인 등 복지 분야 기관이 신청할 수 있는 공고를 모았어요. 지금 신청할 수 있는 공고 <strong id="open-count"></strong></p>
</div>
<form id="filters" class="filters" role="search" aria-label="공고 검색">
<div class="search-field"><label class="sr-only" for="search">공고 검색</label><span class="search-icon" aria-hidden="true"></span><input id="search" type="search" placeholder="사업명, 기관명, 신청 자격으로 검색" autocomplete="off"></div>
<div class="filter-bar">
<label class="sr-only" for="region">신청 가능 지역</label><select id="region" class="pill-select">{options(REGIONS, "전체 지역")}</select>
<label class="sr-only" for="status">접수 상태</label><select id="status" class="pill-select">{status_options}</select>
<button type="button" id="urgent" class="toggle" aria-pressed="false">마감 임박</button>
<button type="button" id="saved-only" class="toggle" aria-pressed="false">찜한 공고 <span id="saved-count"></span></button>
<button class="toggle reset" type="reset">초기화</button>
<label class="sr-only" for="sort">정렬</label><select id="sort" class="pill-select sort"><option value="deadline">마감 임박순</option><option value="recent">최근 등록순</option></select>
</div>
<div class="topic-bar" id="topics" role="group" aria-label="사업 분야"><span class="topic-label">분야</span>{topics}</div>
</form>
<section class="results" aria-labelledby="results-title">
<h2 id="results-title" class="result-count">공고 <span id="result-count" aria-live="polite"></span></h2>
<div id="results">{static_cards(by_deadline([row for row in rows if is_active(row, now)]), now, "")}</div>
<noscript>공고를 검색하려면 브라우저에서 JavaScript를 켜 주세요.</noscript>
</section>
{partner}
{report_box(report)}
{browse}
</main>
{json_script("notices", [row for row in rows if is_active(row, now)])}
{json_script("ads", ads)}
"""


def fix_link(fix):
    return f'<a class="tool" href="{esc(fix)}">정보가 달라요</a>' if fix else ""


def detail(row, ads, source, fix=""):
    def label(name, val):
        return f'<div><dt>{name}</dt><dd>{esc(val or UNKNOWN)}</dd></div>'

    apply = ""
    if row["apply_url"]:
        apply = f'<a class="button secondary" href="{esc(row["apply_url"])}" target="_blank" rel="noopener noreferrer">공식 신청 페이지</a>'
    date_display = lambda value: value.replace("T", " ") if value else UNKNOWN
    chips = "".join(f'<span class="chip">{esc(item)}</span>' for item in row["fields"].split("|"))
    demo = '<p class="demo-banner">개발용 가상 공고</p>' if row["source"] == "demo" else ""
    calendar = ""
    if row["end"]:
        calendar = (f'<a class="tool" href="{esc(calendar_links(row))}" target="_blank" rel="noopener noreferrer">'
                    '구글 캘린더에 마감일 추가</a><a class="tool" href="deadline.ics" download>캘린더 파일(.ics)</a>')
    return f"""
<main id="main" class="frame detail">
<a class="back" href="../../">공고 목록</a>
{demo}
<article class="detail-card">
<div class="detail-top">
<div class="chips">{chips}<span id="detail-status" class="pill" hidden></span></div>
<p class="organization">{esc(row["organization"])}</p>
<h1>{esc(row["title"])}</h1>
</div>
<dl class="facts">
{label("신청 자격", row["eligibility"])}
{label("신청 가능 지역", row["regions"].replace("|", " · "))}
{label("기관당 지원 규모", row["amount"])}
{label("접수 시작 (한국 시간)", date_display(row["start"]))}
{label("접수 마감 (한국 시간)", row["end_note"] or date_display(row["end"]))}
{label("지원 조건", row["conditions"])}
</dl>
<div class="detail-action">
<a class="button primary" href="{esc(row["official_url"])}" target="_blank" rel="noopener noreferrer">공식 공고 보기</a>
{apply}
</div>
<div class="tool-row" aria-label="공고 저장과 공유">
<button type="button" class="tool save-toggle" data-save="{row["id"]}" aria-pressed="false" hidden>♡ 찜하기</button>
<button type="button" class="tool" data-share hidden>공유하기</button>
<button type="button" class="tool" data-copy-link hidden>링크 복사</button>
{calendar}
{fix_link(fix)}
</div>
<p class="tool-status" id="tool-status" role="status" aria-live="polite"></p>
<p class="provenance">출처 {esc(source["name"])} · 마지막 확인 {esc(row["checked_on"])}</p>
</article>
<div id="ad-placement" hidden class="detail-ad"></div>
</main>
{json_script("notice", row)}
{json_script("ads", ads)}
"""


def contest_detail(row, fix=""):
    def label(name, val):
        return f'<div><dt>{name}</dt><dd>{esc(val or UNKNOWN)}</dd></div>'

    date_display = lambda value: value.replace("T", " ") if value else UNKNOWN
    chips = "".join(f'<span class="chip">{esc(item)}</span>' for item in row["fields"].split("|"))
    if row["welfare"]:
        chips += '<span class="chip">복지·공익 주제</span>'
    calendar = ""
    if row["end"]:
        calendar = (f'<a class="tool" href="{esc(calendar_links(row))}" target="_blank" rel="noopener noreferrer">'
                    '구글 캘린더에 마감일 추가</a><a class="tool" href="deadline.ics" download>캘린더 파일(.ics)</a>')
    return f"""
<main id="main" class="frame detail">
<a class="back" href="../">공모전 목록</a>
<article class="detail-card">
<div class="detail-top">
<div class="chips">{chips}<span id="detail-status" class="pill" hidden></span></div>
<p class="organization">{esc(row["organization"])}</p>
<h1>{esc(row["title"])}</h1>
</div>
<dl class="facts">
{label("참가 대상", row["audience"].replace("|", " · "))}
{label("참가 자격", row["eligibility"])}
{label("상금·혜택", row["prize"])}
{label("접수 시작 (한국 시간)", date_display(row["start"]))}
{label("접수 마감 (한국 시간)", date_display(row["end"]))}
{label("내용", row["summary"])}
</dl>
<div class="detail-action">
<a class="button primary" href="{esc(row["official_url"])}" target="_blank" rel="noopener noreferrer">주최 측 안내 보기</a>
</div>
<div class="tool-row" aria-label="공모전 저장과 공유">
<button type="button" class="tool save-toggle" data-save="{row["id"]}" aria-pressed="false" hidden>♡ 찜하기</button>
<button type="button" class="tool" data-share hidden>공유하기</button>
<button type="button" class="tool" data-copy-link hidden>링크 복사</button>
{calendar}
{fix_link(fix)}
</div>
<p class="tool-status" id="tool-status" role="status" aria-live="polite"></p>
<p class="provenance">마지막 확인 {esc(row["checked_on"])} · 참가 전에 저작권과 상금 조건을 주최 측 안내에서 확인하세요.</p>
</article>
</main>
{json_script("notice", contests.card_data(row))}
"""


# GitHub Pages는 사이트를 1GB까지 받는다. 여유를 두고 미리 알린다.
SIZE_WARN_MB = 300
SIZE_MAX_MB = 900


def check_size(folder):
    """사이트 전체 크기(MB). 한도에 가까우면 경고하고, 넘기 직전이면 배포를 멈춘다."""
    size = sum(path.stat().st_size for path in folder.rglob("*") if path.is_file()) / 1024 ** 2
    if size > SIZE_MAX_MB:
        raise ValueError(f"사이트 크기가 {size:.0f}MB입니다. GitHub Pages 한도(1GB)에 가까워 빌드를 멈춥니다.")
    if size > SIZE_WARN_MB:
        print(f"::warning::사이트 크기가 {size:.0f}MB입니다. GitHub Pages 한도는 1GB입니다.")
    return size


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8")


def build(demo=False):
    sources = read_json(DATA / "sources.json")
    snapshot = read_json(DATA / "automatic.json")
    automatic = [normalize(row) for row in snapshot["notices"]]
    manual = list(read_csv(DATA / "notices.csv"))
    if demo:
        manual.extend(read_csv(DATA / "demo.csv"))
        sources["demo"] = {"name": "개발용 예시", "mode": "csv", "url": "#main"}
    for row in automatic + manual:
        if row["source"] not in sources:
            raise ValueError(f'등록되지 않은 출처 {row["source"]}')
    # 같은 공고가 API·RSS·CSV에 함께 있으면 하나로 합친다. CSV 출처의 공고를 가장 믿는다.
    rows = merge_rows(automatic + manual, {notice_key(row) for row in manual})

    settings = read_json(DATA / "site.json")

    def option(key):
        """광고 설정. 저장소 변수(ADSENSE_…)가 우선이고, 없으면 data/site.json의 소문자 키(adsense_…)를 쓴다."""
        value = os.getenv(key) or settings.get(key.lower(), "")
        return ("true" if value else "") if isinstance(value, bool) else str(value)

    publisher = option("ADSENSE_PUBLISHER_ID")
    slot = option("ADSENSE_SLOT_ID")
    valid_publisher = bool(re.fullmatch(r"ca-pub-\d{16}", publisher))
    enabled = (not demo and option("ADSENSE_ENABLED") == "true"
               and valid_publisher and bool(re.fullmatch(r"\d{10}", slot)))
    verify = publisher if not demo and valid_publisher and option("ADSENSE_VERIFY") == "true" else ""
    # 광고 스크립트(전면 광고 포함)는 모든 페이지에서 읽고, 본문 광고 단위는 정보가 충분한 페이지에만 둔다.
    ads = {"publisher": publisher, "slot": slot, "units": True} if enabled else None

    # 공개 주소는 SITE_URL(직접 산 도메인 등)로 받는다. 데모 빌드는 검색에 노출하지 않는다.
    url = "" if demo else site_url(os.getenv("SITE_URL"))
    noindex = '<meta name="robots" content="noindex">'
    now = datetime.now(KST)

    dest = ROOT / ("dist-demo" if demo else "dist")
    staging = ROOT / (dest.name + ".tmp")
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir()
    for filename in STATIC_FILES:
        shutil.copyfile(APP / filename, staging / filename)
    write(staging / "site.webmanifest", web_manifest())
    write(staging / "sw.js", service_worker(asset_version()))
    # 검색엔진 확인 코드: data/site.json(google_site_verification 등)에 적거나 저장소 변수로 준다. 변수가 우선.
    codes = {key: settings.get(key.lower(), "") for key, _ in VERIFICATIONS}
    codes.update({key: os.environ[key] for key, _ in VERIFICATIONS if os.environ.get(key)})
    home_head = noindex if demo else "\n".join(
        filter(None, [verification_meta(codes), seo_head(url, "", HOME_TITLE, SITE_DESCRIPTION),
                      structured_data(url)]))
    report = settings.get("report_url", "")
    if report and not re.fullmatch(r"https://[^\s\"'<>]+", report):
        raise ValueError("data/site.json의 report_url은 https 주소여야 합니다.")
    email = settings.get("contact_email", "")
    if email and not info.valid_email(email):
        raise ValueError("data/site.json의 contact_email이 메일 주소 형식이 아닙니다.")

    def fix_for(row, path):
        return info.fix_request(SITE_NAME, email, row["title"], f"{url}/{path}" if url else path) if email else ""

    # 제휴 광고(텐핑). data/partners.json의 enabled가 true일 때만 나온다. 데모 빌드에서는 미리보기로 항상 보여 준다.
    partner_ads = read_json(DATA / "partners.json")

    def partner(place):
        found = partners.pick(partner_ads, place, now.astimezone(KST).date(), preview=demo)
        # 홈과 공모전은 여러 개를 카드 사이에 나눠 넣고(site.js), 가이드 글 아래에는 하나만 둔다.
        return "".join(partners.html(ad) for ad in (found[:1] if place == "guide" else found))

    fields, regions = landing_groups(rows, now)
    pages = ["weekly/"]
    write(staging / "index.html", page(
        HOME_TITLE, SITE_DESCRIPTION,
        home(rows, ads, demo, now, browse_html(active_only(fields, now), active_only(regions, now), ""),
             report or ("contact/#report" if email else ""), partner("home")),
        verification=verify, page_id="home", head=home_head, report=report,
    ))
    for kind, groups, slugs in (("field", fields, FIELD_SLUGS), ("region", regions, REGION_SLUGS)):
        for name, found in groups.items():
            path = f"{kind}/{slugs[name]}/"
            pages.append(path)
            heading, lead, body = landing(kind, name, found, now, ads,
                                          browse_html(active_only(fields, now), active_only(regions, now), "../../", current=name))
            title = f"{heading} | {SITE_NAME}"
            description = re.sub(r"<[^>]+>", "", lead)
            head = noindex if demo else seo_head(url, path, title, description)
            write(staging / path / "index.html", page(
                title, description, body, base="../../", page_id="list", head=head, report=report))
    weekly_title = f"이번 주 마감·새 공고 | {SITE_NAME}"
    weekly_description = "이번 주에 접수가 끝나는 복지 분야 지원사업·공모사업과 최근 7일 동안 새로 올라온 공고"
    write(staging / "weekly" / "index.html", page(
        weekly_title, weekly_description, weekly(rows, now, url, ads), base="../", page_id="weekly",
        head=noindex if demo else seo_head(url, "weekly/", weekly_title, weekly_description), report=report))
    # 매일 더하는 가이드 글(content/guides/). 형식이 틀린 글이 있으면 여기서 빌드가 멈춘다.
    posts = guides.load_posts(now.astimezone(KST).date())
    # 소개·개인정보처리방침(광고 심사에 필요). 본문은 scripts/pages.py.
    for path, title, description, body in (
            ("about/", f"{SITE_NAME} 소개", "복지기관·비영리단체를 위한 지원사업·공모사업 모음 사이트 소개와 공고를 모으는 방법",
             info.about(SITE_NAME, settings, len(sources))),
            ("privacy/", f"개인정보처리방침 | {SITE_NAME}", f"{SITE_NAME} 개인정보처리방침",
             info.privacy(SITE_NAME, settings)),
            ("contact/", f"문의하기 | {SITE_NAME}", f"{SITE_NAME}에 공고 제보, 정보 수정, 제휴를 문의하는 방법",
             info.contact(SITE_NAME, settings)),
            ("terms/", f"이용약관 | {SITE_NAME}", f"{SITE_NAME} 이용약관", info.terms(SITE_NAME, settings)),
            ("safety/", f"안전하게 이용하기 | {SITE_NAME}", "공모사업·보조금을 미끼로 한 사칭과 사기를 피하는 방법",
             info.safety(SITE_NAME, settings)),
            ("guide/", f"실무 가이드 | {SITE_NAME}", "복지기관·비영리단체 실무자를 위한 공모사업 신청·사업계획서·예산·정산 가이드",
             guides.index(SITE_NAME, posts))):
        pages.append(path)
        write(staging / path / "index.html", page(
            title, description, body, base="../", page_id="info",
            head=noindex if demo else seo_head(url, path, title, description), report=report))
    for guide in (*guides.GUIDES, *posts):
        path = f'guide/{guide["slug"]}/'
        title = f"{guides.title_of(guide, SITE_NAME)} | {SITE_NAME}"
        pages.append(path)
        write(staging / path / "index.html", page(
            title, guide["summary"], guides.article(guide, SITE_NAME, posts, partner("guide")), base="../../", page_id="info",
            head=noindex if demo else seo_head(url, path, title, guide["summary"], "article"), report=report))
    for row in rows:
        reviewed = (row["ad_reviewed"] == "yes"
                    and all(row[key] for key in ("eligibility", "regions", "amount", "end", "conditions")))
        title = f'{row["title"]} | {SITE_NAME}'
        description = detail_description(row)
        head = noindex if demo else seo_head(url, f'notices/{row["id"]}/', title, description, "article")
        write(staging / "notices" / row["id"] / "index.html", page(
            title, description,
            detail(row, ads and {**ads, "units": reviewed}, sources[row["source"]], fix_for(row, f'notices/{row["id"]}/')),
            base="../../", page_id="detail", head=head, report=report,
        ))
        if row["end"]:
            (staging / "notices" / row["id"] / "deadline.ics").write_bytes(ics(row, now).encode("utf-8"))
    entries = [row for row in contests.read_contests(DATA / "contests.csv") if contests.keep(row, now.date())]
    live = by_deadline([row for row in entries if is_active(row, now)])
    contest_title = f"공모전 모아보기 | {SITE_NAME}"
    contest_description = "영상·디자인·글·아이디어·사진 등 개인과 팀이 참가하는 공모전을 분야·참가 대상·마감일로 찾아보세요."
    pages.append("contests/")
    write(staging / "contests" / "index.html", page(
        contest_title, contest_description,
        contests.hub(live, static_cards(live, now, "../"),
                     json_script("notices", [contests.card_data(row) for row in live]) + json_script("ads", ads),
                     partner("contests")),
        base="../", page_id="contests", report=report,
        head=noindex if demo else seo_head(url, "contests/", contest_title, contest_description)))
    for row in entries:
        folder = staging / "contests" / row["id"]
        title = f'{row["title"]} | {SITE_NAME}'
        description = (f'{row["organization"]} · 접수 마감 {deadline_text(row)}. '
                       f'{row["eligibility"] or "참가 자격은 주최 측 안내에서 확인하세요."}')
        write(folder / "index.html", page(
            title, description, contest_detail(row, fix_for(row, f'contests/{row["id"]}/')), base="../../", page_id="contest", report=report,
            head=noindex if demo else seo_head(url, f'contests/{row["id"]}/', title, description, "article")))
        if row["end"]:
            (folder / "deadline.ics").write_bytes(ics(row, now).encode("utf-8"))
    base_path = os.getenv("SITE_BASE_PATH", "")
    error_base = base_path.rstrip("/") + "/" if re.fullmatch(r"/[a-zA-Z0-9_./-]*", base_path) else "/"
    write(staging / "404.html", page(f"페이지를 찾을 수 없음 | {SITE_NAME}", "존재하지 않는 공고 페이지",
        '<main id="main" class="frame detail"><h1>페이지를 찾을 수 없어요</h1>'
        '<p>주소를 다시 확인하거나 사이트 홈에서 공고를 검색해 주세요.</p></main>', base=error_base,
        head=noindex))
    if not demo:
        write(staging / "robots.txt", robots_txt(url, settings.get("daum_webmaster", "")))
    if url:
        write(staging / "sitemap.xml", sitemap_xml(url, rows + entries, now.date().isoformat(), pages))
        write(staging / "rss.xml", rss_xml(url, rows, now))
    if not demo and valid_publisher and option("ADSENSE_ADS_TXT") == "true":
        write(staging / "ads.txt", f"google.com, {publisher[3:]}, DIRECT, f08c47fec0942fa0\n")
    size = check_size(staging)
    shutil.rmtree(dest, ignore_errors=True)
    staging.rename(dest)
    print(f"{dest.name}/ 생성 완료 · 공고 {len(rows)}건 · 공모전 {len(live)}건 · 모아보기 {len(pages)}쪽 · {size:.1f}MB")
    if not demo and not url:
        print("SITE_URL이 없어 sitemap.xml·rss.xml과 정식 주소 태그는 만들지 않았습니다.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="개발용 가상 공고를 별도 폴더에 포함")
    args = parser.parse_args()
    build(args.demo)
