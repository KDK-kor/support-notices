# 지원사업 모음 작업 지침

- 운영 절차는 먼저 `README.md`, 출처 근거는 `SOURCES.md`를 확인한다.
- 매일 08:17 KST 자동 수집은 `.github/workflows/publish.yml`에서 `scripts/collect.py`로 실행한다. 인증키는 환경 변수 `BIZINFO_API_KEY`로만 전달한다.
- CSV 출처를 검토할 때 공식 게시판과 정정 공고를 열어 사업비 지원·수행기관 모집만 등록한다. 본문과 첨부는 복제하지 않는다. 모르는 값은 비우고, 신청 가능 지역은 실제 자격 조건으로 정한다.
- 마감일을 "원문 확인"으로 남기지 않는다. 자동 수집 공고도 마감일이 비면 본문과 첨부 바로보기를 열어 찾고, 같은 `source`·`source_id`로 CSV에 채운다. 정해진 날짜가 없으면 `end_note`에 적는다.
- 정정과 마감 연장은 기존 `source`, `source_id`를 사용한다. API 실패 시 `data/automatic.json`과 마지막 성공 시각을 보존한다.
- 개인·팀이 참가하는 공모전은 `data/contests.csv`에 넣고 `/contests/`에만 보여 준다(README "2-1. 공모전"). 지원사업 목록(`data/notices.csv`)과 섞지 않는다. 공모전 모음 사이트는 발견용으로만 쓰고 주최 측 안내를 확인한 것만 등록한다.
- 사이트는 무료 GitHub Pages로 운영한다. 한도는 사이트 1GB, 월 전송량 100GB(권고), 배포 10분이다. 포스터·첨부 같은 파일은 저장소에 넣지 않고 링크만 건다. 새 기능을 넣을 때 빌드 끝에 나오는 사이트 크기(MB)를 확인한다.
- 가상 공고는 `data/demo.csv`에만 넣는다. 애드센스 광고는 기본 비활성 상태를 유지한다.
- 변경 확인은 `python3 -m unittest discover -s tests`, `node --test tests/site.test.cjs`, `python3 scripts/build.py`로 한다. 필요하면 `--demo`를 사용해 모바일 화면을 확인한다.
- 매일 09:00 Claude 예약 작업(`daily-notice-discovery`)이 검색으로 새 공고·출처를 찾는다. 공식 공고를 열어 확인한 것만 `data/notices.csv`·`data/sources.json`에 넣고, 애매한 것은 `data/review.csv`에 남긴다. 공고를 모아 둔 게시판(복지넷 등)은 발견용으로만 쓰고 원 기관 공고를 출처로 단다. 결과는 `logs/discovery/YYYY-MM-DD.md`에 적는다. 같은 작업에서 텐핑 광고(`data/partners.json`)도 점검해 끝난 것은 빼고 맞는 것은 넣는다(기준은 README "텐핑 광고"). 테스트·빌드가 통과하면 `data/notices.csv`, `data/sources.json`, `data/review.csv`, `data/contests.csv`, `data/partners.json`, `SOURCES.md`, `logs/discovery/`만 커밋해 `main`에 푸시한다(강제 푸시 금지).
- 사이트 변경을 마치고 검사가 통과하면 `git pull --rebase` 후 커밋·푸시해 GitHub에 반영하고, 배포된 사이트에서 결과를 확인한다.
- 매일 10:30 Claude 예약 작업(`daily-guide-post`)이 `content/guides/topics.md`에서 주제 하나를 골라 가이드 글 한 편을 `content/guides/`에 쓴다(형식은 README "2-2"). 특정 공고의 기준을 옮기지 않고, 법령·제도 사실은 공식 출처를 열어 확인한 것만 쓴다. 테스트·빌드가 통과하면 `content/guides/`와 `logs/guides/`만 커밋해 `main`에 푸시한다(강제 푸시 금지).
- `data/sources.json`의 `mode: "rss"` 출처는 `scripts/feeds.py`가 매일 자동 수집한다. 이 출처의 공고는 CSV에 다시 넣지 않는다. 같은 공고를 CSV로 정정하면 같은 `source`·`source_id`를 쓴다.
- 같은 공고가 여러 출처에 있으면 `scripts/catalog.py`의 `merge_rows`가 빌드할 때 하나로 합친다(제목 비교는 `title_key`). 중복을 피하려고 자동 수집 공고를 CSV에서 지우거나 따로 막지 않는다.
