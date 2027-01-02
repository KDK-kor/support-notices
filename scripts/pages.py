"""소개·문의·이용약관·안전하게 이용하기·개인정보처리방침 같은 고정 안내 페이지의 본문."""
import html
import re
from urllib.parse import quote

POLICY_DATE = "2027-01-03"
TERMS_DATE = "2027-01-03"
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def esc(value):
    return html.escape(value, quote=True)


def valid_email(value):
    return bool(value) and bool(EMAIL_PATTERN.fullmatch(value))


def mailto(email, subject, body=""):
    """제목과 적을 칸이 채워진 메일 주소(mailto:)."""
    query = f"subject={quote(subject)}"
    if body:
        query += f"&body={quote(body)}"
    return f"mailto:{email}?{query}"


def contact_html(settings):
    """문의 방법. data/site.json의 contact_email(문의 메일), report_url(제보 양식)을 쓴다."""
    items = []
    email = settings.get("contact_email", "")
    if email:
        items.append(f'이메일 <a href="mailto:{esc(email)}">{esc(email)}</a>')
    if settings.get("report_url"):
        items.append(f'<a href="{esc(settings["report_url"])}" target="_blank" rel="noopener noreferrer">공고 제보·문의 양식</a>')
    return " · ".join(items)


def fix_request(site_name, email, title, address):
    """공고 상세에 다는 "정보가 달라요" 메일 주소. 어느 공고인지 함께 적힌다."""
    body = (f"안녕하세요, {site_name}에 정보 수정을 요청드려요.\r\n\r\n"
            f"공고: {title}\r\n주소: {address}\r\n\r\n"
            "다른 부분(예: 마감일, 신청 자격):\r\n\r\n공식 공고에서 확인한 내용:\r\n")
    return mailto(email, f"[{site_name}] 정보 수정 요청: {title}", body)


def about(site_name, settings, sources_count):
    contact = contact_html(settings)
    contact_block = (f'<h2>문의</h2><p>{contact}</p><p>자세한 문의 방법은 <a href="../contact/">문의하기</a>에 있어요.</p>'
                     if contact else "")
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

<h2>실무 가이드</h2>
<p>처음 공모사업에 신청하는 기관을 위해 신청 전 확인할 것, 사업계획서와 예산 쓰는 법, 선정 뒤 정산까지 정리한 <a href="../guide/">가이드</a>를 함께 두었어요.</p>

<h2>꼭 확인해 주세요</h2>
<p>정리한 내용은 확인한 날 기준이며, 주최 기관이 내용을 바꾸거나 마감을 연장할 수 있어요. <strong>신청 전에는 반드시 공식 공고를 확인</strong>하고, 신청과 문의는 각 주최 기관으로 해 주세요. {esc(site_name)}는 공고를 낸 기관이 아니며 선정 결과와는 관계가 없어요. 비용을 요구하는 연락을 받으셨다면 <a href="../safety/">안전하게 이용하기</a>를 먼저 봐 주세요.</p>

<h2>사이트 이용</h2>
<ul>
<li>회원가입 없이 무료로 이용할 수 있어요.</li>
<li>찜한 공고는 이용자의 기기(브라우저)에만 저장돼요.</li>
<li>사이트 운영을 위해 광고가 표시될 수 있어요. 자세한 내용은 <a href="../terms/">이용약관</a>과 <a href="../privacy/">개인정보처리방침</a>을 확인해 주세요.</li>
</ul>
{contact_block}
</main>
"""


CONTACT_TOPICS = (
    ("report", "놓친 공고 제보",
     "여기에 없는 지원사업·공모사업 공고를 알려 주세요. 공식 공고를 확인한 뒤 올려요.",
     "공고 제목:\r\n\r\n주최 기관:\r\n\r\n공식 공고 주소:\r\n\r\n전할 말:\r\n"),
    ("fix", "공고 정보 수정 요청",
     "마감일·신청 자격 등이 공식 공고와 다르면 알려 주세요. 공고 화면의 \"정보가 달라요\"를 누르면 어느 공고인지 함께 적혀요.",
     "공고 제목 또는 주소:\r\n\r\n다른 부분:\r\n\r\n공식 공고에서 확인한 내용:\r\n"),
    ("source", "공고 게시판 추가 요청",
     "기관·재단에서 공모 공고를 꾸준히 올리는 게시판이 있다면 알려 주세요. 매일 확인하는 목록에 넣을게요.",
     "기관 이름:\r\n\r\n공고 게시판 주소:\r\n\r\n전할 말:\r\n"),
    ("partner", "광고·제휴 문의",
     "복지기관·비영리단체에 알리고 싶은 내용이나 함께할 방법을 적어 보내 주세요.",
     "기관·업체 이름:\r\n\r\n문의 내용:\r\n"),
    ("etc", "오류·개인정보·기타 문의",
     "화면 오류, 개인정보에 관한 문의 등 무엇이든 보내 주세요. 어떤 화면에서 무엇이 이상했는지 적어 주시면 확인하기 쉬워요.",
     "문의 내용:\r\n\r\n(오류라면) 쓰신 기기와 화면 주소:\r\n"),
)


def contact(site_name, settings):
    email = settings.get("contact_email", "")
    if not email:
        return """
<main id="main" class="frame content prose">
<h1>문의하기</h1>
<p class="lead">문의 창구를 준비하고 있어요. 공고 신청과 자격 문의는 각 공고의 주최 기관으로 해 주세요.</p>
</main>
"""
    greeting = f"안녕하세요, {site_name}에 문의드려요.\r\n\r\n"
    topics = "".join(
        f'<section class="contact-topic" id="{key}"><h2>{esc(name)}</h2><p>{esc(text)}</p>'
        f'<a class="button secondary" href="{esc(mailto(email, f"[{site_name}] {name}", greeting + body))}">'
        f'{esc(name)} 메일 보내기</a></section>'
        for key, name, text, body in CONTACT_TOPICS)
    report = ""
    if settings.get("report_url"):
        report = (f'<p>메일 대신 <a href="{esc(settings["report_url"])}" target="_blank" rel="noopener noreferrer">'
                  '제보 양식</a>으로 보내셔도 돼요.</p>')
    return f"""
<main id="main" class="frame content prose">
<h1>문의하기</h1>
<p class="lead">{esc(site_name)}에 관한 문의는 이메일 <a href="mailto:{esc(email)}">{esc(email)}</a>로 받아요. 아래 버튼을 누르면 적을 칸이 채워진 메일이 열려요.</p>
<p class="note-box"><strong>공고 신청·자격·선정 결과 문의는 받지 않아요.</strong> {esc(site_name)}는 공고를 낸 기관이 아니라서 답을 드릴 수 없어요. 각 공고의 "공식 공고 보기"에 있는 주최 기관 연락처로 문의해 주세요.</p>
{topics}
{report}
<h2>보내기 전에 알아 두세요</h2>
<ul>
<li>보내 주신 메일 주소와 내용은 답장하는 데만 쓰고, 처리가 끝나면 지워요.</li>
<li>이름·전화번호 같은 개인정보는 적지 않으셔도 돼요.</li>
<li>혼자 운영하는 사이트라 답장까지 며칠 걸릴 수 있어요.</li>
<li>{esc(site_name)}는 먼저 연락하거나 비용을 요구하지 않아요. 이런 연락을 받으셨다면 <a href="../safety/">안전하게 이용하기</a>를 봐 주세요.</li>
</ul>
</main>
"""


def terms(site_name, settings):
    contact = contact_html(settings)
    contact_line = (f"<h2>문의</h2><p>이 약관에 관한 문의: {contact}</p>" if contact else "")
    return f"""
<main id="main" class="frame content prose">
<h1>이용약관</h1>
<p class="lead">{esc(site_name)}(이하 "사이트")를 이용할 때 지켜 주실 내용과 사이트가 책임지는 범위를 정리했어요.</p>

<h2>제1조 (목적)</h2>
<p>이 약관은 사이트가 제공하는 공고 모아보기 서비스의 이용 조건과 운영자·이용자의 권리와 의무를 정하는 것을 목적으로 해요.</p>

<h2>제2조 (서비스 내용)</h2>
<ul>
<li>정부·지자체·공공기관·민간 재단이 공개한 지원사업·공모사업·수행기관 모집 공고와 공모전 안내를 찾아 짧게 정리하고 공식 공고로 연결해요.</li>
<li>공고 검색과 분야·지역별 모아보기, 찜하기, 캘린더 추가, 공유, 앱 설치 기능과 실무 가이드를 제공해요.</li>
<li>사이트는 공고를 직접 내거나 신청을 받지 않아요.</li>
</ul>

<h2>제3조 (이용)</h2>
<p>사이트는 회원가입 없이 누구나 무료로 이용할 수 있어요. 사이트를 이용하면 이 약관에 동의한 것으로 봐요.</p>

<h2>제4조 (정보의 정확성과 책임의 범위)</h2>
<ul>
<li>사이트의 공고 정보는 확인한 날 기준으로 정리한 것이며, 주최 기관이 내용을 바꾸거나 마감을 연장·취소할 수 있어요.</li>
<li>신청 자격, 지원 규모, 마감일 등은 <strong>반드시 주최 기관의 공식 공고로 확인</strong>해 주세요. 사이트의 정리 내용과 공식 공고가 다르면 공식 공고가 우선해요.</li>
<li>사이트는 정확한 정보를 위해 노력하지만, 정리 과정의 오류나 늦은 반영으로 생긴 신청 누락·탈락 등에 대해서는 운영자의 고의 또는 중대한 과실이 없는 한 책임지지 않아요.</li>
<li>공고의 선정, 지원금 지급, 사업 운영에 관한 책임은 공고를 낸 주최 기관에 있어요.</li>
</ul>

<h2>제5조 (저작권)</h2>
<ul>
<li>공고 원문과 첨부파일의 권리는 각 주최 기관에 있어요. 사이트는 원문을 옮기지 않고 공식 공고로 연결해요.</li>
<li>사이트가 직접 정리한 문구, 가이드 글, 화면 구성의 권리는 운영자에게 있어요.</li>
<li>기관 내부 업무나 동료에게 알리는 용도로 공고 링크와 정리 내용을 공유하는 것은 자유롭게 할 수 있어요. 가이드 글을 옮길 때는 출처({esc(site_name)})와 주소를 밝혀 주세요.</li>
<li>사이트 내용을 통째로 복제해 다른 서비스에 다시 게시하거나 상업적으로 이용하려면 먼저 문의해 주세요.</li>
</ul>

<h2>제6조 (이용자가 하지 말아야 할 일)</h2>
<ul>
<li>사이트 이름을 사칭해 연락하거나 비용을 요구하는 행위</li>
<li>사이트에 지나친 부담을 주는 자동 접속·대량 수집</li>
<li>광고를 일부러 반복해 누르는 등 광고 운영을 방해하는 행위</li>
<li>그 밖에 법령을 어기거나 다른 이용자의 이용을 방해하는 행위</li>
</ul>

<h2>제7조 (광고)</h2>
<p>사이트는 운영비 마련을 위해 Google 애드센스, 텐핑 등 광고를 표시할 수 있어요. 텐핑 광고는 "광고"라고 표시하며, 이용자가 그 링크로 신청하면 운영자가 광고업체로부터 대가를 받아요. 광고 내용과 광고주가 제공하는 상품·서비스는 사이트가 보증하지 않으며, 광고와 관련한 거래는 이용자와 광고주 사이의 일이에요. 광고 쿠키에 관한 내용은 <a href="../privacy/">개인정보처리방침</a>에 있어요.</p>

<h2>제8조 (외부 사이트 연결)</h2>
<p>공고마다 주최 기관의 공식 사이트로 연결돼요. 연결된 사이트의 내용과 이용은 그 사이트의 약관과 정책을 따릅니다.</p>

<h2>제9조 (서비스의 변경과 중단)</h2>
<p>운영자는 사이트의 기능과 내용을 바꾸거나, 점검·장애·운영상의 사정으로 서비스를 잠시 또는 완전히 중단할 수 있어요. 무료 서비스이므로 이로 인한 손해는 운영자의 고의 또는 중대한 과실이 없는 한 책임지지 않아요.</p>

<h2>제10조 (약관의 변경)</h2>
<p>약관을 바꿀 때는 바뀐 내용과 적용일을 이 페이지에 알려 드려요.</p>

<h2>제11조 (준거법)</h2>
<p>이 약관은 대한민국 법률에 따라 해석해요.</p>
{contact_line}
<h2>부칙</h2>
<p>이 약관은 {TERMS_DATE}부터 적용돼요.</p>
</main>
"""


def safety(site_name, settings):
    contact = ("" if not settings.get("contact_email") else
               '<p>사이트에 올라온 공고가 의심스러우면 <a href="../contact/#fix">문의하기</a>로 알려 주세요. 확인해서 바로 내릴게요.</p>')
    return f"""
<main id="main" class="frame content prose">
<h1>안전하게 이용하기</h1>
<p class="lead">공모사업과 보조금을 미끼로 한 사칭·사기가 있어요. 신청 전에 아래 내용을 확인해 주세요.</p>

<h2>{esc(site_name)}는 이런 일을 하지 않아요</h2>
<ul>
<li>공고 신청을 받거나 대신 접수하지 않아요.</li>
<li>등록비·심사비·수수료 등 어떤 비용도 요구하지 않아요.</li>
<li>먼저 전화·문자·메신저로 연락해 선정이나 지원금을 약속하지 않아요.</li>
</ul>

<h2>이런 연락은 의심해 주세요</h2>
<ul>
<li><strong>신청비·보증금·심사비를 먼저 내라는 요구.</strong> 공공기관과 재단의 공모사업은 신청할 때 돈을 받지 않는 것이 일반적이에요.</li>
<li><strong>"선정을 보장한다", "아는 심사위원이 있다"는 대행 제안.</strong> 성공 보수나 수수료를 요구하는 대행·컨설팅은 선정과 관계가 없고, 사실과 다른 서류로 신청하면 기관이 책임을 지게 돼요.</li>
<li><strong>개인 명의 계좌로 입금하라는 요구.</strong></li>
<li><strong>문자·메신저 링크로 앱 설치나 기관 정보·인증서 입력을 요구하는 경우.</strong></li>
<li><strong>공식 게시판에서 찾을 수 없는 공고.</strong> 공문처럼 꾸민 파일만 돌고 있다면 의심해 보세요.</li>
</ul>

<h2>진짜 공고인지 확인하는 법</h2>
<ol>
<li>공고를 낸 기관의 홈페이지에 직접 들어가 공지·공고 게시판에 같은 공고가 있는지 봐요. 정부 부처와 지자체 홈페이지는 대부분 주소가 <strong>go.kr</strong>로 끝나요.</li>
<li>받은 연락에 적힌 번호가 아니라, 기관 홈페이지에 있는 대표번호로 전화해 확인해요.</li>
<li>첨부파일은 공식 게시판에서 받아요. 메일이나 메신저로 받은 실행 파일(.exe 등)이나 출처를 모르는 문서는 열지 않아요.</li>
<li>{esc(site_name)}의 공고는 모두 "공식 공고 보기"로 원래 게시판에 연결돼요. 연결된 주소가 공고를 낸 기관의 주소인지 한 번 더 확인해 주세요.</li>
</ol>

<h2>보조금은 정해진 대로 써 주세요</h2>
<p>지원금을 공고·협약과 다른 용도로 쓰거나 서류를 꾸며 받으면 지원금을 돌려줘야 하고, 이후 공모 참여가 제한되거나 처벌받을 수 있어요. 집행 기준이 헷갈리면 주최 기관에 먼저 물어보는 것이 안전해요. 선정 뒤 챙길 일은 <a href="../guide/after-selection/">선정된 뒤 해야 할 일</a> 가이드에 정리했어요.</p>

<h2>피해를 입었거나 의심될 때</h2>
<ul>
<li>돈을 보냈다면 바로 <strong>112</strong>(경찰)과 보낸 은행에 연락해 지급정지를 요청하세요.</li>
<li>사이버 사기 신고: 경찰청 사이버범죄 신고시스템 <a href="https://ecrm.police.go.kr" target="_blank" rel="noopener noreferrer">ecrm.police.go.kr</a></li>
<li>스미싱·개인정보 침해 상담: 한국인터넷진흥원 국번 없이 <strong>118</strong></li>
<li>보조금 부정수급 신고: 국민권익위원회 국번 없이 <strong>1398</strong>, <a href="https://www.clean.go.kr" target="_blank" rel="noopener noreferrer">청렴포털</a></li>
</ul>
{contact}
</main>
"""


def privacy(site_name, settings):
    contact = contact_html(settings)
    email = settings.get("contact_email", "")
    contact_line = (f"<p>개인정보 보호책임자: {esc(site_name)} 운영자 · 문의 {contact}</p>" if contact
                    else "<p>개인정보 관련 문의는 사이트 하단의 문의 방법으로 해 주세요.</p>")
    collect = "<p>사이트는 회원가입, 로그인, 댓글 기능이 없으며 이름·연락처 등 개인정보를 직접 수집하지 않아요.</p>"
    if email:
        collect += """
<p>다만 이용자가 문의 메일을 보내는 경우 아래 정보를 처리해요.</p>
<ul>
<li><strong>처리하는 정보:</strong> 보낸 사람의 메일 주소, 메일에 적은 이름과 내용</li>
<li><strong>처리 목적:</strong> 문의 답변, 공고 제보·수정 요청 처리</li>
<li><strong>보유 기간:</strong> 답변과 처리가 끝나면 지체 없이 삭제해요. 다만 법령에 따라 보관해야 하는 경우에는 그 기간 동안 보관해요.</li>
<li>메일은 Google의 Gmail로 주고받으며, 메일 서비스의 처리는 <a href="https://policies.google.com/privacy?hl=ko" target="_blank" rel="noopener noreferrer">Google 개인정보처리방침</a>을 따릅니다.</li>
<li>문의 내용은 다른 사람에게 제공하지 않아요.</li>
</ul>"""
    sections = [
        ("수집하는 개인정보", collect),
        ("이용자 기기에 저장하는 정보", """
<ul>
<li><strong>찜한 공고:</strong> 이용자가 찜한 공고 번호를 이용자 브라우저의 저장공간(localStorage)에만 저장해요. 사이트 운영자나 서버로 전송되지 않아요.</li>
<li><strong>앱 설치·오프라인 보기:</strong> 앱처럼 설치하거나 다시 방문할 때 빨리 열리도록 사이트 화면 파일을 브라우저에 저장해요. 개인정보는 담기지 않아요.</li>
<li>브라우저 설정에서 사이트 데이터를 삭제하면 위 정보가 모두 지워져요.</li>
</ul>"""),
        ("자동으로 처리되는 접속 정보", """
<p>사이트는 GitHub Pages(GitHub, Inc.)에서 제공돼요. 보안과 서비스 운영을 위해 GitHub가 접속자의 IP 주소 등 접속 기록을 처리할 수 있으며, 이는 <a href="https://docs.github.com/ko/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="noopener noreferrer">GitHub 개인정보 처리방침</a>을 따릅니다. 사이트 운영자는 이 기록을 받거나 보관하지 않아요.</p>"""),
        ("광고와 쿠키", """
<ul>
<li>사이트는 운영비 마련을 위해 Google 애드센스와 텐핑 광고를 표시할 수 있어요.</li>
<li>텐핑 광고는 글과 링크로만 보여 줘요. 링크를 누르면 텐핑과 광고주의 사이트로 이동하며, 그곳에서 신청 실적 확인을 위한 접속 정보와 이용자가 직접 입력한 정보가 처리될 수 있어요. 이 정보의 처리는 <a href="https://tenping.kr/Common/Privacy" target="_blank" rel="noopener noreferrer">텐핑 개인정보처리방침</a>과 광고주의 방침을 따르고, 사이트 운영자는 이용자가 입력한 정보를 받지 않아요.</li>
<li>Google을 비롯한 제3자 광고 사업자는 쿠키를 사용하여 이용자가 이 사이트나 다른 사이트를 방문한 기록을 바탕으로 광고를 표시할 수 있어요.</li>
<li>Google은 광고 쿠키를 사용해 이용자의 이 사이트 및 다른 사이트 방문 정보를 바탕으로 맞춤 광고를 제공할 수 있어요. 자세한 내용은 <a href="https://policies.google.com/technologies/ads?hl=ko" target="_blank" rel="noopener noreferrer">Google 광고 정책</a>에서 확인할 수 있어요.</li>
<li>맞춤 광고는 <a href="https://adssettings.google.com/" target="_blank" rel="noopener noreferrer">Google 광고 설정</a>에서 끌 수 있고, 제3자 사업자의 맞춤 광고 쿠키는 <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener noreferrer">aboutads.info</a>에서 거부할 수 있어요.</li>
<li>브라우저 설정에서 쿠키 저장을 거부하거나 삭제할 수 있어요. 이 경우에도 사이트의 공고 검색은 그대로 이용할 수 있어요.</li>
</ul>"""),
        ("외부 사이트 연결", """
<p>공고마다 주최 기관의 공식 공고·신청 페이지로 연결돼요. 연결된 사이트의 개인정보 처리는 그 사이트의 방침을 따릅니다.</p>"""),
    ]
    if settings.get("report_url"):
        sections.append(("공고 제보 양식", """
<p>공고 제보는 외부 설문 양식(구글 설문지 등)으로 받아요. 제보에는 이름·연락처를 적지 않아도 되며, 적으신 경우 답변 외의 용도로 쓰지 않고 처리가 끝나면 지체 없이 삭제해요. 양식 서비스의 개인정보 처리는 해당 서비스의 방침을 따릅니다.</p>"""))
    sections += [
        ("개인정보 보호책임자와 문의", contact_line),
        ("권익침해 구제 방법", """
<p>개인정보 침해에 대한 신고나 상담이 필요하면 아래 기관에 문의할 수 있어요.</p>
<ul>
<li>개인정보침해신고센터: <a href="https://privacy.kisa.or.kr" target="_blank" rel="noopener noreferrer">privacy.kisa.or.kr</a> · 국번 없이 118</li>
<li>개인정보분쟁조정위원회: <a href="https://www.kopico.go.kr" target="_blank" rel="noopener noreferrer">www.kopico.go.kr</a> · 1833-6972</li>
<li>대검찰청 사이버수사과: 국번 없이 1301</li>
<li>경찰청 사이버수사국: <a href="https://ecrm.police.go.kr" target="_blank" rel="noopener noreferrer">ecrm.police.go.kr</a> · 국번 없이 182</li>
</ul>"""),
        ("방침의 변경", f"<p>이 방침은 {POLICY_DATE}부터 적용돼요. 내용이 바뀌면 이 페이지에 바뀐 날짜와 함께 알려 드려요.</p>"),
    ]
    body = "\n".join(f"<h2>{number}. {name}</h2>{text}" for number, (name, text) in enumerate(sections, 1))
    return f"""
<main id="main" class="frame content prose">
<h1>개인정보처리방침</h1>
<p class="lead">{esc(site_name)}(이하 "사이트")는 「개인정보 보호법」에 따라 이용자의 개인정보를 보호하고, 관련 고충을 신속하게 처리하기 위해 다음과 같이 개인정보처리방침을 둡니다.</p>
{body}
</main>
"""
