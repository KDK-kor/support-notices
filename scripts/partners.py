"""제휴 광고(텐핑). data/partners.json에 적은 광고를 정해진 자리에 글 카드로 넣는다."""
import re
from datetime import date
from html import escape as esc

PLACES = {"home", "contests", "guide"}  # home: 공고 카드 사이, contests: 공모전 카드 사이, guide: 가이드 글 아래
HOSTS = r"https://(?:poery\.me|10p\.kr)/[A-Za-z0-9]+"


def check(ad):
    if not ad["places"] or not set(ad["places"]) <= PLACES:
        raise ValueError(f'제휴 광고 {ad["id"]}: places에는 {sorted(PLACES)}만 쓸 수 있습니다.')
    if not re.fullmatch(HOSTS, ad["url"]):
        raise ValueError(f'제휴 광고 {ad["id"]}: 텐핑 홍보 링크가 아닙니다.')
    if ad["end"]:
        date.fromisoformat(ad["end"])


def pick(config, place, today, preview=False):
    """그 자리에 보여 줄 광고들(적힌 순서). 꺼져 있거나 기간이 끝난 광고는 뺀다."""
    for ad in config["ads"]:
        check(ad)
    if not (config["enabled"] or preview):
        return []
    return [ad for ad in config["ads"] if place in ad["places"]
            and (not ad["end"] or today <= date.fromisoformat(ad["end"]))]


def html(ad):
    small = " mobile-only" if ad["mobile_only"] else ""
    # note: 텐핑 캠페인이 꼭 넣으라고 정한 문구가 있을 때만 쓴다.
    note = f' {esc(ad["note"])}' if ad.get("note") else ""
    # data-end: 매일 빌드 전이라도 기간이 지나면 site.js가 숨긴다.
    return (f'<aside class="partner-ad{small}" aria-label="광고" data-end="{esc(ad["end"])}">'
            f'<p class="partner-note"><strong>광고</strong>{note}</p>'
            f'<p class="partner-title">{esc(ad["title"])}</p><p>{esc(ad["text"])}</p>'
            f'<a class="button secondary" href="{esc(ad["url"])}" target="_blank" rel="sponsored nofollow noopener">{esc(ad["button"])}</a>'
            '</aside>')
