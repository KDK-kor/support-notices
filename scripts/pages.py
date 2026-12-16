"""소개·개인정보처리방침 같은 고정 안내 페이지의 본문."""
import html

POLICY_DATE = "2026-12-16"


def esc(value):
    return html.escape(value, quote=True)


def contact_html(settings):
    """문의 방법. data/site.json의 contact_email(문의 메일), report_url(제보 양식)을 쓴다."""
    items = []
    email = settings.get("contact_email", "")
    if email:
        items.append(f'이메일 <a href="mailto:{esc(email)}">{esc(email)}</a>')
    if settings.get("report_url"):
        items.append(f'<a href="{esc(settings["report_url"])}" target="_blank" rel="noopener noreferrer">공고 제보·문의 양식</a>')
    return " · ".join(items)


def about(site_name, settings, sources_count):
    contact = contact_html(settings)
    contact_block = (f"<h2>문의</h2><p>{contact}</p>" if contact else "")
    return f"""
<main id="main" class="frame content prose">
<h1>{esc(site_name)} 소개</h1>
<p class="lead">{esc(site_name)}는 사회복지기관과 비영리단체 실무자가 신청할 수 있는 지원사업·공모사업·수행기관 모집 공고를 한곳에서 찾도록 모아 두는 사이트예요.</p>

<h2>이런 분께 도움이 돼요</h2>
<ul>
<li>사회복지관, 지역아동센터, 청소년·노인·장애인 시설 등 복지기관 실무자</li>
<li>프로그램 사업비를 찾는 비영리단체·민간단체</li>
<li>여러 기관 게시판을 매번 돌아보기 어려운 분</li>
</ul>

<h2>공고를 모으는 방법</h2>
<ul>
<li>정부·지자체·공공기관·민간 재단의 공식 게시판과 공개 API·RSS {sources_count}곳을 매일 확인해요.</li>
<li>기관이 신청하는 사업비 지원, 공모사업, 수행·위탁기관 모집만 담아요. 채용, 선정 결과 발표, 개인 대상 혜택은 넣지 않아요.</li>
<li>공고 본문과 첨부파일은 옮기지 않고, 신청 자격·지역·지원 규모·마감일만 짧게 정리한 뒤 공식 공고로 연결해요.</li>
<li>같은 공고가 여러 곳에 올라오면 하나로 합쳐 보여 줘요.</li>
</ul>

<h2>꼭 확인해 주세요</h2>
<p>정리한 내용은 확인한 날 기준이며, 주최 기관이 내용을 바꾸거나 마감을 연장할 수 있어요. <strong>신청 전에는 반드시 공식 공고를 확인</strong>하고, 신청과 문의는 각 주최 기관으로 해 주세요. {esc(site_name)}는 공고를 낸 기관이 아니며 선정 결과와는 관계가 없어요.</p>

<h2>사이트 이용</h2>
<ul>
<li>회원가입 없이 무료로 이용할 수 있어요.</li>
<li>찜한 공고는 이용자의 기기(브라우저)에만 저장돼요.</li>
<li>사이트 운영을 위해 광고가 표시될 수 있어요. 자세한 내용은 <a href="../privacy/">개인정보처리방침</a>을 확인해 주세요.</li>
</ul>
{contact_block}
</main>
"""


def privacy(site_name, settings):
    contact = contact_html(settings)
    contact_line = (f"<p>개인정보 관련 문의: {contact}</p>" if contact
                    else "<p>개인정보 관련 문의는 사이트 하단의 문의 방법으로 해 주세요.</p>")
    report_section = ""
    if settings.get("report_url"):
        report_section = """
<h2>6. 공고 제보 양식</h2>
<p>공고 제보는 외부 설문 양식(구글 설문지 등)으로 받아요. 제보에는 이름·연락처를 적지 않아도 되며, 적으신 경우 답변 외의 용도로 쓰지 않고 처리가 끝나면 지체 없이 삭제해요. 양식 서비스의 개인정보 처리는 해당 서비스의 방침을 따릅니다.</p>
"""
    return f"""
<main id="main" class="frame content prose">
<h1>개인정보처리방침</h1>
<p class="lead">{esc(site_name)}(이하 "사이트")는 「개인정보 보호법」에 따라 이용자의 개인정보를 보호하고, 관련 고충을 신속하게 처리하기 위해 다음과 같이 개인정보처리방침을 둡니다.</p>

<h2>1. 수집하는 개인정보</h2>
<p>사이트는 회원가입, 로그인, 댓글 기능이 없으며 이름·연락처 등 개인정보를 직접 수집하지 않아요.</p>

<h2>2. 이용자 기기에 저장하는 정보</h2>
<ul>
<li><strong>찜한 공고:</strong> 이용자가 찜한 공고 번호를 이용자 브라우저의 저장공간(localStorage)에만 저장해요. 사이트 운영자나 서버로 전송되지 않아요.</li>
<li><strong>앱 설치·오프라인 보기:</strong> 앱처럼 설치하거나 다시 방문할 때 빨리 열리도록 사이트 화면 파일을 브라우저에 저장해요. 개인정보는 담기지 않아요.</li>
<li>브라우저 설정에서 사이트 데이터를 삭제하면 위 정보가 모두 지워져요.</li>
</ul>

<h2>3. 자동으로 처리되는 접속 정보</h2>
<p>사이트는 GitHub Pages(GitHub, Inc.)에서 제공돼요. 보안과 서비스 운영을 위해 GitHub가 접속자의 IP 주소 등 접속 기록을 처리할 수 있으며, 이는 <a href="https://docs.github.com/ko/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="noopener noreferrer">GitHub 개인정보 처리방침</a>을 따릅니다. 사이트 운영자는 이 기록을 받거나 보관하지 않아요.</p>

<h2>4. 광고와 쿠키</h2>
<ul>
<li>사이트는 운영비 마련을 위해 Google 애드센스 광고를 표시할 수 있어요.</li>
<li>Google을 비롯한 제3자 광고 사업자는 쿠키를 사용하여 이용자가 이 사이트나 다른 사이트를 방문한 기록을 바탕으로 광고를 표시할 수 있어요.</li>
<li>Google은 광고 쿠키를 사용해 이용자의 이 사이트 및 다른 사이트 방문 정보를 바탕으로 맞춤 광고를 제공할 수 있어요. 자세한 내용은 <a href="https://policies.google.com/technologies/ads?hl=ko" target="_blank" rel="noopener noreferrer">Google 광고 정책</a>에서 확인할 수 있어요.</li>
<li>맞춤 광고는 <a href="https://adssettings.google.com/" target="_blank" rel="noopener noreferrer">Google 광고 설정</a>에서 끌 수 있고, 제3자 사업자의 맞춤 광고 쿠키는 <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener noreferrer">aboutads.info</a>에서 거부할 수 있어요.</li>
<li>브라우저 설정에서 쿠키 저장을 거부하거나 삭제할 수 있어요. 이 경우에도 사이트의 공고 검색은 그대로 이용할 수 있어요.</li>
</ul>

<h2>5. 외부 사이트 연결</h2>
<p>공고마다 주최 기관의 공식 공고·신청 페이지로 연결돼요. 연결된 사이트의 개인정보 처리는 그 사이트의 방침을 따릅니다.</p>
{report_section}
<h2>{6 if not settings.get("report_url") else 7}. 개인정보 보호책임자와 문의</h2>
{contact_line}

<h2>{7 if not settings.get("report_url") else 8}. 권익침해 구제 방법</h2>
<p>개인정보 침해에 대한 신고나 상담이 필요하면 아래 기관에 문의할 수 있어요.</p>
<ul>
<li>개인정보침해신고센터: <a href="https://privacy.kisa.or.kr" target="_blank" rel="noopener noreferrer">privacy.kisa.or.kr</a> · 국번 없이 118</li>
<li>개인정보분쟁조정위원회: <a href="https://www.kopico.go.kr" target="_blank" rel="noopener noreferrer">www.kopico.go.kr</a> · 1833-6972</li>
<li>대검찰청 사이버수사과: 국번 없이 1301</li>
<li>경찰청 사이버수사국: <a href="https://ecrm.police.go.kr" target="_blank" rel="noopener noreferrer">ecrm.police.go.kr</a> · 국번 없이 182</li>
</ul>

<h2>{8 if not settings.get("report_url") else 9}. 방침의 변경</h2>
<p>이 방침은 {POLICY_DATE}부터 적용돼요. 내용이 바뀌면 이 페이지에 바뀐 날짜와 함께 알려 드려요.</p>
</main>
"""
