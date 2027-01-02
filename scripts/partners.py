"""제휴 광고(텐핑). data/partners.json에 적은 광고를 정해진 자리에 글 카드로 넣는다."""
import re
from datetime import date
from html import escape as esc

PLACES = {"home", "guide"}  # home: 공고 목록의 처음 6건 뒤, guide: 가이드 글 아래
HOSTS = r"https://(?:poery\.me|10p\.kr)/[A-Za-z0-9]+"
DISCLOSURE = "이 링크로 신청하면 사이트 운영자가 광고업체로부터 대가를 받아요."


def check(ad):
    if ad["place"] not in PLACES:
        raise ValueError(f'제휴 광고 {ad["id"]}: place는 {sorted(PLACES)} 중 하나여야 합니다.')
    if not re.fullmatch(HOSTS, ad["url"]):
        raise ValueError(f'제휴 광고 {ad["id"]}: 텐핑 홍보 링크가 아닙니다.')
    if ad["end"]:
        date.fromisoformat(ad["end"])


def pick(config, place, today, preview=False):
    """그 자리에 보여 줄 광고 하나. 꺼져 있거나 기간이 끝났으면 None."""
    for ad in config["ads"]:
        check(ad)
    if not (config["enabled"] or preview):
        return None
    return next((ad for ad in config["ads"] if ad["place"] == place
                 and (not ad["end"] or today <= date.fromisoformat(ad["end"]))), None)


def html(ad):
    if not ad:
        return ""
    small = " mobile-only" if ad["mobile_only"] else ""
    # data-end: 매일 빌드 전이라도 기간이 지나면 site.js가 숨긴다.
    return (f'<aside class="partner-ad{small}" aria-label="광고" data-end="{esc(ad["end"])}">'
            f'<p class="partner-note"><strong>광고</strong> {DISCLOSURE}</p>'
            f'<p class="partner-title">{esc(ad["title"])}</p><p>{esc(ad["text"])}</p>'
            f'<a class="button secondary" href="{esc(ad["url"])}" target="_blank" rel="sponsored nofollow noopener">{esc(ad["button"])}</a>'
            '</aside>')
