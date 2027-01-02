# 초기 수집 출처

2026년 12월 10일 공식 게시판과 공개된 연계 안내를 확인했습니다. CSV 출처는 각 공고의 신청 자격, 지역, 기관당 규모, 접수 기간, 공식 신청 링크를 개별 확인하여 공개된 사실을 짧게 정리합니다.

| 기관 | 공식 공고 주소 | API·RSS 및 이용 조건 | 가져올 수 있는 항목 |
| --- | --- | --- | --- |
| 기업마당 | [지원사업 공고](https://www.bizinfo.go.kr/web/lay1/bbs/S1T122C128/AS/74/list.do) | [지원사업정보 API](https://www.bizinfo.go.kr/apiDetail.do?id=bizinfoApi)는 키 발급 후 JSON·XML(RSS) 제공. 정책정보 개방은 마감 전 공고 위주. [저작권 정책](https://www.bizinfo.go.kr/biz/bizd/selectBIZD120View.do)은 기업마당 창작물의 재이용과 직접 수익화에 별도 조건을 둠. 연계 코드는 원문·설명·첨부를 저장하지 않음. | 공고 ID·제목·소관기관·명확한 접수 시작 및 마감·공식 공고 링크·별도 신청 링크. 제목에서 분야를 선별. 검색용 해시태그는 신청 자격의 지역 근거로 사용하지 않음. |
| 한국청소년활동진흥원 | [사업 공지](https://www.kywa.or.kr/pressinfo/notice_list.jsp?cate=BBE7BEF7) | 사업 게시판용 공개 API·RSS 미확인. [공식 이용약관](https://m.kywa.or.kr/sub.do?surl=customer%2Fterms)은 회원의 사전 승인 없는 영리 목적 복제·배포 등을 제한. CSV 관리. | 제목·기관, 신청 기간·대상·지원 내용 및 신청 안내. [등록 공고](https://www.kywa.or.kr/pressinfo/notice_view.jsp?no=36701)는 종료일이 정해지지 않아 접수 상태 원문 확인. |
| 전북 사랑의열매 | [전북지회](https://jeonbuk.chest.or.kr/main.do) · [사랑의열매 공모](https://csrhub.chest.or.kr/funds/chest) · [온라인 배분신청](https://proposal.chest.or.kr/) | 공개 공모 API·RSS와 자동 수집·재게시 허용 범위를 확인하지 못함. 전북지회의 배분공고 메뉴에는 배분 실적도 있으므로 신청 공모와 구별. CSV 관리. | 공모 상세에서 지회·기관 자격·지역·접수 기간·지원 규모·신청 경로 확인 후 등록. 이번 버전 등록 공고 없음. |
| 군산시 | [고시공고](https://eminwon.gunsan.go.kr/emwp/jsp/ofr/OfrNotAncmtLSub.jsp?not_ancmt_se_code=01,02,03,04,05) · [시정소식](https://www.gunsan.go.kr/main/m140) | 해당 게시판용 공개 API·RSS 미확인. [시정소식 공고 사례](https://www.gunsan.go.kr/main/m140/view/9833749?s_field=title)에 공공누리 4유형(출처 표시·상업 이용 금지·변경 금지) 명시. 게시물별 조건 확인. CSV 관리. | 공고 번호·주최 부서·실제 신청 지역·일정·자격과 금액. 일부 값은 공식 첨부에 있어 별도 확인 필요. 이번 버전 등록 공고 없음. |
| 전주시 | [고시·공고](https://www.jeonju.go.kr/planweb/board/list.9is?boardUid=9be517a7914528ce01930aa3ddc26cf0&contentUid=ff8080818990c349018b041a879f395a) | 해당 게시판용 공개 API·RSS 미확인. [등록 공고](https://www.jeonju.go.kr/planweb/board/view.9is?boardUid=9be517a7914528ce01930aa3ddc26cf0&contentUid=ff8080818990c349018b041a879f395a&dataUid=969c0221d9ae47f09cd0012eca8b47ba)에 공공누리 4유형 명시. 확인한 신청 사실과 공식 링크만 CSV에 등록. | 공고 번호·기관 자격·지역·접수 일자와 시각·방문 접수 조건. 기관당 지원 규모는 원문 확인. |
| 성남시(`seongnam`, 2026-12-15 추가) | [배움숲 공지사항](https://learning.seongnam.go.kr/index.do?menu_id=00003220) | 공개 API·RSS 미확인. 시청 미래교육과의 장애인 평생학습 공모가 올라옴. 강좌·강사 모집 글이 섞여 있어 공모만 골라 CSV 관리. | 사업명·지원대상(성남시 소재 기관)·기관당 지원금액·접수 기간과 마감 시각·접수 방법. |
| 서울 구로구(`guro`, 2026-12-19 추가) | [고시공고](https://www.guro.go.kr/www/selectBbsNttList.do?bbsNo=663&key=1791) | 공개 API·RSS 미확인. robots.txt는 검색과 일부 첨부 폴더만 막음. NABIS 목록에서 발견한 공고를 게시판 제목 검색으로 찾아 CSV 관리. | 공고 번호·접수 기간과 시각·접수 방법. 신청 자격·모집 분야는 첨부 공고문 미리보기(문서뷰어)에서 확인. |
| 경북 경주시(`gyeongju`, 2026-12-19 추가) | [고시/공고](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=423) | 공개 API·RSS 미확인. robots.txt는 이 게시판을 허용. NABIS 목록에서 발견한 공고를 게시판 제목 검색으로 찾아 CSV 관리. | 지원 대상·공동체당 지원 금액·접수 기간과 시각·접수 방법이 본문에 있음. |
| 경기 안산시(`ansan`, 2026-12-20 추가) | [새소식](https://www.ansan.go.kr/www/common/bbs/selectPageListBbs.do?bbs_code=B0214) · [고시/공고](https://www.ansan.go.kr/www/common/bbs/selectPageListBbs.do?bbs_code=WWW13) | 공개 API·RSS 미확인. robots.txt 전체 허용. 확인한 글은 공공누리 3유형(출처 표시·변경 금지). 응답이 느려 내장 브라우저로 확인해 CSV 관리. | 분야별 지원 금액·신청 기간과 시각·접수 방법이 본문에 있음. 신청 자격은 첨부 공고문 미리보기에서 확인. |
| 부산 서구(`bsseogu`, 2026-12-21 추가) | [고시공고](https://www.bsseogu.go.kr/index.bsseogu?menuCd=DOM_000000103001013000) | 공개 API·RSS 미확인. robots.txt는 Googlebot에만 일부를 막음. 목록은 새올 전자민원(eminwon.bsseogu.go.kr) 화면을 불러오며, 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. 복지넷에서 발견한 공고를 제목 검색으로 찾아 CSV 관리. | 공고 번호·공고 기간·접수 기간·접수 방법이 본문에 있음. 신청 자격은 첨부(hwpx)에만 있고 바로보기 없음. |
| 전남광주 강진군(`gangjin`, 2026-12-22 추가) | [고시/공고](https://www.gangjin.go.kr/www/government/notice/gosi) | 공개 API·RSS 미확인. robots.txt는 응답 시간 초과로 확인하지 못함. 첨부 바로보기가 있어 자격까지 확인 가능. CSV 관리. | 글마다 공공누리 표시(확인한 글은 제1유형) |
| 전남광주 목포시(`mokpo`, 2026-12-22 추가) | [고시/공고](https://www.mokpo.go.kr/www/mokpo_news/notification/public_notice) | 공개 API·RSS 미확인. robots.txt는 이 게시판을 허용. 첨부 바로보기가 없어 본문에 있는 것만 확인. CSV 관리. | 이용 조건 미확인 |
| 전북특별자치도 순창군(`sunchang`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.sunchang.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 주소는 웹 방화벽 화면이 나와 확인하지 못함(목록과 상세는 정상으로 열림). 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 전북특별자치도 임실군(`imsil`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.imsil.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 서울특별시 영등포구(`ydp`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.ydp.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 충청남도 부여군(`buyeo`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.buyeo.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상북도 안동시(`andong`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.andong.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 충청북도 음성군(`eumseong`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.eumseong.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 서울특별시 서대문구(`sdm`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.sdm.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음(오류 화면). 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 부산광역시 동구(`bsdonggu`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.bsdonggu.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 서울특별시 강북구(`gangbuk`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.gangbuk.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 대구광역시 달서구(`dalseo`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.dalseo.daegu.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 요청에 400 응답. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경기도 오산시(`osan`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.osan.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 충청남도 예산군(`yesan`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.yesan.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 충청남도 홍성군(`hongseong`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.hongseong.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 충청남도 청양군(`cheongyang`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.cheongyang.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 강원특별자치도 속초시(`sokcho`, 2026-12-23 추가) | [고시공고(새올 전자민원)](https://eminwon.sokcho.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 서울특별시 동대문구(`ddm`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.ddm.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 주소에서는 규칙 대신 안내 화면이 나옴. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 서울특별시 중랑구(`jungnang`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.jungnang.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 울산광역시 북구(`ulsan-bukgu`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.bukgu.ulsan.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경기도 수원시(`suwon`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.suwon.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경기도 부천시(`bucheon`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.bucheon.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경기도 고양시(`goyang`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.goyang.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 강원특별자치도 춘천시(`chuncheon`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.chuncheon.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 충청남도 보령시(`boryeong`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.brcn.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상북도 청도군(`cheongdo`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.cheongdo.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 주소에서는 웹 방화벽 화면이 나오지만 목록과 상세는 열림. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상남도 통영시(`tongyeong`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.tongyeong.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상남도 거창군(`geochang`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.geochang.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상남도 창녕군(`changnyeong`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.cng.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상남도 의령군(`uiryeong`, 2026-12-24 추가) | [고시공고(새올 전자민원)](https://eminwon.uiryeong.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상북도 포항시(`pohang`, 2026-12-25 추가) | [고시공고(새올 전자민원)](https://eminwon.pohang.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 전남광주통합특별시 북구(`gwangju-bukgu`, 2026-12-25 추가) | [고시공고(새올 전자민원)](https://eminwon.bukgu.gwangju.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 강원특별자치도 동해시(`donghae`, 2026-12-25 추가) | [고시공고(새올 전자민원)](https://eminwon.dh.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 부산광역시 동래구(`dongnae`, 2026-12-25 추가) | [고시공고(새올 전자민원)](https://eminwon.dongnae.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상북도 김천시(`gimcheon`, 2026-12-25 추가) | [고시공고(새올 전자민원)](https://eminwon.gc.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상남도 하동군(`hadong`, 2026-12-25 추가) | [고시공고(새올 전자민원)](https://eminwon.hadong.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 서울특별시 마포구(`mapo`, 2026-12-25 추가) | [고시공고(새올 전자민원)](https://eminwon.mapo.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상북도 영주시(`yeongju`, 2026-12-25 추가) | [고시공고(새올 전자민원)](https://eminwon.yeongju.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 부산광역시 사하구(`saha`, 2026-12-26 추가) | [고시공고(새올 전자민원)](https://eminwon.saha.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상남도 함양군(`hamyang`, 2026-12-26 추가) | [고시공고(새올 전자민원)](https://eminwon.hygn.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 부산광역시 부산진구(`busanjin`, 2026-12-29 추가) | [고시공고(새올 전자민원)](https://eminwon.busanjin.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상북도 경산시(`gyeongsan`, 2026-12-29 추가) | [고시공고(새올 전자민원)](https://eminwon.gbgs.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경기도 군포시(`gunpo`, 2026-12-30 추가) | [고시공고(새올 전자민원)](https://eminwon.gunpo.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경기도 용인시(`yongin`, 2026-12-30 추가) | [고시공고(새올 전자민원)](https://eminwon.yongin.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=50&not_ancmt_se_code=01,02,04&initValue=Y&countYn=Y&homepagetype=home&pageIndex=1) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경기도 파주시(`paju`, 2026-12-30 추가) | [고시공고(새올 전자민원)](https://eminwon.paju.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 강원특별자치도 홍천군(`hongcheon`, 2026-12-30 추가) | [고시공고(새올 전자민원)](https://eminwon.hongcheon.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경상북도 상주시(`sangju`, 2026-12-30 추가) | [고시공고(새올 전자민원)](https://eminwon.sangju.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 전북특별자치도 정읍시(`jeongeup`, 2026-12-30 추가) | [고시공고(새올 전자민원)](https://eminwon.jeongeup.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 경기도 안양시(`anyang`, 2026-12-31 추가) | [고시공고(새올 전자민원)](https://eminwon.anyang.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 부산광역시 수영구(`suyeong`, 2027-01-01 추가) | [고시공고(새올 전자민원)](https://eminwon.suyeong.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 부산광역시 사상구(`sasang`, 2027-01-01 추가) | [고시공고(새올 전자민원)](https://eminwon.sasang.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 인천광역시 미추홀구(`michuhol`, 2027-01-01 추가) | [고시공고(새올 전자민원)](https://eminwon.michuhol.go.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 울산광역시 울주군(`ulju`, 2027-01-01 추가) | [고시공고(새올 전자민원)](https://eminwon.ulju.ulsan.kr/emwp/gov/mogaha/ntis/web/ofr/action/OfrAction.do?jndinm=OfrNotAncmtEJB&context=NTIS&method=selectListOfrNotAncmt&methodnm=selectListOfrNotAncmtHomepage&homepage_pbs_yn=Y&subCheck=Y&ofr_pageSize=10&not_ancmt_se_code=01,02,03,04,05,06,07&initValue=Y&countYn=Y&list_gubun=A) | 공개 API·RSS 미확인. robots.txt 없음. 상세는 `not_ancmt_mgt_no`를 넣은 주소로 열림. CSV 관리. | 공고 번호와 본문의 접수 기간을 확인. 첨부 바로보기는 찾지 못함. 이용 조건 미확인 |
| 전남광주통합특별시 광양시(`gwangyang`, 2026-12-26 추가) | [고시공고](https://gwangyang.go.kr/saeol/gosi.es?mid=a10909020000&type_code=02,04) | 공개 API·RSS 미확인. robots.txt는 이 게시판을 허용하고 `Crawl-delay: 10`을 둠. 제목 검색은 주소에 `&act=list&keyField=T&keyWord=검색어`를 붙임. NABIS 목록에서 발견한 공고를 찾아 CSV 관리. | 신청 기간·자격·접수 방법이 본문에 있음. 금액은 첨부에만 있고 바로보기는 찾지 못함. 이용 조건 미확인 |

기업마당 인증키가 발급되기 전에는 CSV의 실제 공고 두 건으로 사이트를 열 수 있습니다. 공식 RSS 명세에 맞춘 응답으로 수집과 정정·실패 처리를 검증했으며 인증을 거친 실시간 수집은 아직 실행하지 않았습니다.

# 출처 확대 조사 (2026-12-13~14)

복지 분야 10개(사회복지, 청소년, 장애인, 아동, 노인, 가족·여성, 다문화, 문화예술, 디지털·IT, 지역공동체)로 넓히면서 공식 게시판을 다시 조사했습니다. 아래 기관은 `data/sources.json`에 `csv` 출처로 등록했습니다. 공고를 CSV에 적을 때 이 코드를 `source`로 씁니다. 공고가 한 건도 없는 출처는 홈의 수집 출처 목록에 개수로만 표시됩니다.

공통 원칙: 게시판에 공공누리 유형을 적지 않은 곳이 많고, 민간 재단 상당수는 약관에 사전 승낙 없는 복제를 금지합니다. 그래서 제목·기간·자격·금액처럼 확인한 사실만 짧게 정리하고 원문 링크로 연결합니다. 담당자 이름·전화·이메일은 싣지 않습니다.

## 1. 공공 통합 플랫폼

| 코드 | 기관 | 수집 방법 | 이용 조건·비고 |
| --- | --- | --- | --- |
| `bojo` | [보조금통합포털](https://www.bojo.go.kr/bojo.do) 공모사업 목록 | 로그인 없이 국고(e나라도움)·지방(보탬e 일부) 공모 조회. 공모마다 고정 링크 `bojo.do?popShareUrl=/ia/getIA005100Popup.do?&nttId=<ID>&pid=POPUP`. 2026년도 국고 사회복지 분야 492건 | robots.txt는 `/wisenut/`만 차단. 저작권 정책상 공공데이터 자유이용. 내부 목록 주소는 문서가 없어 자동 수집하지 않음 |
| `bojo` (자동) | [기획예산처 국고보조사업 공모 상세 OpenAPI](https://www.data.go.kr/data/15156853/openapi.do) `MoefOpenAPI2025/T_OPD_ASBS_PBNS_UNITY` | 2026-12-15 연결(`scripts/moef.py`, 키는 `DATA_GO_KR_API_KEY`). 올해·내년 사업연도에서 공고명에 공모·모집·기관·지원사업이 든 행만 받아(전체 21만여 행 중 공고가 달린 행은 1할 남짓, 요청당 15초가량) 공고 하나로 합침. 값이 `<![CDATA[...]]>`로 감싸여 옴. 공고명·소관 부처·접수 기간·보조금통합포털 공고 링크만 저장. 지원대상·지원조건은 기관 대상인지 가릴 때만 읽고 저장하지 않음. 시도명은 사업 소재지라 신청 지역으로 쓰지 않음 | 이용허락범위 제한 없음. 하루 10,000회 한도. 지방 공모 포함 여부 미확인 |
| (예비) | [기획예산처 국고보조금 공모사업 OpenAPI](https://www.data.go.kr/data/15097584/openapi.do) `MoefOpenAPI/T_OPD_PBNS` | 위 API의 대체 원천. URL 필드 없음 | 이용허락범위 제한 없음 |
| (조회만) | [보탬e 공모사업 검색](https://www.losims.go.kr/sp/pbcnBizSrch) | 전국 지자체 지방보조금 공모. 상세 `sp/pbcnBizCntt?id=<ID>&fyr=<연도>` | robots.txt가 첫 화면 외 전체 차단 → 자동 수집 금지. 사람이 확인해 CSV로 등록 |

e나라도움(gosims.go.kr)은 로그인 전용 신청 시스템이라 출처로 쓰지 않습니다. 복권위원회(bokgwon.go.kr)는 접속되지 않았고, 복권기금 공모는 사랑의열매 등 수행기관이 직접 공고합니다.

## 2. 중앙부처·공공기관

| 코드 | 기관 | 분야 | RSS·수집 | 이용 조건 |
| --- | --- | --- | --- | --- |
| `mohw` | 보건복지부 공지사항 | 사회복지·노인·장애인 | [RSS](https://www.mohw.go.kr/rss/board.es?mid=a10501010000&bid=0003&cg_code=C01) | [공공누리 안내](https://www.mohw.go.kr/menu.es?mid=a10103010400), 표시 없는 자료는 협의 |
| `mogef` | 성평등가족부 공고·행사 | 청소년·가족·여성 | [RSS](https://www.mogef.go.kr/rss/rssnews.do?mid=news400&div=16) (링크의 jsessionid 제거 필요) | [공공누리 안내](https://www.mogef.go.kr/hg/cpp/hg_cpp_f001.do) |
| `mcst` | 문화체육관광부 공지 | 문화예술 | [RSS](https://www.mcst.go.kr/common/rss/notice.jsp) | [1유형 표시 자료만 자유이용](https://www.mcst.go.kr/site/s_etc/copyright/copyrightGuide.jsp) |
| `ncrc` | 국가아동권리보장원 공지 | 아동 | [RSS](https://www.ncrc.or.kr/ncrc/na/ntt/selectRssFeed.do?mi=1053&bbsId=1021) (상대 링크) | 저작권 정책 미확인 |
| `kordi` | 한국노인인력개발원 공지 | 노인 | 없음. 노인일자리 수행기관 모집이 많음 | 미확인 |
| `koddi` | 한국장애인개발원 일반공지 | 장애인 | 없음. 지정·위탁 성격이 많음 | [제4유형](https://www.koddi.or.kr/etc/sitemap_copyright_policy.jsp) |
| `kead` | 한국장애인고용공단 부서공지 | 장애인 | 없음. 상세는 `bbsView.do?bbsCnId=<ID>&menuId=MENU0895` | [공공누리 안내](https://www.kead.or.kr/common/copyProtectionPolicy.do?menuId=MENU1424) |
| `arte` | 한국문화예술교육진흥원 사업공모 | 문화예술(아동·노인·장애인 시설) | 없음. 2~7월 집중 | 공공누리 범위 내 자유이용 |
| `bscf` | [부산문화재단 공모·참여 안내](https://www.bscf.or.kr/view.do?no=1010) (2026-12-20 추가) | 문화예술(부산) | RSS 미확인. robots.txt는 검색과 `/wcon/bbs/`만 막음. 예술인 개인 공모와 결과 글이 섞여 있어 단체·기관·시설 대상만 등록 | 미확인 |
| `kdac` | 한국장애인문화예술원 사업공고 | 문화예술·장애인 | 없음 | [1유형 표시 자료만](https://kdac.or.kr/contents/view?contentsNo=15&level=2&menuNo=22) |
| `arko` | 한국문화예술위원회 공모 | 문화예술 | 없음. 개인 예술인 공모가 섞여 있어 단체 대상만 등록. 지역문화재단 공모는 [NCAS](https://www.ncas.or.kr/support/main/list?menuNo=300104)에서 확인 | [1유형 외 무단 복제 금지](https://www.arko.or.kr/common/guide/copyright) |
| `rcs` | 지역문화진흥원 공모소식 | 문화예술·지역공동체 | 없음 | 정책 없음 |
| `kcpass` | 중앙사회서비스원 일반공지 | 사회복지·디지털 | 없음. 역량강화 성격 | 정책 없음 |
| `gfund` | 한국산림복지진흥원 녹색자금 | 사회복지 | 없음. 연 1회(6월 말) 복지시설 대상 핵심 공모 | 미확인 |
| `nps` | 국민연금공단 새소식 | 사회복지(전북) | RSS 안내는 있으나 HTTP 500 | 미확인 |
| `khnp` | 한국수력원자력 공모·이벤트 | 사회복지·지역사회 | 없음. 2월 수행기관 모집 | [1유형 외 협의](https://www.khnp.co.kr/main/contents.do?key=406) |
| `kdissw` | 한국자활복지개발원 사업공고 (2026-12-15 추가) | 사회복지(자활) | [RSS](https://www.kdissw.or.kr/rss/board.es?mid=a10501040000&bid=0046)가 있으나 robots.txt가 사이트 전체를 막아 자동 수집하지 않음. 지역자활센터 대상 공모가 월 2~3건. 자활기업 창업자금처럼 개인·기업 대상은 제외 | 미확인 |
| `mpva` | [국가보훈부 공지사항](https://www.mpva.go.kr/mpva/selectBbsNttList.do?bbsNo=15&key=76) (2026-12-16 추가) | 청소년·문화예술(보훈) | RSS 미확인. 첨부 공고문을 바로보기로 읽을 수 있음. 일부 공모는 `bojo`로도 수집됨 | 미확인 |
| `oka` | [재외동포청 공지사항](https://www.oka.go.kr/web/board/brdList.do?menu_cd=000017) (2026-12-28 추가) | 다문화·아동(재외동포) | RSS 미확인. 본문에 사업금액·신청 기간이 있고, 신청 자격은 보조금통합포털 공모정보에서 확인. 분야 표시가 "행정/통일/외교"라 `bojo` 자동 수집에는 들어오지 않음 | 공공누리 제1유형 표시가 붙은 저작물만 출처 표시 후 자유 이용. 공고 글에는 표시 없음 |
| `mois` | 행정안전부 알립니다 (2026-12-19 추가) | 지역공동체(비영리민간단체·자원봉사) | [RSS](https://www.mois.go.kr/gpms/view/jsp/rss/rss.jsp?ctxCd=1001) (최근 25건, 날짜가 한글 표기) | 미확인 |
| `moel` | 고용노동부 공지사항 (2026-12-19 추가) | 고용·일자리 | [RSS](https://www.moel.go.kr/rss/notice.do) (최근 10건) | 미확인 |
| `mafra` | 농림축산식품부 공지·공고 (2026-12-19 추가) | 지역공동체(농촌) | [RSS](https://www.mafra.go.kr/bbs/home/791/rssList.do?row=50) (요약이 `content:encoded` 칸에 있음) | 미확인 |
| `mcee` | [기후에너지환경부 공지·공고](https://www.mcee.go.kr/home/web/board/list.do?menuId=10524&boardMasterId=39) (2026-12-19 추가, 옛 환경부) | 지역공동체(환경 민간단체) | RSS 없음. 매일 작업이 게시판 확인 | 미확인 |
| `moe` | [교육부 공지사항](https://www.moe.go.kr/boardCnts/listRenew.do?boardID=333&m=020501&s=moe) (2026-12-19 추가) | 청소년·장애인(평생교육) | RSS 없음. 매일 작업이 게시판 확인 | 미확인 |
| `unikorea` | [통일부 공지사항](https://www.unikorea.go.kr/web/unikorea/bbs/bbs_0000000000000001) (2026-12-19 추가) | 다문화(북한이탈주민) | RSS 없음. robots.txt가 물음표가 붙은 주소를 막아 상세는 물음표 없는 주소로 엶 | 미확인 |
| `moj` | [법무부 공지사항](https://www.moj.go.kr/moj/223/subview.do) (2026-12-19 추가) | 다문화(이민자)·청소년 | 게시판 RSS 미지원. 쿠키가 있어야 열려 내장 브라우저로 확인 | 미확인 |
| `forest` | [산림청 공고](https://www.forest.go.kr/kfsweb/cop/bbs/selectBoardList.do?bbsId=BBSMSTR_1032&mn=NKFS_04_01_02) (2026-12-19 추가) | 사회복지(산림복지)·지역공동체 | RSS 없음. 매일 작업이 게시판 확인 | 미확인 |
| `fowi` | [한국산림복지진흥원 공지사항](https://www.fowi.or.kr/user/bbs/bbsList.do?bbsManageId=12) (2027-01-02 추가) | 사회복지(산림복지)·노인·장애인·아동·청소년 | RSS 미확인. robots.txt 허용. 숲체원·치유의숲의 나눔의 숲 캠프(숲체험교육사업) 참가단체 모집이 분기별로 올라옴(2027년 1분기분은 2026년 11월 말~12월 게시). 공고문이 그림인 글이 많아 브라우저로 확인 | 미확인 |

제외: 한국사회보장정보원·NIA(기업 대상 또는 조달 입찰), 한국보건복지인재원(교육생 모집, 하위 페이지 링크 불허), 한국청소년상담복지개발원·한국건강가정진흥원·국민건강보험공단(기관 대상 공모 거의 없음). 행정안전부 비영리민간단체 공익활동 지원사업은 보조금통합포털과 각 시·도 누리집에서 확인합니다. 미확인: 중앙노인보호전문기관, 다누리, 시도 사회서비스원.

## 3. 모금기관·민간 재단·공기업 재단

| 코드 | 기관 | 분야 | 공모 시기 | RSS·수집 / 이용 조건 |
| --- | --- | --- | --- | --- |
| `chest` | 사회복지공동모금회(중앙·17개 지회) | 복지 전반 | 상시·수시 | RSS 없음. 배분신청 사이트(proposal.chest.or.kr)는 robots.txt가 막아 열지 않음. [사회공헌 정보플랫폼 공모 목록](https://csrhub.chest.or.kr/funds/chest)과 누리집 보도자료로 확인(일부 공고만 나옴). 전북은 `chest-jb`와 중복 주의 |
| `withu` | 함께걷는아이들 | 아동·청소년·장애인 문화예술 | 10~12월 | RSS 없음. 빛의소리희망기금(장애 어린이·청소년 문화예술), 청소년 사회변화 프로젝트 등 기관 공모 |
| `beautifulfund` | 아름다운재단 | 지역사회·아동·청년·여성 | 10~12월 집중 | [RSS](https://change.beautifulfund.org/category/apply/feed/) |
| `kfpd` | 한국장애인재단 | 장애인 | 10월 말 공고·11월 접수 | RSS 차단 |
| `womenfund` | 한국여성재단 | 가족·여성 | 11~12월 | [사전 승낙 없는 복제 금지](https://womenfund.or.kr/service) |
| `goodneighbors` | 굿네이버스 | 아동·청소년 | 9~11월 | 없음 |
| `babo` | 바보의나눔 | 소규모 단체·이주민·청소년 | 연 1회(11월 선정) | [RSS](https://babo.or.kr/rss) / [영리 목적 복제 금지](https://babo.or.kr/terms-policy) |
| `hamkke` | 함께일하는재단 | 사회연대경제·자립준비청년 | 수시(개인 대상 글 섞임) | WP REST / [가공·복제 금지](https://hamkke.org/agreement) |
| `ktngwelfare` | KT&G복지재단 | 복지시설 차량(현물) | 상반기 | [복제·상업 이용 금지](https://www.ktngwelfare.org/account/service) |
| `ccfd` | 신용카드사회공헌재단 | 공익사업 | 5~6월 | 없음 |
| `kfif` | 금융산업공익재단 | 포용금융·지역상생 | 비정기 | 없음 |
| `klf` | 강원랜드사회공헌재단 | 폐광지역 복지시설·마을공동체 | 2월 공고 | [RSS](https://klf.or.kr/category/story/notice/feed/) |
| `posco` | 포스코1%나눔재단 | 장애인·복지시설 환경개선 | 3월 | 상세 링크가 개별 URL이 없어 목록 링크로 연결 |
| `daumfoundation` | 다음세대재단 | 디지털·IT·비영리 | 3~5월 | [RSS](https://www.daumfoundation.org/feed/) |
| `jbct` | 전북문화관광재단 | 문화예술·장애인 | 미확인 | 미확인 |
| `ggcf` | [경기문화재단 사업공고](https://www.ggcf.kr/boards/businessNotices/articles) (2026-12-15 추가) | 문화예술(‘복지’ 분류 있음) | 월 3~4건. 예술인·입주단체 공모가 많아 복지기관·비영리단체가 신청할 수 있는 것만 등록 | RSS 없음 |
| `gwcf` | [강원문화재단 사업공고](https://gwcf.or.kr/ko/culture-business/business.html?no=0) (2026-12-15 추가) | 문화예술 | 월 1~2건. 도청 공고를 다시 싣는 경우는 도청(`gangwon`) 공고를 출처로 | RSS 없음 |
| `saram` | [인권재단 사람 지원공고](https://saramfoundation.org/grant-notice) (2026-12-16 추가) | 인권(가족·여성·지역공동체) | 수시(인권활동119)·12월~1월. 인권활동119는 사회복지관·복지단체를 제외하므로 등록하지 않음 | RSS·이용 조건 미확인. robots.txt 없음. 화면이 스크립트로 그려져 브라우저로 확인 |
| `asan` | [아산사회복지재단 공지사항](https://www.asanfoundation.or.kr/af/foundation/notice/afFoundationNoticeList.do?noticeTypeClsf=N) (2026-12-23 추가) | 사회복지 | 12월 공고, 1~2월 접수. SOS 복지지원사업은 연중 | RSS·이용 조건 미확인. robots.txt는 /networking과 /welfare만 막음. 접수 기간은 포스터 그림에, 신청 기준은 재단사업FAQ에 있음 |
| `koreashe` | [숲과나눔 공지사항](https://koreashe.org/notice/) (2026-12-24 추가) | 환경(지역공동체) | 초록 챌린지 2차는 12월 공고, 1월 초 마감 | RSS·이용 조건 미확인. robots.txt 전체 허용. 공모 글은 화면이 스크립트로 그려져 브라우저로 확인. 공지 목록에 안 보이는 공모가 있어 서울 사회적경제 포털에서도 찾음 |

**자동 수집 후보 (활용신청 필요)**: 부산문화재단 공모·입찰 [공공데이터포털 API 15143217](https://www.data.go.kr/data/15143217/openapi.do) (`apis.data.go.kr/6260000/CultFndBidService`). 이용허락 제한 없음, 자동승인, 실시간 갱신. 활용신청하면 지금 쓰는 `DATA_GO_KR_API_KEY`로 받을 수 있습니다. 재단 누리집 주소(bscf.or.kr)는 엉뚱한 사이트로 넘어가 확인하지 못했습니다.

**해마다 공모하지만 게시판을 찾지 못한 곳 (매일 공고 찾기에서 시기에 맞춰 검색)**: 코레일 철도공익복지재단(4월, 사회복지시설·단체), CJ도너스캠프 꿈키움 문화다양성 교실(5월, 지역아동센터), 한국마사회 사회공헌재단 국민드림마차(6월, 농어촌 노인복지시설 차량), 신한은행 Safe Car(8월, 학대피해아동쉼터 차량), 구세군·롯데 mom편한 꿈다락(8월, 지역아동센터 공간 개선), 초록우산 지역본부 파트너기관 공모(본부마다 다름).

제외: 삼성복지재단·삼성생명공익재단·현대차정몽구재단·SK행복나눔재단·생명보험사회공헌재단·세이브더칠드런·월드비전·따뜻한하루(기관 대상 사업비 공모 없음), 신한금융희망재단(사례 지원), 인천국제공항공사(현물·세부화면 링크 불허), 사랑의열매 홈페이지 공지(2024년부터 배분사업 미안내). 미확인 후보: 아산나눔재단, 한국마사회 사회공헌재단, 아름다운가게, 메트라이프·라이나·CJ도너스캠프·롯데·초록우산·기아대책, 금융그룹 재단, 우양재단(현물), 한국가스공사(현물).

## 4. 광역 지자체 고시·공고

| 코드 | 시도 | RSS | 공공누리 |
| --- | --- | --- | --- |
| `seoul` | 서울 | [RSS](https://seoulboard.seoul.go.kr/rss/RSSGenerator?bbsNo=277) | 제4유형 |
| `busan` | 부산 | 없음(일반 요청 차단) | 표시 없음 |
| `daegu` | 대구 공모·모집 | 없음 | 표시 없음 |
| `incheon` | 인천 | 없음 | 표시 없음 |
| `jeonnam-gwangju` | 전남광주통합특별시(2026-07-01 출범) | 구 전남 [RSS](https://www.jeonnam.go.kr/J0203/boardRss.do) | 표시 없음 |
| `daejeon` | 대전 | 없음 | 표시 없음 |
| `ulsan` | 울산(수탁기관 모집 포함) | 없음 | 표시 없음 |
| `sejong` | 세종 | 없음(2026-12-22 robots.txt가 일반 로봇 전체를 막는 것을 확인) | 표시 없음 |
| `gyeonggi` | 경기 | 없음(목록 AJAX) | 제3유형 |
| `gangwon` | 강원 | [RSS](https://state.gwd.go.kr/portal/bulletin/notification?mode=rss) (상대 링크) | 표시 없음 |
| `chungbuk` | 충북 공익활동 지원사업 | 없음 | 1유형만 자유이용 |
| `chungnam` | 충남 보조사업자 공모 | 없음 | 제4유형 |
| `jeonbuk` | 전북 | 없음(기본 요청 403) | 제4유형 |
| `gyeongbuk` | 경북 | 없음 | 제3유형 |
| `gyeongnam` | 경남(지방보조금 공모는 보탬e) | 없음 | 제1유형(일부) |
| `jeju` | 제주 | 없음 | 표시 없음 |

시군구 226곳을 모두 직접 보기는 어렵습니다. 지방보조금 공모는 보탬e가 전국을 덮지만 자동 수집이 금지되어 있으므로 사람이 확인해 등록하고, 운영기관에 데이터 제공을 문의할 수 있습니다. 시군구는 전북 14개 시군부터 넓히는 것을 권합니다. 시군구 공고는 아래 NABIS 지역 사업공고 목록에서 매일 발견용으로 훑습니다.

## 5. 발견용 게시판 (출처로 등록하지 않음)

여러 기관의 공모를 모아 올리지만 게시물 권리가 작성자에게 있거나 복제·수집을 제한하므로, 새 공고를 찾는 단서로만 쓰고 등록할 때는 원 기관의 공식 공고를 출처로 답니다.

- [복지넷 사업공모](https://www.bokji.net/not/biz/01.bokji): 하루 1~3건. 약관상 사전 승낙 없는 복제 금지, robots.txt가 상세 주소 수집 금지
- [한국지역아동센터연합회 외부 연계사업](https://www.hjy.kr/user/business02.php): 약관상 복제 금지
- [서울 사회적경제 포털](https://sehub.net/archives/category/alarm/opencat) ([RSS](https://sehub.net/archives/category/alarm/opencat/feed))
- [국가문화예술지원시스템 NCAS](https://www.ncas.or.kr/support/main/list?menuNo=300104): 지역문화재단 공모
- [커먼즈 공모 모아 보기](https://ngocommons.com/grants) (2026-12-15 추가): 정부·지자체·민간 재단 공모를 모아 마감순으로 보여 주며, 공고마다 원 기관 링크("공고 보기")가 있습니다. 접수 중·예정 약 40건. robots.txt 전체 허용, 이용약관 없음. 처음 보는 재단(인권재단 사람, 환경재단, 우천복지재단, 아이들과미래재단, 대한사회복지회, 숲과나눔, 부천희망재단 등)을 찾는 데 특히 쓸모가 있습니다 **2026-12-22 확인: 2026-12-21부터 robots.txt가 ClaudeBot 등을 막아 더 열지 않습니다.**
- [한국장애인복지관협회 후원배분](https://www.kawid.or.kr/kawid/bbs/board.php?bo_table=bo_08): 기업·재단의 물품·사업비 배분 안내가 월 1~3건. 대부분 다른 재단 공모를 다시 알리는 글이라 원 재단 공고를 출처로 답니다. RSS 막힘, robots.txt 없음
- [경기복지재단 공지](https://ggwf.gg.go.kr/archives/category/gfnews/gfnotice): 가끔 기관 대상 모집(AI복지 실증 참여기관 등)
- [서울시복지재단 재단소식](https://www.welfare.seoul.kr/web/contents/communication1-1.do): 공모 전용 게시판이 없고 세미나·채용이 대부분. 사업비 공모는 드묾
- [NABIS 지역 유관기관 사업공고](https://www.nabis.go.kr/sigunguSeminarList.do?menucd=205&refCode=40&pageIndex=1&searchCondition=title&searchKeyword=%EC%88%98%ED%96%89%EA%B8%B0%EA%B4%80) (한국산업기술기획평가원): 시도·시군구청과 지역 재단 공고 3만여 건을 모으고 있으며, 접수 시작일·종료일이 있습니다. 주소의 `searchKeyword`로 제목을 검색할 수 있습니다. 공공데이터포털 API(15067525)는 공공누리 제4유형(상업적 이용·변경 금지)이라 사이트에 싣지 않습니다. robots.txt는 통합검색·공모전 화면만 막습니다. 매일 공고 찾기 작업에서 목록만 봅니다. **2026-12-24 확인: 목록 번호는 등록 순서가 아니라 접수 시작일 순위로 보입니다. 새 글이 중간에 끼어들 수 있으므로 어제 번호에서 멈추지 말고 20쪽을 모두 봅니다.**
- [공모나루](https://gongmo.happykids.or.kr/) (2026-12-17 추가, 어린이행복지원센터): 복지넷·사랑의열매 배분공모·서울 공유복지플랫폼·아름다운재단·복지뱅크 공고를 매일 오전 8시에 모아 마감순으로 보여 줍니다. robots.txt 전체 허용. "(추정)"이 붙은 마감일은 원 기관에서 다시 확인합니다
- [NEEDU 자유게시판](https://needu.site/community/free?type=1&topic=0&order=recent&page=1) (2026-12-17 추가): "새로 올라온 공모사업 리스트" 글이 2~4일마다 올라오며, 사랑의열매 공고의 지회 이름이 나옵니다. robots.txt 허용. 화면이 스크립트로 그려져 브라우저로 봅니다
- [전북인복지 공모사업 안내](https://www.jbwelfare.or.kr/pssrpBsns/list.do?key=2507240002) (2026-12-17 추가): 신청 대상과 접수 기간이 목록에 나옵니다. robots.txt 전체 허용. 2026-12-17 첫 화면은 모두 마감된 공고
- [더나은복지세상 지원사업](https://www.welfare24.net/ab-3147) (2026-12-17 추가): 한 달에 몇 건. 접수 기간과 원문 링크는 회원에게만 보여 제목만 참고합니다. robots.txt가 목록을 허용
- [서울 공유복지플랫폼](https://wish.welfare.seoul.kr/) (2026-12-17 추가, 서울시복지재단): 공모나루가 모으는 곳. 글마다 주최와 참여 기간이 있고 robots.txt 허용

미확인: 한국사회복지관협회(403), 서울시NPO지원센터·한국NPO공동회의(도메인 응답 없음), 각 시도 사회복지협의회·공익활동지원센터.

# RSS 자동 수집 점검 (2026-12-15)

| 코드 | 결과 | 비고 |
| --- | --- | --- |
| `mohw` | 사용 | 상세 페이지는 robots.txt가 허용하는 `mid=a10501010100` 주소로 열어 "기간" 칸에서 마감일 확인(2026-12-17 공고문 3건과 일치). 보건 분야 공고가 많아 제목에 복지 분야 단어가 있는 것만 받음 |
| `mogef` | 사용 | 링크의 jsessionid 제거, `bbtSn`으로 구분. 상세 페이지의 "기간" 칸에서 마감일 확인(2026-12-17 공고문 4건과 일치) |
| `mcst` | 사용 | RSS 요약이 비어 있어 제목만으로 선별 |
| `mois` | 사용 (2026-12-19) | `nttId`로 구분. 분야 단어와 기관 단어가 모두 있는 글만 받음. 첫 수집 때 조건에 맞는 공고 0건 |
| `moel` | 사용 (2026-12-19) | `bbs_seq`로 구분. 취업·심리지원 위탁 운영기관 모집은 `고용·일자리` 분야로 받음(사용자가 2026-12-19에 요청). 마감일이 첨부 공고문에만 있어 CSV에 같은 `source_id`로 채움 |
| `mafra` | 사용 (2026-12-19) | 글 번호가 주소 경로에 있어 경로 전체를 `source_id`로 씀. 첫 수집 때 0건 |
| `ncrc` | 사용 | 상대 링크라 `base` 지정. 상세 페이지의 "신청기간"으로 마감일 확인 |
| `beautifulfund` | 사용 | 제목에 접수 마감일이 적힘. 개인 지원 사업이 섞여 있어 기관 단어가 있는 글만 받음. robots.txt가 AI 크롤러(ClaudeBot 등)를 막으므로 상세 페이지는 열지 않음 |
| `babo` · `klf` · `daumfoundation` | 사용 | 활동 소식이 대부분이라 걸리는 공고가 적음 |
| `seoul` | 사용 | 링크가 `#view/번호`라 `nttNo=번호`로 바꿈. 상세 페이지의 "공고마감일자"·"신청기간" 확인 |
| `jeonnam-gwangju` | 제외 | 2026-06-30 뒤로 RSS가 갱신되지 않음(통합특별시 출범) |
| `gangwon` | 제외 | RSS 항목이 0건 |

# 공모전 (2026-12-16)

공모전은 `data/contests.csv`에 적습니다. 아래는 새 공모전을 찾는 데만 쓰고, 등록할 때는 주최 측 안내를 열어 확인한 뒤 그 주소를 답니다.

| 사이트 | 특징 | robots.txt |
| --- | --- | --- |
| [모두의 광장(소통24) 공모전 공고](https://modu.go.kr/front/epilogue/epilogueNewListPage.do?pagetype=bbs&menu_id=527) | 정부·지자체·공공기관 공모전. 주최 기관이 직접 올리므로 다른 원문이 없으면 이 주소를 출처로 쓸 수 있음. 평가단·조사원 모집이 섞여 있음 | 공모전 화면 허용 |
| [위비티](https://www.wevity.com/?c=find&s=1&gub=1) | 분야 17개. 상세 화면에 주최 측 누리집 주소가 있음. 광고·대외활동이 섞여 있음 | 허용 |
| [콘테스트코리아](https://www.contestkorea.com/sub/list.php?int_gbn=1) | 대회까지 포함해 2,100여 건 | 허용 |
| [씽굿](https://www.thinkcontest.com/thinkgood/user/contest/index.do) | 목록이 스크립트로 그려져 브라우저로 확인 | 허용 |

열지 않는 곳: 요즘것들(allforyoung.com)은 robots.txt가 ClaudeBot을 막습니다. 링커리어(linkareer.com)와 올콘(all-con.co.kr)은 허용하지만 아직 살펴보지 않았습니다. 주최 측 안내가 인스타그램·네이버 블로그·네이버 카페에만 있으면 robots.txt가 막고 있어 확인할 수 없으므로 등록하지 않습니다.
