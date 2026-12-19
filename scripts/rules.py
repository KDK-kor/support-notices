"""자동 수집이 함께 쓰는 공고 선별 규칙. 제목·요약에서 분야를 고르고 기관 대상 공모만 남긴다."""
import re
from html.parser import HTMLParser

from catalog import TOPICS

TOPIC_WORDS = {
    "사회복지": ("사회복지", "복지시설", "통합돌봄", "사회서비스", "복지사업", "생활돌봄", "긴급돌봄", "복지증진", "자활", "노숙인",
             "정신건강", "자살예방", "푸드뱅크", "복지관"),
    "청소년": ("청소년", "학교밖청소년"),
    "장애인": ("장애인", "장애아동", "발달장애", "장애청소년"),
    "아동": ("아동", "어린이", "지역아동센터", "다함께돌봄", "입양"),
    "노인": ("노인", "어르신", "고령자", "시니어", "경로당", "노인일자리", "치매"),
    "가족·여성": ("가족", "한부모", "여성", "경력단절", "아이돌봄", "출산", "보육"),
    "다문화": ("다문화", "이주민", "이주배경", "외국인주민", "결혼이민", "북한이탈", "탈북"),
    "문화예술": ("문화예술", "예술", "문화복지", "생활문화", "문화누리", "공연", "전시"),
    "디지털·IT": ("디지털", "정보화", "ICT", "인공지능", "AI", "소프트웨어", "정보통신", "스마트돌봄"),
    "지역공동체": ("지역공동체", "마을공동체", "공동체", "주민자치", "지역사회", "자원봉사", "사회적경제",
              "비영리민간단체", "공익활동", "시민사회"),
    "고용·일자리": ("취업", "구직", "일자리", "직업훈련", "직업능력", "고용서비스", "고용지원", "근로자", "노동자", "심리안정"),
}
INSTITUTIONS = re.compile(r"비영리|사회복지법인|복지시설|재단법인|사단법인|청소년(수련시설|기관)|"
                          r"지역아동센터|수행기관|수탁기관|운영기관|복지기관|사회복지기관|복지관|"
                          r"노인복지|시니어클럽|가족센터|다문화가족지원센터|문화예술단체|예술단체|"
                          r"민간단체|시민단체|공익단체|자원봉사센터|마을공동체|공익활동|사회적협동조합")
PROGRAMS = re.compile(r"지원사업|지원\s*공모|공모사업|보조사업|배분사업|지원금|"
                      r"(수행|운영|수탁|제공)\s*기관.{0,18}(모집|공모|선정 공고)|"
                      r"기관.{0,12}(모집|공모)|위탁.{0,12}(공모|모집)")
EXCLUDES = re.compile(r"채용|합격|선정\s*결과|심사\s*결과|행사\s*안내|참가자\s*모집|설명회|"
                      r"공모전|의견\s*수렴|입법예고|공고\s*취소|모집\s*취소|대상자.{0,30}모집|"
                      r"포상|수상|명단|공시송달|입찰|면접|발표|선발|현황")


def topics_in(title):
    return [topic for topic in TOPICS if any(word in title for word in TOPIC_WORDS[topic])]


class TextOnly(HTMLParser):
    """HTML에서 화면에 보이는 글자만 모은다. script·style 안의 글은 버린다."""

    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def text_only(value):
    parser = TextOnly()
    parser.feed(value or "")
    parser.close()
    return " ".join(" ".join(parser.parts).split())
