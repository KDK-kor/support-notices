# 복지공모 모아 (폴더·저장소 이름: 지원사업 모음, support-notices)

사회복지기관과 비영리단체가 복지 분야의 사업비 지원·공모사업과 수행기관 모집 공고를 찾는 한국어 사이트입니다. 사회복지, 청소년, 장애인, 아동, 노인, 가족·여성, 다문화, 문화예술, 디지털·IT, 지역공동체 분야를 다룹니다. 방문자는 검색·필터로 공고를 찾은 뒤 주최 기관의 공식 사이트로 이동합니다.

## 1. 내 컴퓨터에서 열기

이 폴더에는 정적 웹사이트의 소스가 들어 있습니다. Python 3.9 이상이면 필요한 라이브러리를 따로 설치하지 않아도 됩니다. 데이터베이스나 상시 실행 서버가 없어 GitHub Pages로 첫 버전을 운영할 수 있습니다.

1. VS Code에서 **파일 → 폴더 열기**로 이 폴더를 열고 **터미널 → 새 터미널**을 선택합니다.
2. 터미널에 아래 두 줄을 차례로 입력합니다.
3. 브라우저에서 [http://localhost:8000](http://localhost:8000)을 엽니다. 서버를 끄려면 터미널에서 `Ctrl+C`를 누릅니다.

```sh
python3 scripts/build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Windows에서는 위 명령의 `python3`을 `py -3`으로 바꾸면 됩니다. Python이 없다면 [Python 공식 다운로드](https://www.python.org/downloads/)에서 설치합니다. `8000`을 이미 사용하는 프로그램이 있다면 명령어와 브라우저 주소를 둘 다 `8001`로 바꾸세요.

처음 화면에 접수 중인 항목이 0건일 수 있습니다. **전체 상태 보기**를 누르면 마감되었거나 마감일을 확인해야 하는 실제 공고도 볼 수 있습니다. 검색·상세를 테스트하려면 아래 명령으로 개발용 예시를 따로 빌드하고 [http://localhost:8001](http://localhost:8001)을 엽니다. `dist-demo`에는 가상 공고 표시가 붙고 광고가 비활성화됩니다. 배포 워크플로는 `dist`만 게시합니다.

```sh
python3 scripts/build.py --demo
python3 -m http.server 8001 --bind 127.0.0.1 --directory dist-demo
```

## 2. 공고 등록과 수정

`data/notices.csv`를 UTF-8 CSV로 저장합니다. 머리글은 그대로 두고 공고마다 한 줄을 쓰세요. Excel에서 저장할 때는 **CSV UTF-8(쉼표로 분리)**를 고르고, 날짜 열을 텍스트로 지정하면 형식이 바뀌는 문제를 피할 수 있습니다. 쉼표가 들어가는 값은 큰따옴표로 감쌉니다. 예제는 `data/demo.csv`에서 볼 수 있습니다.

| 열 | 입력 방법 |
| --- | --- |
| `source`, `source_id` | `data/sources.json`에 등록된 출처 코드와 원본 공고 번호. 수정·연장 시 기존 값을 유지합니다. |
| `title`, `organization` | 공고명과 주최 기관명 |
| `fields` | 사회복지, 청소년, 장애인, 아동, 노인, 가족·여성, 다문화, 문화예술, 디지털·IT, 지역공동체, 고용·일자리 중 하나 이상. 여러 개면 `장애인\|아동`처럼 입력합니다. 문화예술·디지털·IT 공고는 복지기관·비영리단체가 신청할 수 있거나 복지 대상자를 위한 사업만 등록합니다(일반 기업 지원 제외). |
| `eligibility`, `regions` | 신청 가능한 기관·단체의 조건과 신청 가능 지역을 별도로 입력합니다. 전주시 한정이면 지역 필터는 `전북`, 자격에는 전주시 조건을 적습니다. 군산 한정도 `전북`으로 적고 자격에 군산시 조건을 적습니다(예전 값 `군산`은 자동으로 `전북`이 됩니다). 전국 공고는 `전국`으로 탐색합니다. |
| `amount`, `conditions` | 기관당 지원 금액·현물 규모와 별도로 확인한 지원 조건. 총사업비만 발표되면 기관당 금액을 비워 둡니다. |
| `start`, `end` | 한국 시간 기준 `YYYY-MM-DD` 또는 `YYYY-MM-DDTHH:MM`. 날짜만 있으면 시작일 00:00부터 마감일 밤까지로 표시합니다. 일별 접수 시간과 예외는 `conditions`에 적습니다. 마감일은 첨부 공고문까지 열어 찾아 적습니다. 끝내 확인하지 못했거나 정해진 날짜가 없으면 비웁니다. 시작일을 모르고 마감일만 알면 접수 중으로 봅니다. |
| `official_url`, `apply_url` | 공식 공고의 HTTPS 주소. 별도 공식 신청 주소가 확인됐을 때만 `apply_url`을 추가합니다. |
| `checked_on` | 공식 공고를 마지막으로 확인한 한국 날짜 `YYYY-MM-DD` |
| `added_on` | 이 사이트에 처음 올린 한국 날짜 `YYYY-MM-DD`. 새 행은 `checked_on`과 같게 적고 정정할 때는 바꾸지 않습니다. 처음 올린 뒤 3일 동안 **NEW**가 붙고, 7일 동안 **이번 주 마감·새 공고** 페이지의 새 공고에 나옵니다. 비우면 `checked_on`을 씁니다. 자동 수집 공고는 처음 수집된 날이 저절로 기록됩니다. |
| `end_note` | 정해진 마감일이 없을 때 "마감일 원문 확인" 대신 보여 줄 20자 안의 안내(예: `모집이 차면 마감`). `end`가 있으면 비웁니다. |
| `ad_reviewed` | 기본은 공란. 자격·지역·기관당 지원 규모·마감·지원 조건을 직접 확인해 충분히 정리했고 해당 콘텐츠에 광고를 붙일 수 있는 경우에만 `yes`입니다. |

확인하지 못한 값은 빈칸으로 두면 화면에 **원문 확인**이 표시됩니다. 공고문과 첨부파일은 복제하지 않고 확인한 사실과 공식 링크만 등록합니다. 사업비 지원·수행기관 모집만 등록합니다. 채용, 선정 결과, 행사 공고는 제외합니다.

정정·마감 연장은 기존 행에서 필요한 값을 고치고 `checked_on`을 갱신한 뒤 다시 빌드합니다. 같은 출처 ID 또는 같은 공식 URL은 한 건으로 표시됩니다. 주최 기관이 정정 공고를 새 주소로 게시했다면 동일 사업인지 확인한 후 기존 수동 행의 ID를 유지하며 주소를 수정합니다. 자동 공고를 직접 보강할 때는 같은 `source`, `source_id`로 CSV에 전체 행을 추가합니다. 그 행은 API 값보다 우선하므로 이후 마감 연장도 CSV에서 함께 검토합니다.

## 2-1. 공모전

영상·디자인·글처럼 개인이나 팀이 참가하는 공모전은 `data/contests.csv`에 적고, 사이트의 **공모전**(`/contests/`)에만 나옵니다. 지원사업 목록·RSS·이번 주 마감에는 섞이지 않습니다.

| 열 | 입력 방법 |
| --- | --- |
| `contest_id` | 영문 소문자·숫자·하이픈으로 정한 고유 이름. 정정할 때 바꾸지 않습니다(주소와 찜이 이 값에 묶입니다). |
| `title`, `organization` | 공모전 이름과 주최 |
| `fields` | 기획·아이디어, 영상·영화, 사진, 디자인·캐릭터, 웹툰·만화, 글·문학, 이름·표어, 미술·공예, 음악·공연, 광고·마케팅, IT·AI, 논문·과학, 건축·공간, 기타 중 하나 이상(`\|`로 구분) |
| `audience` | 누구나, 어린이, 청소년, 대학생, 성인, 기관·단체. 제한이 없으면 `누구나`, 나이 제한이 있으면 해당하는 대상을 모두 적습니다. 확인하지 못하면 비웁니다. |
| `eligibility`, `prize`, `summary` | 참가 자격, 상금·혜택, 내용. 확인한 사실만 짧게 직접 씁니다. |
| `start`, `end` | 한국 시간 `YYYY-MM-DD` 또는 `YYYY-MM-DDTHH:MM`. 모르면 비웁니다. |
| `official_url` | 주최 측 안내의 HTTPS 주소. 공모전 모음 사이트 주소는 넣지 않습니다. |
| `welfare` | 장애·건강·인권·환경·나눔 등 복지·공익 주제이거나 복지 대상자가 참가하는 공모전이면 `yes` |
| `checked_on`, `added_on` | 마지막 확인일과 처음 올린 날 |

참가비가 있거나 주최가 분명하지 않은 공모전, 서포터즈·대외활동·이벤트 응모는 넣지 않습니다. 마감 뒤 60일이 지난 공모전은 화면에서 빠집니다.

## 2-2. 실무 가이드 글

`/guide/`의 기본 글 6편은 `scripts/guides.py`의 `GUIDES`에 있습니다. 매일 더하는 글은 `content/guides/YYYY-MM-DD-영문-slug.html` 파일 하나가 한 편입니다.

```
---
title: 글 제목
summary: 목록과 검색 결과에 나오는 한두 문장 요약
date: 2026-12-17
category: 신청 준비
---
<p>본문 HTML…</p>
<h2>소제목</h2>
```

- `category`는 신청 준비, 사업계획서, 예산·정산, 선정 뒤 운영, 기관 운영, 제도·용어, 분야별 팁 중 하나입니다.
- 본문은 1,500자 이상, `<h2>` 소제목이 있어야 합니다. 쓸 수 있는 태그는 p, h2, h3, ul, ol, li, strong, em, a, table 계열, blockquote, br이고 속성은 `<a href="https://…">`·`<a href="../slug/">`만 됩니다. 본문의 `{site}`는 사이트 이름으로 바뀝니다.
- `date`가 오늘(한국 시간) 이후인 글은 그날 빌드부터 실립니다. 미리 써 두어도 됩니다.
- 형식이 틀리거나 slug가 겹치면 빌드가 멈춥니다.
- 주제 목록은 `content/guides/topics.md`입니다. 매일 10:30 Claude 예약 작업(`daily-guide-post`)이 여기서 한 주제를 골라 한 편을 쓰고 GitHub에 올립니다.

## 3. 매일 자동 수집과 새 출처 추가

조사 결과와 기관별 공식 링크는 [출처 조사표](SOURCES.md)에 있습니다. 기업마당 공식 API의 RSS 형식부터 연결했습니다. 공고 ID, 제목, 소관 기관, 명확한 접수 기간, 공식 공고·신청 주소를 가져옵니다. 지원 자격·기관당 금액·신청 지역은 API에서 확인하기 어려워 빈칸으로 둡니다. 제목과 기관 모집 기준이 모두 맞는 공고만 선별하므로 제목에 관련 분야가 없는 공고는 CSV로 보완하세요.

1. [기업마당 지원사업정보 API](https://www.bizinfo.go.kr/apiDetail.do?id=bizinfoApi)의 **사용신청**에서 인증키를 발급받습니다. 공개·광고 환경에 가져올 항목의 이용 범위가 애매하다면 [기업마당 저작권 정책](https://www.bizinfo.go.kr/biz/bizd/selectBIZD120View.do)과 발급 안내를 확인합니다.
2. GitHub 저장소의 **Settings → Secrets and variables → Actions → Secrets**에서 `BIZINFO_API_KEY`를 추가합니다. 키를 CSV·소스·커밋에 넣지 않습니다.
3. **Actions → 지원사업 수집 및 배포 → Run workflow**로 첫 수집을 실행합니다. 이후 `.github/workflows/publish.yml`이 기본 브랜치 `main`에서 매일 **08:17 한국 시간**에 실행됩니다. GitHub 대기열에 따라 늦어질 수 있습니다.
4. 성공 시 `data/automatic.json`에 공고와 출처별 성공 시각이 저장됩니다. API 오류가 나면 그 파일을 그대로 두고 직전 데이터로 배포합니다. 실패는 Actions 결과에도 표시됩니다. API에서 항목이 내려간 사유는 알 수 없으므로 기존 항목은 저장해 두며, 확인된 마감일이 지나면 화면에서 자동으로 마감됩니다.

**국고보조사업 공모 API.** [공공데이터포털](https://www.data.go.kr/data/15156853/openapi.do)에서 **기획예산처_국고보조금 공모사업 상세**를 활용신청하고, 마이페이지의 일반 인증키를 GitHub Secret `DATA_GO_KR_API_KEY`로 넣습니다. 같은 예약 실행에서 올해·내년 사업연도 공모를 받아, 분야 단어가 있고 기관·단체가 신청하는 공모만 `bojo` 출처로 저장합니다. 공고명·소관 부처·접수 기간·보조금통합포털 공고 링크만 쓰고, 지원 자격·금액·신청 지역은 빈칸으로 둡니다.

**기관 RSS 자동 수집.** `data/sources.json`에서 `feed` 설정이 있는 출처(`mode: "rss"`)는 같은 예약 실행에서 RSS를 받아 옵니다. 인증키가 필요 없습니다. 지금은 보건복지부, 성평등가족부, 문화체육관광부, 국가아동권리보장원, 아름다운재단, 바보의나눔, 강원랜드사회공헌재단, 다음세대재단, 서울특별시가 대상입니다.

- **고르는 기준.** 제목의 분야 단어와 기관 대상 공모 표현(수행기관 모집, 공모사업 등)으로 고르고, 채용·선정 결과·포상·입찰·개인 선발 같은 글은 뺍니다. 기관 공모만 올리는 곳(`trusted: true`)은 제목에 기관 단어가 없어도 받고, 분야 단어가 없으면 `fields` 기본값을 씁니다.
- **마감일.** RSS 제목·요약에서 "접수기간", "신청기간", "마감일" 뒤의 날짜를 읽습니다. 없으면 `detail: true`인 출처만 robots.txt가 허용하는 공식 상세 페이지를 열어 날짜만 읽습니다(출처당 하루 10건). 본문은 저장하지 않습니다.
- **마감일.** 접수 기간은 RSS와 공식 상세 페이지에서 찾습니다. `sources.json`의 `posted_period`를 켠 출처(보건복지부·성평등가족부)는 게시판 표의 "기간" 칸도 읽습니다. 2026-12-17에 공고문 7건과 비교해 접수 기간과 날짜가 같은 것을 확인했습니다. `detail_replace`는 상세 페이지를 robots.txt가 허용하는 주소로 바꿔 엽니다. 그래도 빈 마감일은 매일 예약 작업이 첨부 공고문을 열어 같은 `source`·`source_id`로 CSV에 채웁니다.
- **정리.** 마감이 지난 공고는 새로 받지 않고, 마감 뒤 30일이 지나면 지웁니다. 마감일을 모르는 공고는 게시 후 45일까지만 두며 화면에 "마감일 확인"으로 표시합니다. 홈의 기본 보기 **신청 가능**에는 접수 중·접수 예정·마감일 확인 공고가 함께 나옵니다.
- **실패.** 한 출처가 실패해도 다른 출처의 결과는 저장하고, 실패한 출처는 직전 공고를 유지합니다. 모든 출처가 실패했을 때만 Actions가 실패로 표시됩니다.
- **RSS 출처 추가.** 출처에 `"mode": "rss"`와 `"feed": {"url": RSS 주소, "fields": [기본 분야], "trusted": 기관 공모만 올리는 곳인지, "id": 공고 번호가 든 주소 변수, "detail": 상세 페이지에서 날짜를 읽을지, "base": 상대 링크의 기준 주소}`를 넣습니다. RSS 링크가 `#view/번호`로 끝나면 `"fragment_id"`에 번호를 붙일 주소 변수 이름을 적습니다.

**같은 공고는 한 번만 보입니다.** 사이트를 만들 때 같은 출처 ID·같은 공식 링크는 물론, 출처가 달라도 제목이 같은 공고(말머리·띄어쓰기·"공고"·"안내"·"(수정)" 차이는 무시)를 하나로 합칩니다. 기관 이름이 다르면 마감일이 같거나 한쪽 마감일을 모를 때만 같은 공고로 봅니다. 합칠 때는 CSV에 직접 넣은 공고 > 마감일이 있는 공고 > 정보가 많은 공고 순으로 하나를 고르고, 빈 칸은 다른 쪽 값으로 채웁니다. 처음 보인 공고의 상세 페이지 주소는 바뀌지 않습니다.

로컬에서 수집할 때는 터미널 세션에 `BIZINFO_API_KEY`, `DATA_GO_KR_API_KEY` 환경 변수를 설정한 다음 `python3 scripts/collect.py`와 `python3 scripts/build.py`를 실행합니다. 키가 없으면 수집을 건너뛰고 현재 파일로 빌드합니다. 배포에 사용하는 브랜치에 이름이 다르거나 봇이 커밋할 수 없는 보호 규칙이 있으면 워크플로의 `main`과 쓰기 권한을 저장소 설정에 맞게 조정합니다. 공개 저장소가 60일 동안 활동이 없으면 GitHub에서 예약 실행을 끌 수 있으므로 Actions 탭에서 다시 활성화하면 됩니다. [GitHub 예약 실행 공식 안내](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

**출처를 추가하려면** 공식 공고 게시판, 이용 조건, API·RSS 문서, 반환 항목을 [출처 조사표](SOURCES.md)에 적습니다. `data/sources.json`에 기관 코드와 `name`, `mode`, `url`을 추가합니다. 수동 출처는 `mode: "csv"`로 두고 CSV에 공고를 적으면 됩니다. 자동 출처는 응답을 `scripts/catalog.py`가 검증하는 형식으로 변환하는 코드를 추가하고, 출처별 성공 시각을 갱신합니다. 원본 ID가 유지되는 정정과 응답 오류 때 이전 데이터가 유지되는지 확인한 뒤 예약 작업에 넣습니다.

**매일 검색으로 새 공고 찾기.** Claude 데스크톱 앱의 예약 작업 `daily-notice-discovery`가 매일 오전 9시에 "공모사업", "수행기관 모집" 같은 검색어와 분야 이름으로 새 공고와 새 기관을 찾습니다. 공식 공고를 열어 확인한 것만 `data/notices.csv`에 추가하고, 처음 보는 기관은 `data/sources.json`과 `SOURCES.md`에 넣습니다. 기관 대상인지, 사업비 지원인지 애매한 공고는 `data/review.csv`에 남기니 가끔 열어 보고 등록하거나 지우세요. 실행 기록은 `logs/discovery/날짜.md`에 쌓입니다. 테스트와 빌드가 통과하면 바뀐 데이터와 기록만 GitHub에 커밋·푸시해 몇 분 뒤 사이트에 반영됩니다. 시작할 때 이 폴더에 커밋하지 않은 다른 변경이 있으면 올리지 않고 기록만 남깁니다. 이 작업은 이 컴퓨터에서 Claude 앱이 켜져 있을 때 실행되고, 꺼져 있었다면 다음에 앱을 열 때 실행됩니다. 실행할 때마다 Claude 사용량이 듭니다.

`AGENTS.md`는 다른 컴퓨터에서 작업할 때 AI가 읽는 운영 안내입니다. 매일 실행과 재수집은 Python과 GitHub Actions가 맡으므로 AI 호출 비용이 들지 않습니다. CSV 기관의 정식 신규 공고는 운영자가 직접 확인해 추가합니다.

## 4. 무료로 배포하고 공유하기

1. GitHub에서 빈 **Public** 저장소를 만들고 이름을 예를 들어 `support-notices`로 정하세요. GitHub Free의 공개 저장소에서 Pages를 사용할 수 있습니다. 공개 저장소는 파일과 커밋 기록도 공개됩니다.
2. [GitHub Desktop](https://desktop.github.com/)을 사용한다면 이 폴더를 로컬 저장소로 만든 뒤 **Publish repository**로 게시할 수 있습니다. 또는 아래 터미널 방법을 사용하세요. `내계정`과 저장소 이름을 실제 값으로 바꿉니다.

```sh
git init -b main
git add .
git commit -m "지원사업 사이트 첫 버전"
git remote add origin https://github.com/내계정/support-notices.git
git push -u origin main
```

3. GitHub 저장소에서 **Settings → Pages → Build and deployment → Source → GitHub Actions**를 선택하세요. 이어서 **Actions → 지원사업 수집 및 배포 → Run workflow**를 실행합니다.
4. 완료되면 **Settings → Pages**의 주소를 복사해 전달하세요. 기본 프로젝트 주소 형식은 `https://내계정.github.io/support-notices/`입니다. 공고 한 건만 공유할 때는 상세 페이지의 주소를 복사합니다. 방문자는 GitHub 계정 없이 열 수 있습니다. [GitHub Pages 배포 공식 안내](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-a-github-pages-site) · [GitHub Pages 사용 한도](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)

**다른 컴퓨터에서 편집하려면** GitHub Desktop의 **File → Clone repository**로 저장소를 내려받습니다. 작업 시작 때 **Fetch origin / Pull origin**, 수정 후 **Commit / Push origin**을 누릅니다. 저장소에 들어 있는 이 README와 `AGENTS.md`를 읽으면 같은 절차로 이어서 작업할 수 있습니다. 편집 권한을 줄 사람만 GitHub 저장소의 **Settings → Collaborators**에서 초대하세요. 자동 수집도 GitHub에 커밋하므로 어느 컴퓨터에서든 편집 전에 최신 변경 사항을 내려받으세요.

### 도메인

사이트 주소는 **https://bokjigongmo.kr** 입니다(2026-12-15 연결, 호스팅케이알에서 구입, 자동 연장 확인 필요).
- 호스팅케이알 DNS: A 레코드 4개(`185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`), `www` CNAME `kdk-kor.github.io`
- GitHub 저장소 Settings → Pages → Custom domain에 `bokjigongmo.kr`, Enforce HTTPS 켜짐
- 예전 주소 `kdk-kor.github.io/support-notices/`와 `www.bokjigongmo.kr`은 새 주소로 자동 이동합니다.

### 검색엔진 등록과 공유 미리보기

공개 주소를 알면 빌드가 `sitemap.xml`(전체 공고 주소), `rss.xml`(마감 전 공고 최근 50건), 정식 주소 태그, 카카오톡·SNS 공유 미리보기 태그(`og-image.png`)를 만듭니다. 홈 화면에는 구글 검색 결과의 사이트 이름·로고용 구조화 데이터도 넣습니다. 로고 원본은 `app/logo.svg`이고, 파비콘(`favicon.ico`·`favicon.svg`)·홈 화면 아이콘(`apple-touch-icon.png`, `icon-*.png`)·공유 이미지는 같은 모양으로 맞춰 두었습니다. 검색 결과 소개글은 `scripts/build.py`의 `SITE_DESCRIPTION`에서 고칩니다. `robots.txt`는 항상 만들고 404 페이지와 `--demo` 빌드는 검색에서 빠지도록 표시합니다. 공개 주소는 저장소 변수 `SITE_URL`이 있으면 그 값을, 없으면 GitHub Pages에 연결된 주소(지금은 `https://bokjigongmo.kr`)를 씁니다. 로컬에서 변수 없이 빌드하면 사이트맵과 RSS는 생략된다는 안내가 나옵니다.

| 저장소 변수 | 값 |
| --- | --- |
| `SITE_URL` | 선택. `https://도메인` 형식, 끝의 `/`는 없어도 됨 |
| `NAVER_SITE_VERIFICATION` | 네이버 서치어드바이저 **HTML 태그** 확인 방식의 `content` 값. 저장소 변수 대신 `data/site.json`의 `naver_site_verification`에 적어도 된다(지금은 여기에 있음). |
| `GOOGLE_SITE_VERIFICATION` | 구글 서치 콘솔 **HTML 태그** 확인 방식의 `content` 값 |

1. 배포 후 [네이버 서치어드바이저](https://searchadvisor.naver.com/)에 사이트를 등록하고, HTML 태그의 `content` 값만 `NAVER_SITE_VERIFICATION`에 넣고 다시 배포한 뒤 소유 확인을 누릅니다. **요청 → 사이트맵 제출**에 `sitemap.xml`, **RSS 제출**에 `rss.xml` 주소를 넣습니다.
2. [구글 서치 콘솔](https://search.google.com/search-console)에서 **URL 접두어** 속성으로 같은 방식으로 확인하고 **Sitemaps**에 `sitemap.xml`을 제출합니다.
3. 다음은 [웹마스터도구](https://webmaster.daum.net/), Bing은 [웹마스터 도구](https://www.bing.com/webmasters)에서 사이트를 등록합니다.
4. 공유 미리보기는 [카카오 공유 디버거](https://developers.kakao.com/tool/debugger/sharing)에서 주소를 넣어 확인합니다. 이미지를 바꾼 뒤에는 같은 화면에서 캐시를 초기화합니다.

검색엔진은 도메인 최상위의 `robots.txt`만 읽습니다. `https://내계정.github.io/저장소/` 같은 프로젝트 주소에서는 사이트맵을 서치어드바이저·서치 콘솔에 직접 제출하면 됩니다.

### 방문자를 위한 페이지와 기능

- **분야별·지역별 모아보기** (`field/노인 영문 이름/`, `region/지역 영문 이름/`): "노인 공모사업", "서울 지원사업"처럼 검색하는 사람이 바로 들어오는 페이지입니다. 신청 가능한 공고가 1건 이상인 분야·지역만 만들고 사이트맵에 넣습니다.
- **실무 가이드** (`guide/`): 기본 글 6편과 매일 더하는 글(README 2-2). 새 글 10편과 주제별 목록이 나오고, 글마다 같은 주제 글 5편을 잇습니다.
- **이번 주 마감·새 공고** (`weekly/`): 7일 안에 마감하는 공고와 최근 7일 동안 새로 올린 공고입니다. 아래 **글 복사하기**를 누르면 카카오톡 채널·단체 대화방·블로그에 붙여 넣을 소식 글이 복사됩니다. 글은 매일 빌드할 때 새로 만들어집니다.
- **찜하기**: 카드와 상세 페이지의 ♡를 누르면 그 기기의 브라우저에만 저장됩니다. 로그인이나 서버 저장은 없습니다. 상단 **찜한 공고**에서 모아 봅니다.
- **달력에 마감일 추가**: 마감일이 있는 공고 상세 페이지에 구글 캘린더 링크와 `deadline.ics`(마감 하루 전 알림 포함, 아이폰·아웃룩용)가 생깁니다.
- **공유**: 휴대폰에서는 **공유하기**로 카카오톡 등 설치된 앱으로 보내고, 모든 기기에서 **링크 복사**를 쓸 수 있습니다.
- **공고 제보**: `data/site.json`의 `report_url`에 구글 설문지 같은 제보 양식의 `https://` 주소를 넣으면 홈 아래와 모든 페이지 하단에 **놓친 공고 제보하기** 버튼이 생깁니다. 비워 두면 버튼이 나오지 않습니다. 제보는 공식 공고를 열어 확인한 뒤에만 등록합니다.

### 무료 사용 한도

[GitHub Pages 한도](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)는 사이트 크기 1GB, 저장소 1GB(권고), 월 전송량 100GB(권고), 배포 10분입니다(2026-12-16 확인). 이 사이트는 글자 위주라 1MB가 되지 않습니다. 빌드가 끝나면 사이트 크기가 출력되고, 300MB를 넘으면 경고하며 900MB를 넘으면 배포를 멈춥니다. 포스터·첨부파일은 저장소에 넣지 않고 링크만 겁니다.

GitHub Pages는 온라인 쇼핑몰이나 유료 서비스처럼 상거래가 주목적인 사이트에는 쓸 수 없습니다.

## 5. 애드센스

첫 버전은 광고가 꺼져 있습니다. 애드센스를 신청할 때는 **사이트 → 새 사이트**로 승인받을 주소를 등록합니다. Google이 안내하는 소유권 확인 방법은 애드센스 코드, `ads.txt`, 메타 태그입니다. 이 프로젝트는 송출을 꺼 둔 채 메타 태그 또는 `ads.txt`로 확인할 수 있습니다. [Google 사이트 연결 공식 안내](https://support.google.com/adsense/answer/7584263?hl=ko)

GitHub의 **Settings → Secrets and variables → Actions → Variables**에서 옵션을 설정하고 배포 작업을 다시 실행합니다. 다른 정적 호스팅의 경우 빌드 환경 변수로 동일한 이름을 지정합니다.

| 환경 변수 | 값 |
| --- | --- |
| `ADSENSE_PUBLISHER_ID` | 발급받은 `ca-pub-…` |
| `ADSENSE_VERIFY` | 메타 태그로 사이트를 확인할 경우 `true` |
| `ADSENSE_ADS_TXT` | `ads.txt`를 생성하려면 `true` |
| `ADSENSE_SLOT_ID` | 등록한 광고 단위 ID |
| `ADSENSE_ENABLED` | 사이트가 승인되고 실제 광고를 켤 때만 `true` |

저장소 변수 대신 `data/site.json`에 소문자 키(`adsense_publisher_id`, `adsense_verify`, `adsense_ads_txt`, `adsense_slot_id`, `adsense_enabled`)로 적어도 됩니다. 저장소 변수가 있으면 그쪽이 우선입니다. 지금은 `data/site.json`에 게시자 ID와 확인 태그·ads.txt 설정이 있고, 광고 송출(`adsense_enabled`)은 꺼져 있습니다.

`ads.txt`는 배포 결과의 최상위에 생성됩니다. 브라우저로 **도메인의 루트** `https://도메인/ads.txt`에 접속해서 계정의 `pub-…` 행이 보이는지 확인하세요. GitHub Pages 프로젝트 주소의 `/저장소/ads.txt`는 도메인 루트가 아니므로, 사이트 등록 가능 여부와 루트 제어를 확인하고 필요하면 루트에 게시되는 사이트나 본인 소유 도메인을 사용하세요. 도메인 구매는 무료 배포의 필수 단계가 아닙니다. [Google ads.txt 공식 가이드](https://support.google.com/adsense/answer/12171612?hl=ko)

사이트가 **준비** 상태가 된 후 광고를 켜세요. 광고는 두 가지로 나뉩니다.

- **목록 사이 광고(직접 배치):** 홈의 공고 목록에서 처음 6건 뒤(6건 이하면 목록 끝)에 1개, 이후 6건마다 1개씩 최대 3개가 나옵니다. 6건은 카드 3열·2열 격자에서 줄이 맞게 끝나는 수입니다. 검색·필터를 바꿔도 같은 자리의 광고를 다시 요청하지 않습니다. 상세 페이지는 `ad_reviewed`가 `yes`이고 정보가 채워진 공고만 공고 패널 바깥에 1개가 나옵니다.
- **모바일 전면 광고(자동 광고):** 애드센스 **광고 → 사이트별 → 수정**에서 자동 광고를 켜고, **페이지 내 광고는 끄고**, **오버레이 형식**에서 **전면 광고(비네트)만 켭니다**(앵커 광고는 선택). 같은 화면의 **전면 광고 추가 트리거 허용**은 끄는 것을 권장합니다. 사이트는 화면 폭이 768px 이상이면 사이트 안 링크에 `data-google-vignette="false"`를 붙여 PC에서는 전면 광고가 뜨지 않게 합니다. [Google 전면 광고 제외 안내](https://support.google.com/adsense/answer/17016693)

광고 설정을 바꾸기 전 콘텐츠 이용 조건도 확인하세요.

### 텐핑 광고

`data/partners.json`에 적습니다. `enabled`가 `true`일 때만 사이트에 나오고, `--demo` 빌드에서는 미리보기로 항상 나옵니다. `places`에는 `home`(홈의 공고 카드 사이)과 `guide`(가이드 글 아래)를 적습니다. 홈에는 적힌 순서대로 공고 4건 뒤에 첫 광고, 이후 공고 8건마다 하나씩 나오고, 가이드 글에는 먼저 적힌 1개만 나옵니다. `end`(마지막 날)가 지나면 저절로 사라지고, `mobile_only`가 `true`면 휴대폰 화면에만 나옵니다. 광고를 바꿀 때는 텐핑의 **소문내기 시 주의사항**에서 필수·금지 문구와 금지 채널을 확인하세요. 자기 광고 링크를 직접 눌러 신청하면 안 됩니다.

## 6. 변경 확인

```sh
python3 -m unittest discover -s tests
node --test tests/site.test.cjs
```

Node가 없는 컴퓨터에서도 사이트 빌드와 Python 검사는 실행할 수 있습니다. 자동 수집이 성공했는지는 GitHub 저장소의 **Actions** 탭에서 확인하세요. 실제 접수 자격과 시각은 항상 공식 공고가 기준입니다.
