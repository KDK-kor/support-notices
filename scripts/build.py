"""CSV와 마지막 수집 결과로 공개용 정적 HTML을 생성한다."""
import argparse
import html
import json
import os
import re
import shutil
from datetime import datetime
from email.utils import format_datetime
from pathlib import Path

from catalog import KST, REGIONS, ROOT, TOPICS, merge_rows, normalize, read_csv, read_json

APP = ROOT / "app"
DATA = ROOT / "data"
UNKNOWN = "원문 확인"
SITE_NAME = "지원사업 모음"
SITE_DESCRIPTION = "사회복지·아동·청소년·노인·장애인·다문화·문화예술·디지털 등 복지 분야 기관 지원사업·공모사업 공고"
FEED_LIMIT = 50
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


def deadline_text(row):
    return row["end"].replace("T", " ") if row["end"] else UNKNOWN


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


def sitemap_xml(url, rows, today):
    entries = [(f"{url}/", today)] + [
        (f'{url}/notices/{row["id"]}/', row["checked_on"]) for row in rows]
    body = "".join(f"<url><loc>{esc(loc)}</loc><lastmod>{day}</lastmod></url>" for loc, day in entries)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n')


def robots_txt(url):
    lines = ["User-agent: *", "Allow: /"]
    if url:
        lines.append(f"Sitemap: {url}/sitemap.xml")
    return "\n".join(lines) + "\n"


def page(title, description, body, base="./", verification="", page_id="", head=""):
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
<link rel="icon" type="image/png" href="{base}favicon.png">
<link rel="stylesheet" href="{base}site.css">
<script defer src="{base}site.js"></script>
</head>
<body data-page="{page_id}">
<a class="skip" href="#main">본문으로 이동</a>
<header class="site-header"><div class="frame header-inner">
<a class="brand" href="{base}"><span class="brand-mark" aria-hidden="true"><i></i><i></i><i></i></span> 지원사업 모음</a>
<nav aria-label="주 메뉴"><a href="{base}#sources">수집 출처</a></nav>
</div></header>
{body}
<footer class="site-footer"><div class="frame"><strong>지원사업 모음</strong><p>신청과 문의는 각 주최 기관의 공식 공고를 확인해 주세요.</p></div></footer>
</body>
</html>
"""


def json_script(identifier, value):
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return f'<script type="application/json" id="{identifier}">{text}</script>'


def options(values, label):
    return f'<option value="">{label}</option>' + "".join(
        f'<option value="{esc(item)}">{esc(item)}</option>' for item in values
    )


def sources_html(sources, last_success, rows):
    items = []
    listed = {row["source"] for row in rows}
    waiting = 0
    for source, config in sources.items():
        if config["mode"] != "api" and source not in listed:
            waiting += 1
            continue
        last = last_success.get(source)
        if last:
            stamp = datetime.fromisoformat(last).astimezone(KST)
            update = f'마지막 자동 수집 {stamp:%Y.%m.%d %H:%M} KST'
        elif config["mode"] == "api":
            update = "자동 수집 성공 기록 없음"
        else:
            checks = [row["checked_on"] for row in rows if row["source"] == source]
            update = f'최근 직접 확인 {max(checks)}' if checks else "등록된 공고 없음"
        mode = "API" if config["mode"] == "api" else "CSV"
        items.append(f'<li><a href="{esc(config["url"])}" target="_blank" rel="noopener noreferrer">'
                     f'{esc(config["name"])}</a><span class="source-mode">{mode}</span>'
                     f'<small>{esc(update)}</small></li>')
    if waiting:
        items.append(f'<li class="source-more">그 밖에 공식 게시판 {waiting}곳을 직접 확인합니다.'
                     '<small>공고가 등록되면 이 목록에 표시됩니다.</small></li>')
    return "".join(items)


def home(rows, sources, last_success, ads, demo):
    status_options = (
        '<option value="open" selected>접수 중</option><option value="soon">접수 예정</option>'
        '<option value="closed">마감</option><option value="unknown">원문 확인</option>'
        '<option value="">전체 상태</option>'
    )
    banner = '<p class="demo-banner">개발용 미리보기 · 가상 공고가 포함되어 있습니다.</p>' if demo else ""
    return f"""
<main id="main">
<section class="hero">
<div class="frame hero-inner">
<p class="hero-kicker">복지 분야 지원사업 · 공모사업</p>
<h1>지원사업 찾기</h1>
<p class="hero-copy">우리 기관에 맞는 공고를 찾고, 공식 신청 안내를 확인하세요.</p>
</div>
</section>
<div class="frame content">
{banner}
<form id="filters" class="filters" role="search" aria-label="공고 검색">
<div class="search-row">
<label for="search">공고 검색</label>
<div class="search-field"><span class="search-icon" aria-hidden="true"></span><input id="search" type="search" placeholder="사업명, 기관명, 신청 자격을 검색하세요" autocomplete="off"></div>
</div>
<div class="filter-row">
<div><label for="field">사업 분야</label><select id="field">{options(TOPICS, "전체 분야")}</select></div>
<div><label for="region">신청 가능 지역</label><select id="region">{options(REGIONS, "전체 지역")}</select></div>
<div><label for="status">접수 상태</label><select id="status">{status_options}</select></div>
<button class="reset" type="reset">초기화</button>
</div>
</form>
<section class="results" aria-labelledby="results-title">
<div class="section-heading"><div class="heading-with-count"><h2 id="results-title">지원사업 공고</h2>
<span id="result-count" aria-live="polite"></span></div><span class="sort-label">마감 가까운 순</span></div>
<div id="results"></div>
<noscript>공고를 검색하려면 브라우저에서 JavaScript를 켜 주세요.</noscript>
</section>
<section class="sources" id="sources" aria-labelledby="source-title">
<h2 id="source-title">수집 출처</h2><ul>{sources_html(sources, last_success, rows)}</ul>
</section>
</div>
</main>
{json_script("notices", rows)}
{json_script("ads", ads)}
"""


def detail(row, ads, source):
    def label(name, val):
        return f'<div><dt>{name}</dt><dd>{esc(val or UNKNOWN)}</dd></div>'

    apply = ""
    if row["apply_url"]:
        apply = f'<a class="button secondary" href="{esc(row["apply_url"])}" target="_blank" rel="noopener noreferrer">공식 신청 페이지</a>'
    date_display = lambda value: value.replace("T", " ") if value else UNKNOWN
    chips = "".join(f'<span class="chip">{esc(item)}</span>' for item in row["fields"].split("|"))
    demo = '<p class="demo-banner">개발용 가상 공고</p>' if row["source"] == "demo" else ""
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
{label("접수 마감 (한국 시간)", date_display(row["end"]))}
{label("지원 조건", row["conditions"])}
</dl>
<div class="detail-action">
<a class="button primary" href="{esc(row["official_url"])}" target="_blank" rel="noopener noreferrer">공식 공고 보기</a>
{apply}
</div>
<p class="provenance">출처 {esc(source["name"])} · 마지막 확인 {esc(row["checked_on"])}</p>
</article>
<div id="ad-placement" hidden class="detail-ad"></div>
</main>
{json_script("notice", row)}
{json_script("ads", ads)}
"""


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
    rows = merge_rows(automatic + manual)

    publisher = os.getenv("ADSENSE_PUBLISHER_ID", "")
    slot = os.getenv("ADSENSE_SLOT_ID", "")
    valid_publisher = bool(re.fullmatch(r"ca-pub-\d{16}", publisher))
    enabled = (not demo and os.getenv("ADSENSE_ENABLED") == "true"
               and valid_publisher and bool(re.fullmatch(r"\d{10}", slot)))
    verify = publisher if not demo and valid_publisher and os.getenv("ADSENSE_VERIFY") == "true" else ""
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
    for filename in ("site.css", "site.js", "favicon.png", "og-image.png"):
        shutil.copyfile(APP / filename, staging / filename)
    home_head = noindex if demo else "\n".join(
        filter(None, [verification_meta(os.environ), seo_head(url, "", SITE_NAME, SITE_DESCRIPTION)]))
    write(staging / "index.html", page(
        SITE_NAME, SITE_DESCRIPTION,
        home(rows, sources, snapshot["last_success"], ads, demo),
        verification=verify, page_id="home", head=home_head,
    ))
    for row in rows:
        reviewed = (row["ad_reviewed"] == "yes"
                    and all(row[key] for key in ("eligibility", "regions", "amount", "end", "conditions")))
        title = f'{row["title"]} | {SITE_NAME}'
        description = detail_description(row)
        head = noindex if demo else seo_head(url, f'notices/{row["id"]}/', title, description, "article")
        write(staging / "notices" / row["id"] / "index.html", page(
            title, description,
            detail(row, ads and {**ads, "units": reviewed}, sources[row["source"]]),
            base="../../", page_id="detail", head=head,
        ))
    base_path = os.getenv("SITE_BASE_PATH", "")
    error_base = base_path.rstrip("/") + "/" if re.fullmatch(r"/[a-zA-Z0-9_./-]*", base_path) else "/"
    write(staging / "404.html", page("페이지를 찾을 수 없음 | 지원사업 모음", "존재하지 않는 공고 페이지",
        '<main id="main" class="frame detail"><h1>페이지를 찾을 수 없어요</h1>'
        '<p>주소를 다시 확인하거나 사이트 홈에서 공고를 검색해 주세요.</p></main>', base=error_base,
        head=noindex))
    if not demo:
        write(staging / "robots.txt", robots_txt(url))
    if url:
        write(staging / "sitemap.xml", sitemap_xml(url, rows, now.date().isoformat()))
        write(staging / "rss.xml", rss_xml(url, rows, now))
    if not demo and valid_publisher and os.getenv("ADSENSE_ADS_TXT") == "true":
        write(staging / "ads.txt", f"google.com, {publisher[3:]}, DIRECT, f08c47fec0942fa0\n")
    shutil.rmtree(dest, ignore_errors=True)
    staging.rename(dest)
    print(f"{dest.name}/ 생성 완료 · 공고 {len(rows)}건")
    if not demo and not url:
        print("SITE_URL이 없어 sitemap.xml·rss.xml과 정식 주소 태그는 만들지 않았습니다.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="개발용 가상 공고를 별도 폴더에 포함")
    args = parser.parse_args()
    build(args.demo)
