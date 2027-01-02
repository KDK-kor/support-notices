"""실무 가이드 글. /guide/ 목록과 /guide/<slug>/ 글 페이지를 만든다.

글은 운영자가 직접 쓴 일반 안내다. 특정 공고의 기준을 옮기지 않고, 공고마다 다르다는 점을 함께 적는다.

기본 글 6편은 아래 GUIDES에 있고, 매일 더하는 글은 content/guides/YYYY-MM-DD-<slug>.html 파일이다.
파일 맨 위 --- 사이에 title, summary, date, category를 적고 그 아래에 본문 HTML을 쓴다.
date가 오늘(한국 시간) 이후인 글은 그날이 될 때까지 싣지 않는다.
"""
import html
import re
from datetime import date
from pathlib import Path

POSTS_DIR = Path(__file__).resolve().parents[1] / "content" / "guides"
CATEGORIES = ("신청 준비", "사업계획서", "예산·정산", "선정 뒤 운영", "기관 운영", "제도·용어", "분야별 팁")
ALLOWED_TAGS = {"p", "h2", "h3", "ul", "ol", "li", "strong", "em", "a", "table", "thead", "tbody",
                "tr", "th", "td", "blockquote", "br"}
MIN_BODY = 1500
RELATED = 5


GUIDES = (
    {
        "slug": "first-application",
        "title": "처음 공모사업에 신청할 때 확인할 7가지",
        "summary": "공고를 찾았다면 사업계획서를 쓰기 전에 신청 자격, 지역, 자부담, 중복 지원 제한부터 확인해요.",
        "body": """
<p>마음에 드는 공고를 찾으면 바로 사업계획서부터 쓰고 싶어져요. 하지만 며칠 걸려 쓴 계획서가 신청 자격 하나 때문에 접수조차 안 되는 일이 생각보다 흔해요. 공고문을 처음 열었을 때 아래 일곱 가지를 먼저 확인해 보세요.</p>

<h2>1. 우리 기관이 신청 자격에 맞나요?</h2>
<p>공고마다 신청할 수 있는 기관의 형태가 정해져 있어요. "사회복지법인 및 비영리법인", "고유번호증이 있는 비영리단체", "비영리민간단체 등록 단체", "OO시설로 신고된 기관"처럼 적혀 있죠. 법인인지, 고유번호증만 있는지, 시설 신고가 되어 있는지에 따라 신청 가능 여부가 달라져요. 설립 연수(예: 설립 1년 이상)나 최근 결산 실적을 요구하는 공고도 있어요.</p>

<h2>2. 신청 가능 지역은 무엇을 기준으로 하나요?</h2>
<p>"OO시 소재 기관"이라고 하면 보통 기관의 주소(등록된 소재지)를 기준으로 해요. 반면 사업 대상자가 그 지역 주민이어야 한다는 뜻인 경우도 있어요. 본부와 지부가 다른 지역에 있다면 어느 주소로 신청하는지도 확인해 두세요.</p>

<h2>3. 지원 규모와 자부담</h2>
<p>기관당 최대 지원액과 함께 자부담(기관이 직접 부담하는 비율)이 있는지 봐요. 자부담이 있다면 현금만 인정하는지, 인건비나 공간 같은 현물도 인정하는지에 따라 준비할 것이 달라져요.</p>

<h2>4. 중복 지원 제한</h2>
<p>같은 해에 같은 재단의 다른 사업을 받고 있으면 신청할 수 없거나, 이미 다른 기관에서 지원받는 사업과 같은 내용이면 안 되는 경우가 많아요. 현재 진행 중인 지원사업 목록을 정리해 두면 판단이 빨라져요.</p>

<h2>5. 사업 기간이 우리 일정과 맞나요?</h2>
<p>"협약일로부터 그해 12월까지"처럼 실제로 운영할 수 있는 기간이 짧을 수 있어요. 선정 발표와 협약 시기를 고려하면 몇 달 만에 사업을 마쳐야 할 수도 있으니, 계획한 프로그램 횟수가 그 안에 가능한지 따져 보세요.</p>

<h2>6. 제출 방법과 서류</h2>
<p>온라인 시스템으로만 받는 공고는 기관 회원가입과 승인에 시간이 걸릴 수 있어요. 마감 직전에 가입하면 승인이 늦어 접수하지 못할 수 있으니 미리 가입해 두세요. 법인 등기부등본, 고유번호증, 정관, 결산서, 시설 신고증처럼 발급에 시간이 드는 서류도 목록을 만들어 먼저 챙겨요.</p>

<h2>7. 마감 시각</h2>
<p>마감일만 보지 말고 시각까지 확인하세요. 오후 6시에 접수를 닫는 공고도 많아요. 마감일에는 접속이 몰려 시스템이 느려지기도 하니 하루 이틀 먼저 내는 것이 안전해요. {site}에서는 공고 화면의 "구글 캘린더에 마감일 추가"로 마감 하루 전 알림을 받을 수 있어요.</p>

<h2>헷갈리면 주최 기관에 물어보세요</h2>
<p>공고문에 담당자 연락처가 있어요. 자격이 애매하면 추측하지 말고 문의하는 것이 가장 빠르고 정확해요. 물어본 날짜와 답변 내용을 적어 두면 나중에 근거가 돼요.</p>
""",
    },
    {
        "slug": "proposal",
        "title": "공모사업 사업계획서 쓰는 순서",
        "summary": "심사 기준을 먼저 읽고, 필요성–목표–내용–평가가 한 줄로 이어지도록 쓰는 방법을 정리했어요.",
        "body": """
<p>사업계획서는 "좋은 일을 하겠다"는 글이 아니라 "이 돈으로 이 문제를 이만큼 바꾸겠다"를 보여 주는 글이에요. 심사위원은 짧은 시간에 많은 계획서를 읽기 때문에, 묻는 것에 바로 답하는 계획서가 유리해요.</p>

<h2>1. 심사 기준부터 읽어요</h2>
<p>공고문에는 대개 평가 항목과 배점이 있어요(예: 사업 필요성, 사업 내용의 구체성, 수행 역량, 예산의 적정성). 계획서 목차와 분량을 이 배점에 맞춰 나누면 빠뜨리는 항목이 없어요. 주어진 서식이 있다면 칸을 지우거나 순서를 바꾸지 말고 그대로 채워요.</p>

<h2>2. 필요성: 근거를 보여 주세요</h2>
<p>"지역에 어르신이 많아 지원이 필요하다"보다 "우리 동 65세 이상 1인 가구가 OO명이고, 기관 이용자 조사에서 OO%가 식사를 거른다고 답했다"가 설득력이 있어요. 근거는 세 가지를 섞으면 좋아요.</p>
<ul>
<li>공식 통계: 국가통계포털(KOSIS), 지자체 사회조사·복지 실태조사</li>
<li>기관 자료: 이용자 욕구조사, 상담 기록에서 나온 수치</li>
<li>현장 사례: 개인정보를 가린 짧은 사례 한두 개</li>
</ul>

<h2>3. 목표: 잴 수 있게 써요</h2>
<p>목표는 "몇 명에게 몇 회를 했다"는 <strong>산출 목표</strong>와 "그 결과 무엇이 얼마나 달라졌다"는 <strong>성과 목표</strong>로 나눠 쓰는 경우가 많아요. 예를 들어 "참여자 20명 대상 12회기 운영"은 산출, "참여자의 사회적 고립감 점수 사전 대비 10% 감소"는 성과예요. 성과 목표에는 무엇으로 잴지(척도, 설문, 관찰)를 함께 적어요.</p>

<h2>4. 사업 내용: 누가, 언제, 몇 번</h2>
<p>프로그램마다 대상, 인원, 횟수, 진행자, 장소를 적어요. 대상자를 어떻게 모집하고 중도 탈락을 어떻게 줄일지도 쓰면 실현 가능성이 높아 보여요. 월별 추진 일정표를 붙이면 한눈에 들어와요.</p>

<h2>5. 평가 계획</h2>
<p>사전·사후 설문, 만족도 조사, 출석률처럼 3번에서 정한 목표를 확인할 방법을 적어요. 측정 시점(첫 회기, 마지막 회기)과 담당자를 정해 두면 실제 사업 때도 편해요.</p>

<h2>6. 예산과 연결</h2>
<p>사업 내용에 나온 활동마다 예산 항목이 있어야 하고, 예산에 있는 항목은 사업 내용에 근거가 있어야 해요. 예산 짜는 법은 <a href="../budget/">사업 예산 짤 때 주의할 점</a>에 따로 정리했어요.</p>

<h2>7. 지속성</h2>
<p>지원이 끝난 뒤 이 활동이 어떻게 이어지는지(자조모임으로 전환, 지역 자원 연계, 기관 자체 사업화)를 적으면 좋은 점수를 받기 쉬워요.</p>

<h2>내기 전 마지막 점검</h2>
<ul>
<li>분량 제한과 글꼴·서식 조건을 지켰나요?</li>
<li>필요성 → 목표 → 내용 → 평가 → 예산이 한 줄로 이어지나요?</li>
<li>기관 이름, 숫자, 날짜가 서로 맞나요? 다른 공모에 낸 계획서를 고쳐 쓸 때 이전 기관명이 남는 실수가 많아요.</li>
<li>사업을 모르는 동료가 읽어도 무엇을 하는지 이해되나요?</li>
</ul>
""",
    },
    {
        "slug": "budget",
        "title": "공모사업 예산 짤 때 주의할 점",
        "summary": "편성 기준 확인, 산출 근거 쓰기, 자부담 표시까지 예산서에서 자주 지적받는 부분을 모았어요.",
        "body": """
<p>예산서는 사업계획서에서 가장 꼼꼼하게 보는 부분 가운데 하나예요. 선정된 뒤에는 이 예산대로 집행하고 정산해야 하니, 처음부터 실제로 쓸 수 있는 금액으로 짜는 것이 중요해요.</p>

<h2>1. 예산 편성 기준을 먼저 찾아요</h2>
<p>공고문이나 첨부된 사업 안내서에 편성 기준이 있는 경우가 많아요. 인건비를 전체의 몇 % 이하로 제한하거나, 장비 구입(자산취득비)을 막거나, 식비·다과비 단가를 정해 두기도 해요. 기준은 주최 기관마다 다르므로 지난번 공모 예산을 그대로 쓰지 말고 이번 공고의 기준에 맞춰 다시 확인하세요.</p>

<h2>2. 산출 근거는 단가 × 수량 × 횟수로</h2>
<p>"강사비 1,200,000원"보다 "강사비 100,000원 × 1명 × 12회 = 1,200,000원"처럼 계산식을 보여 주세요. 단가는 견적서, 기관 내부 기준, 주최 기관이 정한 기준 단가 가운데 무엇을 따랐는지 밝히면 더 좋아요.</p>

<h2>3. 비목을 정확히 나눠요</h2>
<p>비목 이름은 주최 기관마다 조금씩 다르지만 대체로 인건비, 사업비(프로그램비), 운영비, 자산취득비 같은 식으로 나뉘어요. 같은 지출을 어느 비목에 넣는지가 공고마다 다를 수 있으니 안내서의 예시를 따르세요. 정산할 때 비목 사이 금액 이동에는 승인이 필요한 경우가 많아요.</p>

<h2>4. 자부담과 부가가치세</h2>
<ul>
<li>자부담이 있다면 지원금과 자부담을 칸을 나눠 표시하고, 합계가 공고 비율에 맞는지 확인해요.</li>
<li>견적 금액에 부가가치세가 들어 있는지 확인해요. 빠뜨리면 실제 집행할 때 돈이 모자라요.</li>
</ul>

<h2>5. 사업 내용과 한 줄로 맞춰요</h2>
<p>예산의 모든 항목은 사업계획서의 활동과 연결돼야 해요. 계획서에 없는 활동의 비용이 있거나, 계획서에 있는 활동의 비용이 없으면 감점되기 쉬워요.</p>

<h2>6. 감액될 때를 대비해요</h2>
<p>선정되면서 예산이 깎이는 일도 있어요. 꼭 필요한 활동과 줄일 수 있는 활동의 순서를 미리 정해 두면 협약 단계에서 빠르게 조정할 수 있어요.</p>

<h2>7. 집행까지 생각해요</h2>
<p>지원금은 전용 계좌와 카드로 쓰고, 지출마다 증빙을 남기도록 요구하는 경우가 많아요. 현금 지급이 많은 항목(예: 참여자 사례비)은 증빙 방법을 미리 확인해 두세요. 선정 뒤 일은 <a href="../after-selection/">선정된 뒤 해야 할 일</a>에 정리했어요.</p>
""",
    },
    {
        "slug": "funding-types",
        "title": "정부·지자체·재단 공모, 무엇이 다를까",
        "summary": "국고보조, 지방보조, 공동모금회 배분, 민간 재단, 수행기관 모집의 차이와 준비할 점을 비교했어요.",
        "body": """
<p>같은 "공모사업"이라도 돈이 어디서 나오는지에 따라 신청 방식, 집행 규칙, 정산 부담이 달라요. 종류별 특징을 알면 우리 기관에 맞는 공고를 고르기 쉬워요.</p>

<h2>정부 부처·공공기관 공모 (국고보조금)</h2>
<ul>
<li>법령과 보조금 관리 규정에 따라 운영돼 집행 기준이 엄격한 편이에요.</li>
<li>국고보조사업은 대개 국고보조금통합관리시스템(e나라도움)으로 신청·집행·정산해요. 처음이라면 기관 등록과 사용법을 미리 익혀 두세요.</li>
<li>지원 규모가 크고 여러 해 이어지는 사업도 있지만, 서류와 정산 부담도 커요.</li>
</ul>

<h2>지자체 공모 (지방보조금)</h2>
<ul>
<li>시·도, 시·군·구가 내는 공모로, 대개 그 지역에 있는 기관만 신청할 수 있어요.</li>
<li>집행과 정산은 지자체가 정한 방법과 시스템을 따라요. 공고의 안내를 확인하세요.</li>
<li>지역 문제를 잘 아는 기관이 유리하고, 담당 공무원과 소통하기도 비교적 쉬워요.</li>
</ul>

<h2>사회복지공동모금회 배분사업</h2>
<ul>
<li>국민 성금을 복지기관에 나누는 사업으로, 전국 단위 공모와 시·도 지회(지역 사랑의열매)의 공모가 있어요.</li>
<li>사회복지 현장의 프로그램 사업에 맞춘 공모가 많아 복지기관이 자주 찾는 곳이에요.</li>
<li>배분 분야와 신청 자격, 신청 시스템은 해마다 공고에서 확인하세요.</li>
</ul>

<h2>민간 재단·기업 사회공헌 공모</h2>
<ul>
<li>재단의 설립 목적과 관심 주제에 맞는 사업을 뽑아요. 재단 소개와 지난 선정 사업을 먼저 살펴보면 방향을 잡기 좋아요.</li>
<li>서류는 비교적 간단하지만 면접이나 현장 방문을 하는 곳도 있어요.</li>
<li>예산 기준이 유연한 경우가 있지만, 이것도 공고마다 달라요.</li>
</ul>

<h2>수행기관·위탁기관 모집</h2>
<ul>
<li>지원금을 받는 것이 아니라 정해진 사업을 맡아 운영할 기관을 뽑는 공고예요. 예를 들어 지자체의 돌봄·일자리 사업을 운영할 기관을 모집하는 식이에요.</li>
<li>전담 인력, 사무 공간, 비슷한 사업 운영 경험 같은 요건이 붙는 경우가 많아요.</li>
<li>선정되면 협약이나 계약을 맺고 정해진 지침에 따라 운영해요.</li>
</ul>

<h2>어떤 공고부터 볼까요?</h2>
<p>처음이라면 지원 규모가 크지 않고 서류가 간단한 지역 공모나 민간 재단 공모로 경험을 쌓는 기관이 많아요. {site}에서는 분야와 지역으로 공고를 나눠 볼 수 있어요. <a href="../../">공고 찾아보기</a></p>
""",
    },
    {
        "slug": "after-selection",
        "title": "선정된 뒤 해야 할 일: 협약부터 정산까지",
        "summary": "협약, 전용 계좌, 사업 변경 승인, 증빙 모으기, 결과 보고와 정산까지 선정 이후 챙길 일을 순서대로 정리했어요.",
        "body": """
<p>선정 소식은 시작일 뿐이에요. 지원금을 받은 뒤에는 약속한 대로 사업을 운영하고, 쓴 돈을 증명해야 해요. 처음 선정된 기관이 놓치기 쉬운 부분을 순서대로 정리했어요.</p>

<h2>1. 협약</h2>
<p>협약 전에 사업계획과 예산을 고쳐 내라는 요청을 받을 수 있어요. 협약서에는 사업 기간, 지원 금액, 변경 절차, 보고 일정, 위반 시 환수 조건이 적혀 있으니 끝까지 읽고 기관 안에서 공유해 두세요.</p>

<h2>2. 전용 계좌와 카드</h2>
<p>지원금만 따로 관리하는 계좌와 카드를 만들라고 요구하는 경우가 많아요. 다른 사업비와 섞이지 않게 하고, 이자가 생기면 어떻게 처리하는지도 확인해요(반납을 요구하는 경우가 많아요).</p>

<h2>3. 계획이 바뀌면 먼저 승인받아요</h2>
<p>프로그램 내용, 일정, 비목 사이 금액을 바꿔야 할 때는 쓰기 전에 주최 기관의 승인을 받는 것이 원칙이에요. 승인 없이 바꿔 쓴 돈은 정산 때 인정받지 못할 수 있어요.</p>

<h2>4. 증빙은 그때그때 모아요</h2>
<ul>
<li>지출 증빙: 카드 전표, 세금계산서, 견적서, 거래명세서</li>
<li>활동 증빙: 참여자 명단과 서명, 활동 사진, 회의록, 강사 이력과 수령 확인</li>
<li>참여자의 이름·사진을 남길 때는 개인정보 수집·이용과 사진 촬영에 대한 동의를 먼저 받아요.</li>
</ul>
<p>사업이 끝난 뒤 한꺼번에 모으려면 빠진 서류를 다시 받기 어려워요. 회기마다 폴더를 만들어 정리해 두세요.</p>

<h2>5. 중간·결과 보고</h2>
<p>사업계획서에 적은 목표와 비교해 실적을 보고해요. 사전·사후 측정을 계획했다면 빠뜨리지 말고 같은 도구로 재야 비교가 돼요. 목표에 못 미쳤다면 이유와 개선 방안을 솔직하게 적는 편이 다음 공모에도 도움이 돼요.</p>

<h2>6. 정산</h2>
<p>쓰고 남은 돈과 인정받지 못한 지출은 돌려줘야 해요. 정산 서식과 마감일, 사용하는 시스템(국고보조사업은 대개 e나라도움)을 미리 확인해 두세요.</p>

<h2>7. 서류 보관</h2>
<p>증빙 서류는 협약서나 관련 규정에 정한 기간 동안 보관해야 해요. 보관 기간이 여러 해인 경우가 많으니 사업 이름과 연도로 묶어 보관하세요.</p>

<h2>다음 공모로 이어 가기</h2>
<p>결과보고서의 성과와 참여자 반응은 다음 사업계획서의 가장 좋은 근거가 돼요. 사업이 끝나면 잘된 점과 아쉬운 점을 짧게 적어 두세요.</p>
""",
    },
    {
        "slug": "how-to-use",
        "title": "{site} 사용법: 기능 한눈에 보기",
        "summary": "분야·지역 모아보기, 이번 주 마감, 찜, 캘린더 알림, 앱 설치까지 사이트 기능을 한 번에 소개해요.",
        "body": """
<p>{site}는 복지기관과 비영리단체가 신청할 수 있는 공고를 매일 모아요. 바쁜 실무자가 빠르게 필요한 공고를 찾도록 만든 기능을 소개할게요.</p>

<h2>검색과 필터</h2>
<p>첫 화면에서 기관 이름이나 사업 이름으로 검색하고, 분야·지역·접수 상태로 좁혀 볼 수 있어요. 마감이 지난 공고는 첫 화면에 나오지 않아요.</p>

<h2>분야·지역 모아보기</h2>
<p>첫 화면의 분야·지역 버튼을 누르면 노인, 아동·청소년, 장애인처럼 분야별 또는 지역별로 모은 페이지가 열려요. 페이지 아래에는 최근 마감된 공고도 흐리게 남겨 두어 내년 공모를 미리 준비할 때 참고할 수 있어요.</p>

<h2>이번 주 마감</h2>
<p>위쪽 메뉴의 "이번 주 마감"에서 이번 주에 접수가 끝나는 공고와 최근 7일 동안 새로 올라온 공고를 한눈에 볼 수 있어요. 동료에게 보낼 수 있게 목록을 글로 복사하는 기능도 있어요.</p>

<h2>찜하기</h2>
<p>공고의 ♡를 누르면 찜한 공고에 모여요. 찜 목록은 쓰고 있는 기기에만 저장되므로 회원가입이 필요 없어요. 다른 기기에서는 따로 찜해야 해요.</p>

<h2>마감일 알림</h2>
<p>공고 화면에서 "구글 캘린더에 마감일 추가"를 누르거나 캘린더 파일(.ics)을 받으면 마감 하루 전에 알림을 받을 수 있어요.</p>

<h2>공유하기</h2>
<p>공고 화면의 "공유하기"나 "링크 복사"로 단체 대화방에 바로 보낼 수 있어요.</p>

<h2>앱처럼 설치하기</h2>
<p>휴대폰 브라우저에서 "앱 설치" 버튼이나 브라우저 메뉴의 "홈 화면에 추가"를 누르면 앱처럼 아이콘이 생겨요. 한 번 본 화면은 인터넷이 약할 때도 열려요.</p>

<h2>공모전</h2>
<p>기관 공모와 별도로, 개인과 팀이 참가하는 영상·디자인·글·아이디어 공모전은 <a href="../../contests/">공모전</a> 페이지에 모았어요.</p>

<h2>정보가 다르면 알려 주세요</h2>
<p>공고 화면의 "정보가 달라요"를 누르면 어느 공고인지 적힌 메일이 열려요. 놓친 공고 제보도 <a href="../../contact/">문의하기</a>에서 받아요.</p>
""",
    },
)


def esc(value):
    return html.escape(value, quote=True)


def fill(text, site_name):
    return text.replace("{site}", esc(site_name))


def title_of(guide, site_name):
    return guide["title"].replace("{site}", site_name)


def parse_post(text, name=""):
    """--- 머리말 --- 과 본문 HTML로 된 글 파일을 읽는다. 형식이 틀리면 ValueError."""
    text = text.lstrip("\ufeff").replace("\r\n", "\n")
    match = re.match(r"---\n(.*?)\n---\n(.*)\Z", text, re.S)
    if not match:
        raise ValueError(f"{name}: 맨 위에 --- 로 감싼 머리말이 없어요")
    post = {}
    for line in match.group(1).splitlines():
        if line.strip():
            key, sep, value = line.partition(":")
            if not sep:
                raise ValueError(f"{name}: 머리말 줄 형식이 틀렸어요: {line}")
            post[key.strip()] = value.strip()
    post["body"] = match.group(2).strip() + "\n"
    stem = Path(name).stem
    post.setdefault("slug", stem[11:] if re.match(r"\d{4}-\d{2}-\d{2}-", stem) else stem)
    return post


def problems(post):
    """글이 사이트에 실을 수 있는 모양인지 검사한다. 문제 목록을 돌려준다."""
    found = []
    for key in ("title", "summary", "date", "category"):
        if not post.get(key):
            found.append(f"{key}가 비었어요")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", post.get("slug", "")):
        found.append("slug는 영문 소문자·숫자·하이픈만 써요")
    try:
        date.fromisoformat(post.get("date", ""))
    except ValueError:
        found.append("date는 YYYY-MM-DD로 써요")
    if post.get("category") and post["category"] not in CATEGORIES:
        found.append(f"category는 {', '.join(CATEGORIES)} 중 하나예요")
    body = post.get("body", "")
    if len(re.sub(r"<[^>]+>", "", body)) < MIN_BODY:
        found.append(f"본문이 {MIN_BODY}자보다 짧아요")
    if "<h2>" not in body:
        found.append("본문에 소제목(<h2>)이 없어요")
    for tag, attrs in re.findall(r"<\s*/?\s*([a-zA-Z0-9]+)([^>]*)>", body):
        if tag.lower() not in ALLOWED_TAGS:
            found.append(f"쓸 수 없는 태그: {tag}")
        elif attrs.strip() and not (tag.lower() == "a" and re.fullmatch(
                r'\s*href="(https://[^"\s<>]+|\.\./(\.\./)?[a-z0-9/-]*)"\s*', attrs)):
            found.append(f"쓸 수 없는 속성: <{tag}{attrs}>")
    if "{site}" in post.get("title", "") + post.get("summary", ""):
        found.append("제목·요약에는 {site}를 쓰지 않아요")
    return found


def load_posts(today, folder=POSTS_DIR):
    """오늘까지 날짜가 된 글을 최신순으로. 틀린 글이 있으면 빌드를 멈춘다."""
    posts, errors = [], []
    fixed = {guide["slug"] for guide in GUIDES}
    for path in sorted(Path(folder).glob("*.html")) if Path(folder).is_dir() else ():
        try:
            post = parse_post(path.read_text(encoding="utf-8"), path.name)
        except ValueError as error:
            errors.append(str(error))
            continue
        errors += [f"{path.name}: {text}" for text in problems(post)]
        if post["slug"] in fixed or post["slug"] in {p["slug"] for p in posts}:
            errors.append(f"{path.name}: slug {post['slug']}가 겹쳐요")
        posts.append(post)
    if errors:
        raise ValueError("가이드 글 오류\n" + "\n".join(errors))
    published = [post for post in posts if date.fromisoformat(post["date"]) <= today]
    return sorted(published, key=lambda post: (post["date"], post["slug"]), reverse=True)


def link_list(items, site_name, prefix):
    return "".join(
        f'<li class="guide-item"><a href="{prefix}{item["slug"]}/"><strong>{esc(title_of(item, site_name))}</strong>'
        f'<span>{esc(item["summary"])}</span></a></li>'
        for item in items)


def index(site_name, posts=()):
    recent = groups = ""
    if posts:
        groups = "".join(
            f'<h3>{esc(name)}</h3><ul class="guide-list">{link_list(group, site_name, "")}</ul>'
            for name in CATEGORIES
            if (group := [post for post in posts if post["category"] == name]))
        recent = f"""
<h2>새로 올린 글</h2>
<ul class="guide-list">{link_list(posts[:RELATED * 2], site_name, "")}</ul>"""
        groups = f"""
<h2>주제별로 보기</h2>
{groups}"""
    return f"""
<main id="main" class="frame content prose">
<h1>실무 가이드</h1>
<p class="lead">공모사업을 처음 맡은 복지기관·비영리단체 실무자를 위해 신청 준비부터 정산까지 정리했어요. 기준은 공고마다 다르니, 실제 신청할 때는 꼭 공고문을 함께 확인해 주세요.</p>
{recent}
<h2>기본 가이드</h2>
<ul class="guide-list">{link_list(GUIDES, site_name, "")}</ul>{groups}
</main>
"""


def related(guide, posts):
    """같은 주제 글을 먼저, 모자라면 최근 글로 채운다."""
    others = [post for post in posts if post["slug"] != guide["slug"]]
    same = [post for post in others if post.get("category") and post["category"] == guide.get("category")]
    rest = [post for post in others if post not in same]
    return (same + rest)[:RELATED]


def article(guide, site_name, posts=(), partner=""):
    others = "".join(
        f'<li><a href="../{other["slug"]}/">{esc(title_of(other, site_name))}</a></li>'
        for other in GUIDES if other["slug"] != guide["slug"])
    more = related(guide, posts)
    more_html = (f'<h2>함께 읽으면 좋은 글</h2><ul>' + "".join(
        f'<li><a href="../{post["slug"]}/">{esc(post["title"])}</a></li>' for post in more) + "</ul>") if more else ""
    return f"""
<main id="main" class="frame content prose">
<p class="crumbs"><a href="../">실무 가이드</a></p>
<article>
<h1>{esc(title_of(guide, site_name))}</h1>
<p class="lead">{esc(guide["summary"])}</p>
{fill(guide["body"], site_name)}
<p class="note-box">이 글은 일반적인 안내예요. 신청 자격, 예산 기준, 정산 방법은 공고와 주최 기관마다 다르니 반드시 해당 공고문과 안내서를 따르세요.</p>
</article>
{more_html}
<h2>기본 가이드</h2>
<ul>{others}</ul>
{partner}
</main>
"""
