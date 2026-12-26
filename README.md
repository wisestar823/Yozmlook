# 요즘룩 (YOZM LOOK) — 화이트 룩북형 코디·사이즈 추천 정적 웹앱 (Phase 5 · v4.6 · 120룩)

`https://yozmlook.com` (Cloudflare Pages `yozmlook` 프로젝트 · `yozmlook.pages.dev` 병행) · **정적 배포 · 빌드 없음 · 백엔드 없음**.

**Phase 5 (2026-12-26) 2026 F/W 트렌드 20컷 추가 — 120룩(여성 62 · 남성 58)** — **120컷**의 AI 스타일 참고 룩북을 먼저 보여 주고, 룩을 누르면 **모델 기준 사이즈 + 추천 사이즈 + 실제 상품 1,040개 구성 스펙 + 정확한 상품 링크 + 실제 후기 보기 + 예상 합계**를 드로어/시트에서 보여 줍니다.

> 2026-12-26 **Phase 5 (v4.6 · 120룩) — 2026 F/W 트렌드 20컷 추가 (기존 100룩 보존)**:
> - **추가(교체 아님)** — 기존 100룩(이미지·제목·상품·`catalog_v3.json` 엔트리)은 **한 건도 수정·삭제하지 않고 그대로 보존**한 채, 2026 F/W 성수·한남 스트릿/카페 35mm 필름 감도 20컷을 **새 룩(`t26_` prefix)으로 추가**했습니다. `catalog_v3.json` `looks` 배열 **맨 앞 20개**에 배치되어 홈 첫 화면에서 바로 보입니다.
> - **여성 12컷 (샘플 2 + 신규 10)** — `daily 2 · minimal 3 · business 2 · classic 2 · gf 3` (20대 4 · 30대 4 · 40대+ 4). **남성 8컷 (샘플 2 + 신규 6)** — `daily 2 · minimal 2 · business 1 · classic 1 · bf 2` (20대 3 · 30대 3 · 40대+ 2). 승인 샘플 4컷(`trend_f_01_street` · `trend_f_02_cafe` · `trend_m_01_street` · `trend_m_02_minimal`)은 `t26_f_01_street` · `t26_f_02_cafe` · `t26_m_01_street` · `t26_m_02_minimal`로 재사용.
> - **2026 실제 트렌드** — 글로시/초크롭 패딩, 스웨이드·시어링 무스탕/봄버, 후드 더블 하프 코트, 배럴·와이드 데님, 레이어드 스커트, 어그(울트라 미니)·스웨이드 롱부츠·메리제인·더비·첼시, 슬라우치 호보/스웨이드백, 비니·체크 머플러, 버건디/차콜/초콜릿/올리브/버터옐로 포인트. 16컷 신규는 모두 다른 배경·구도·조명·포즈(성수 붉은 벽돌, 한남 우드 카페, 을지로 노출 콘크리트, 북촌 돌담, 도산 유리, 횡단보도 워킹, 갤러리·미술관, 블루아워·저녁 조명 등), 빈 스튜디오 배경·차렷 정면 포즈 0. 브리프: `work/yozmlook_2026_trend/TREND_BRIEF_1226.md`.
> - **이미지 스펙** — 20컷 모두 800×1000 progressive JPEG · EXIF 0 · 174~190KB(≤190KB) · 로고/텍스트/워터마크 0 · QA 크롭(얼굴/상체/신발) 점검, 컨택트 시트 `downloads/yozmlook_p5_20_sheet_1226.png`(5×4).
> - **새 룩 타이틀·팔레트·`style_note`·`tags`·`fit_notes`·`model_spec`** — 실제 착장 기준으로 작성. 컨셉은 기존과 같은 id·제목 키워드 파생(룩당 정확히 1개).
> - **상품 1,040개(행 기준)** — 기존 검증 풀(184종) 재사용 + 2026 대표 상품 **31종 신규**(어그 클래식 울트라 미니 체스넛 여/남, 글로시 크롭 퍼퍼 버건디·카키·블랙, 시어링 무스탕·봄버, 후드 더블 하프 코트, 스웨이드 호보백, 스웨이드 롱부츠·첼시, 세터 워시드 데님, 파브레가 차콜 와이드 슬랙스, 버터 옐로/체크 머플러, 골지 비니 등). 신규 31종은 2026-12-26 **무신사 검색 SSR**에서 상품명·정가·판매가·후기 수를 실제 확인해 추가(`http_status: 403`, `link_verified: false`, `link_note`에 근거 기재 · curl PDP는 Cloudflare 봇차단). **가짜 URL·가짜 후기 0건**, 이미지와 실제 상품의 색·실루엣 차이는 각 상품 `note`에 정직 기재.
> - **집계 (120룩)** — 여성 62 · 남성 58 / 연령 `키즈 20 · 10대 20 · 20대 27 · 30대 27 · 40대+ 26` / 컨셉 `데일리 24 · 미니멀 25 · 비즈니스 23 · 클래식 23 · 여친룩 13 · 남친룩 12` / 상품 1,040행(URL 1,015 · 검색 25) · 고유 상품 215종.
> - **캐시 버스터 `?v=11`** — HTML/JS 자산 쿼리와 룩북 이미지 URL(`app.js`) 모두 `?v=11`. `_verify.py` · `_gen_subpages.py` · README의 총 룩 수·행 수 기대값을 120룩 기준으로 갱신.
> - 카탈로그 빌더: `_build_p5_catalog.py` (신규 20룩 추가 + 맨 앞 정렬 + `meta.phase5` 기록 · 기존 100룩 무변경 assert).

> 2026-12-26 **Phase 4 (v4.5 · 100룩, 이력)**:
> - **성별 × 컨셉 10 × 10 = 100 정확 일치** — 여성 `데일리 10 · 미니멀 10 · 비즈니스 10 · 클래식 10 · 여친룩 10`, 남성 `데일리 10 · 미니멀 10 · 비즈니스 10 · 클래식 10 · 남친룩 10`. 모든 룩이 컨셉 정확히 1개에만 매칭됩니다.
> - **연령 균등 배치** — 성별 10룩 × `키즈 · 10대(15세~) · 20대 · 30대 · 40대+` = 50룩씩 → 연령별 전체 20룩씩. `여친룩`·`남친룩` 10룩은 성인 20·30·40대+ 전용(20대 4 · 30대 3 · 40대+ 3 등).
> - **제목 2건 정정** — `m_kids_daily_fw` `키즈 남 · 클래식 데일리 → 키즈 남 · 코듀로이 데일리`(daily·classic 이중 매칭 해소), `f_10_denim_skirt_fw` `10대 여 · 데님 미디 스커트 니트 → 10대 여 · 데님 미디 스커트 클래식`(컨셉 키워드 0건 보정). 이미지·상품은 그대로.
> - **신규 52컷 (여성 17 + 남성 35)** — 키즈 여 9 · 10대 여 5 · 30대 여 여친룩 1 · 40대+ 여 여친룩 2 / 키즈 남 9 · 10대 남 8 · 20대 남 6 · 30대 남 6 · 40대+ 남 6. 모두 같은 v4.1 스튜디오 톤(웜화이트 플라스터 벽 + 페일 그레이 콘크리트 바닥 + 오른쪽 창 자연광), 800×1000 progressive JPEG · EXIF 0 · ≤150KB, 선글라스 착용 0.
> - **키즈 20룩** — `선글라스` · `벨트` null(해당 없음), 운동화만, 저자극 키즈 헤어 퍼퓸 미스트. 키즈 상품 풀(베베드피노 · 탑텐키즈 · 뉴발란스 키즈 등)을 룩별로 다르게 매치하고 색·기장 차이는 각 상품 `note`에 정직 기재.
> - **10대 20룩** — 이미지에는 선글라스 착용 없이 단정·비성적 무드. 선택 5종은 기존 Phase 2 규칙(사용자 지시 `10대 구두도 추가 하고 나머지는 성인과 동일하게`)대로 성인과 동일하게 활성화.
> - **상품 860개** — 100룩 중 키즈 20룩은 7종(선글라스·벨트 null), 나머지 80룩은 9종(기본 4 + 선택 5) → 860개(행 기준). **신규 52룩의 상품은 전부 기존 `catalog_v3.json` 검증 상품 풀 재사용**(가짜 URL·가짜 후기 0건, 이미지와 실제 상품 색·기장 차이는 `note` 기재). URL 836행(상품 5종 · 24행은 모델명 그대로 정확 검색).
> - **캐시 버스터 `?v=10`** — HTML/JS 자산 쿼리와 룩북 이미지 URL(`app.js`) 모두 `?v=10`.
> - 카탈로그 빌더: `_build_p4_catalog.py` (제목 2건 정정 + 신규 52룩 + 정렬 · meta 갱신, `meta.phase4`에 매트릭스·주의사항 기록). `_verify.py`는 100룩/860개/10×10 매트릭스 기준으로 갱신.

> 2026-12-26 **Phase 3 (v4.4 · 48룩, 이력)**:
> - **키즈 2룩 복원** — `f_kids_daily_fw` · `m_kids_daily_fw`를 v4.1 스튜디오 컷(`data/archive_kids_looks.json` · 커밋 `e5d87c5`의 이미지) 그대로 복원해 48컷 전부가 같은 밝은 스튜디오 톤을 공유합니다. `model_spec`(128cm·27kg / 132cm·29kg) · `fit_notes`(장점·주의점) · `tags` 보강, **선글라스·벨트는 null(해당 없음)**, 신발은 키즈 스니커즈만(`BEBE DE PINO × PUMA BP41AS702` / `NEW BALANCE KIDS IZ530LT`).
> - **`키즈` 필터 복원** — 연령 필터 pill과 상단 인라인 연령 `<select>`가 `전체 · 키즈 · 10대 (15세~) · 20대 · 30대 · 40대+`.
> - **신규 20컷 (15 여성 + 5 남성)** — 10대 여 2(`f_10_denim_skirt_fw` · `f_10_cargo_fw`), 20대 여 5(`f_20_gf_knit_dress_fw` · `f_20_gf_leather_mini_fw` · `f_20_minimal_slacks_fw` · `f_20_daily_pleats_fw` · `f_20_classic_tweed_fw`), 30대 여 4(`f_30_gf_offshoulder_fw` · `f_30_business_suit_fw` · `f_30_daily_denim_fw` · `f_30_minimal_coat_fw`), 40대+ 여 4(`f_40_gf_wrap_dress_fw` · `f_40_business_tweed_fw` · `f_40_minimal_wide_fw` · `f_40_daily_cardigan_fw`), 20대 남 1(`m_20_bf_knit_fw`), 30대 남 2(`m_30_bf_leather_fw` · `m_30_daily_hoodie_fw`), 40대+ 남 2(`m_40_business_coat_fw` · `m_40_minimal_turtleneck_fw`). 모두 v4.1 스튜디오 배경(웜화이트 플라스터 벽 + 페일 그레이 콘크리트 바닥 + 오른쪽 창 자연광), 800×1000 progressive JPEG · EXIF 0 · ≤150KB.
> - **원피스 룩 슬롯 안내** — `f_20_gf_knit_dress_fw` · `f_40_gf_wrap_dress_fw`는 원피스를 상의 슬롯에, 겨울용 `[힛탠다드] 우먼즈 타이즈 [블랙]`을 하의 슬롯에 표기(각 상품 `note`에 명시).
> - **상품 428개** — 신규 20룩 × 9종(기본 4 + 선택 5). 키즈 2룩은 선택 5종 중 선글라스·벨트가 해당 없음(null)이라 룩당 7종 → 총 428개(URL 423 · 모델명 검색 5). 새 상품은 2026-12-26 `web_search` 색인에서 상품명·가격·후기 수를 확인했고, 무신사는 `curl 403`(봇차단)으로 `link_verified: false` + 검색 색인 근거를 `link_note`에, 29CM·W컨셉은 HTTP 200 페이지 제목 확인으로 `link_verified: true`를 표기했습니다. **추정·가짜 URL 0건.**
> - **필터 파생 컨셉** — 데일리 16 · 미니멀 8 · 비즈니스 7 · 클래식 7 · 여친룩 7 · 남친룩 3 (룩 id·제목 키워드에서 파생, 키즈 남 룩 제목의 `클래식 데일리` 포함).
> - HTML/JS 자산 캐시 버스터 `?v=7` → **`?v=8`**, 룩북 이미지 URL `?v=8`.
> - 카탈로그 빌더: `_build_p3_catalog.py` (키즈 복원 + 신규 20룩 + 정렬 · meta 갱신). `_verify.py`는 48룩/428개/키즈 복원 기준으로 갱신.

---

## 1. 사용자 흐름

1. **헤더** (sticky): `YOZM LOOK` · `LOOK` / `SIZE` / `INFO` · `바구니 (N)`(내 코디 바구니 드로어) · `내 사이즈`(인라인 바 포커스)
2. **인라인 내 정보 바**: 성별(남성/여성/전체) · 연령(전체/키즈/10대 (15세~)/20대/30대/40대+) · 키(cm) · 몸무게(kg) · 핏(4종) · 내 사이즈 요약 · `추천 보기`
   - 성별·연령을 바꾸면 아래 필터 pill과 갤러리가 **즉시 엄격 필터**됩니다.
   - 키·몸무게·핏은 드로어의 추천 사이즈 계산에 반영되고 `localStorage`(`yozm.profile.v3`)에 저장됩니다.
3. **필터 바 (필터 1행)**
   - 성별: `전체`(120) · `남성`(58) · `여성`(62)
   - 연령: `전체` · `키즈`(20) · `10대 (15세~)`(20) · `20대`(27) · `30대`(27) · `40대+`(26)
   - 컨셉: `전체` · `데일리`(24) · `미니멀`(25) · `비즈니스`(23) · `클래식`(23) · `여친룩`(13) · `남친룩`(12) — 룩 제목·id 키워드에서 파생되며 모든 룩이 컨셉 정확히 1개에 매칭
   - 세 그룹은 AND 조합이며 결과가 없으면 안내 문구를 보여 줍니다.
4. **룩북 갤러리**: 데스크톱 4열 / 모바일 2열, 4:5(800×1000) 사진. 카드 캡션: 제목 · 컬러 · 하의/스타일 태그 칩 · `모델 163cm · 48kg · S` 1줄 + 우상단 `AI 참고 이미지` 태그
5. **상세 스펙 드로어/시트**: 사진 클릭
   - `모델 기준 vs 내 추천 사이즈`: **모델 기준 전체 표기** 바로 아래 내 추천 사이즈 4칸(아우터 · 상의 · 하의 · 신발) + 드로어 안 인라인 사이즈 입력
   - 태그 칩 · 3색 팔레트 스와치 · `style_note`
   - **`에디터 핏·체형 노트`** — `장점` · `주의점` (편집부 스타일링 조언, 가짜 후기 없음)
   - **추가 구성 선택 5종 (상품 행 바로 위 · 고대비 토글)** — `+ 악세서리` · `+ 안경/선글라스` · `+ 가방` · `+ 향수` · `+ 벨트` (각 예상가 표시, `선택 N/5종` 카운터). 체크하면 아래 구성 스펙과 예상 합계에 바로 반영, 상태는 `localStorage`(`yozm.optional.v3`)에 저장. 키즈 20룩만 선글라스·벨트 비활성, 나머지 100룩 전부 5종 활성
   - **상세 구성 스펙 — 기본 4종 항상 표시**: `아우터` · `상의` · `하의` · `신발` (브랜드 · 모델명 · 컬러/핏 · 예상가 · 추천 사이즈 칩 · 링크)
   - **상품 행 버튼 순서**: `비쿠팡 판매처(또는 무신사 검색)` → `실제 후기 보기`(원사이트 PDP `#reviews` 또는 정확 검색 후기) → `+ 담기`/`담김 ✓` → `쿠팡 검색`(**항상 맨 뒤·오른쪽 끝**)
   - **예상 합계 바**(드로어 하단 고정): 보이는 상품 예상가 합계 (`기본 4종` / `기본 4종 + 선택 N종`) · `예상가 · 확인일 기준`
   - 닫기: `×` · 배경 클릭 · `ESC` · `?look=<id>` 딥링크
6. **내 코디 바구니 드로어**: 헤더 `바구니 (N)` 클릭
   - `localStorage`(`yozm.bag.v1`) — 서버·로그인 0. 담긴 항목(lookId:slot)과 열었는지(opened) 여부만 저장
   - 열 상점 토글: `기본 판매처`(각 상품의 정확 PDP 판매처, PDP 없으면 무신사 검색) ↔ `쿠팡`(모델명 정확 검색) — 그룹·열기 버튼이 선택한 상점 기준으로 바뀜
   - 상점별 자동 그룹(예: `무신사 (2)` · `29CM (1)`) · 항목별 예상가 · 개별 링크(쿠팡 검색은 항상 마지막) · 삭제 `×`
   - `다음 상품 열기 (k/N)` — 아직 안 연 상품 하나를 새 탭으로 열고 `✓ 열었음` 표시(클릭 핸들러 안에서 여니 팝업 차단에 안 걸림)
   - `전체 비우기`, 예상 합계, 안내문 `"외부 쇼핑몰 결제창에 자동 추가되진 않아요 — 아래 버튼으로 담아 둔 상품만 새 탭으로 순서대로 열어 바로 결제하세요."`
7. **푸터 방문 카운터**: `#site-counter[data-site=yozmlook]` + `assets/counter.js` (Cloudflare Worker `visit-counter`, 세션당 1회, 개인정보 없음 · webdriver·`?qa=1`·`yozm.ignore_count=1`은 read-only로만 호출)

---

## 2. 사이트 구조

| 경로 | 내용 |
|---|---|
| `index.html` | 홈 — 헤더(바구니), 인라인 내 정보 바, 필터 바(성별·연령·컨셉), 룩북 갤러리, 드로어·바구니 컨테이너, JSON-LD |
| `assets/style.css` | 화이트 시스템 (pure white `#FFFFFF`, ink `#111`, hairline `#E5E5E5`, muted `#767676`) + Phase 2 스타일(태그 칩, 모델 기준 행, 핏 노트, 강조 체크박스, 바구니 드로어) |
| `assets/config.js` | 단일 `SITE_URL`·브랜드 상수 + `CATALOG_URL` · `LOOKBOOK_NOTICE` · `OPTIONAL_KEYS` |
| `assets/catalog_v3.json` | **Phase 5 카탈로그 (v4.6)** — 룩 120 × 상품 1,040개(키즈 외 100룩 9종 + 키즈 20룩 7종[선글라스·벨트 null]) · `model_spec` · `fit_notes` · `tags` · `palette` · `style_note` · `meta`(+`meta.phase4` · `meta.phase5` 매트릭스) |
| `assets/lookbook/` | AI 생성 룩북 120컷 (800×1000 progressive JPEG, EXIF 0, 파일명 = 룩 id) — 기존 100컷(≤150KB) + Phase 5 신규 20컷 `t26_*.jpg`(≤190KB) |
| `assets/data.js` | 추천 사이즈 엔진용 사이즈 표·브랜드 데이터 |
| `assets/app.js` | 추천 사이즈 엔진 + UI(필터·갤러리·드로어·선택 5종·모델 기준·핏 노트·후기 링크·내 코디 바구니·합계) + 제휴 전환 슬롯 |
| `assets/counter.js` | 푸터 방문 카운터 (QA/webdriver 비증가 스킵) |
| `data/trends.json` | 트렌드 데이터(시즌 판별 폴백 등) |
| `size-guide/`, `about/`, `privacy/`, `terms/`, `404.html` | 같은 화이트 톤 정적 서브페이지 (`_gen_subpages.py`로 생성) |
| `favicon.svg`, `robots.txt`, `sitemap.xml`, `_headers` | 정적 기술 파일 — CSP는 `_headers`(Cloudflare Web Analytics·방문 카운터 Worker만 허용), 인라인 스크립트/스타일 0 |
| `_build_p5_catalog.py` | Phase 5 카탈로그 빌더 (기존 100룩 보존 + 2026 트렌드 20룩 맨 앞 추가 · 신규 상품 31종 · `meta.phase5`) |
| `_build_p4_catalog.py` | Phase 4 카탈로그 빌더 (제목 2건 정정 · 신규 52룩 · 10×10 매트릭스 검증 · meta 갱신 · 이력) |
| `_build_p3_catalog.py` | Phase 3 카탈로그 빌더 (키즈 2룩 복원·신규 20룩·메타 보강·여성 우선 정렬) |
| `data/archive_kids_looks.json` | 키즈 2룩 아카이브 데이터 (커밋 `e5d87c5` v4.1 카탈로그에서 추출) |
| `_build_v3_data.py` | v3 카탈로그·사진 복사 도구 |
| `_gen_subpages.py` | 서브페이지 HTML 생성 스크립트 (빌드 도구) |
| `_serve.py`, `_verify.py` | 로컬 CSP 재현 서버 + Playwright 검증 스크립트 |

모든 HTML은 자산 캐시 무효화 쿼리 **`?v=11`** 로 CSS·JS를 불러오고, 룩북 이미지 URL에도 `?v=11`이 붙습니다(`app.js` `deriveLook`). 자산을 고치면 이 번호를 올려 주세요.

---

## 3. 룩북 컷·상품 추가·교체

1. `assets/catalog_v3.json` 수정 (또는 `_build_p2_catalog.py`로 재생성)
   - 룩 필드: `id` · `title` · `subtitle` · `age_group`(`키즈`/`10대`/`20대`/`30대`/`40대+`) · `gender`(`m`/`f`) · `palette` · `tags` · `model_spec` · `fit_notes`(`pros`/`cons`) · `style_note` · `items`
   - `items` 키: `outer` `top` `bottom` `shoes` + `accessory` `sunglasses` `bag` `perfume` `belt` (키즈 외 100룩 전부 9종, 키즈 20룩은 `sunglasses`·`belt` null)
   - 상품 필드: `brand` · `model_name` · `color` · `fit` · `est_price_krw` · `product_url`(없으면 `null`) · `exact_search_query` · `note` · `http_status` · `link_verified` · `link_note`
2. `assets/lookbook/<id>.jpg` 4:5(800×1000) 추가
3. 컨셉 필터는 룩 id·제목의 키워드(`daily`/`데일리`/`casual`, `minimal`/`미니멀`, `business`/`비즈니스`, `classic`/`클래식`, `gf_`/`여친룩`, `bf_`/`남친룩`)에서 파생됩니다.
4. `python3 _build_p5_catalog.py` (카탈로그 추가 빌드) · `python3 _gen_subpages.py` (문구 변경 시) → `_verify.py` 실행

---

## 4. 제휴(어필리에이트) 전환 방법

현재는 **모든 링크가 제휴 코드·태그가 없는 일반 상품 링크·정확 검색 링크**입니다. (`assets/app.js`)

- **정확 상품 딥링크 래핑 슬롯**: `AFFILIATE_MAP.deeplink['<원본 product_url>'] = '발급받은 제휴 링크'` 를 채우고 `AFFILIATE_CONFIG.enabled = true`, `AFFILIATE_CONFIG.deepLink = true` → `productUrlFor()` 가 해당 링크만 자동 교체
- **검색 링크 슬롯**: `AFFILIATE_MAP[platform][검색어] = '제휴 링크'` + `AFFILIATE_CONFIG.platforms[platform].on = true`
  - 쿠팡 `https://www.coupang.com/np/search?q=…` · 무신사 `https://www.musinsa.com/search/goods?keyword=…` · 29CM `https://www.29cm.co.kr/store/search?keyword=…` · 올리브영 · Mytheresa · YOOX

→ 교체 시 드로어 하단·푸터 안내가 대가성 문구(`affiliateNoticeText()`)로 자동 전환됩니다.

---

## 5. 도메인·`SITE_URL` 교체

현재 `SITE_URL = https://yozmlook.com` (`yozmlook.pages.dev`도 병행 동작). 도메인을 바꾸려면:

1. `assets/config.js` → `SITE_URL`
2. `_gen_subpages.py` → `SITE` 후 `python3 _gen_subpages.py` 재생성
3. `index.html` · `sitemap.xml` · `robots.txt`의 `https://yozmlook.com` 일괄 치환

---

## 6. 로컬 미리보기·검증

```bash
cd work/yojeum-fashion
python3 _serve.py 8765 &
LD_LIBRARY_PATH=/workspace/.local/chromium-libs/usr/lib/x86_64-linux-gnu python3 _verify.py
```

`_verify.py`(Phase 5 · v4.6 · 120룩)가 확인하는 것:

- 8개 경로(`/` · `/size-guide/` · `/about/` · `/inquiry/` · `/inquiry/admin/` · `/privacy/` · `/terms/` · `/404.html`) × 데스크톱(1440×900)·모바일(390×844): HTTP 200, 콘솔/CSP/페이지 오류 0, 외부 요청 0(방문 카운터·문의 Worker는 로컬 스텁), 가로 오버플로 0, 깨진 이미지 0
- **첫 화면**: 120컷 전부 로드(800×1000 · 렌더 4:5 0.800 · 2026 트렌드 20컷이 맨 앞) · 카드마다 `모델 …` 1줄 + 하의 태그 칩 · `AI 참고 이미지` 태그 · 필터 3그룹(성별·연령 `키즈` 포함·컨셉 `여친룩`/`남친룩` 포함) · 카운터 `오늘 12 · 누적 345`(스텁)
- **엄격 필터**: 남성 58 · 여성 62 · 전체 120 · 키즈 20 · 10대 20 · 20대 27 · 30대 27 · 40대+ 26 · 데일리 24 · 미니멀 25 · 비즈니스 23 · 클래식 23 · 여친룩 13 · 남친룩 12 · 조합(기대 id는 카탈로그에서 동적 계산) · 빈 결과(남성+키즈+남친룩) · 초기화
- **인라인 바 연동**: pill 남성 → 라디오 남성 · 라디오 여성 → 62컷 · 연령 20대 → 14컷 · 저장값 · 새로고침 유지
- **드로어 기본**: 모델 기준 사이즈 · `에디터 핏·체형 노트`(장점/주의점) · 상단 강조 선택 5종(높이 ≥36px) · 기본 4행만 · 각 행 `판매처 → 실제 후기 보기 → + 담기 → 쿠팡 검색(맨 뒤)` · 합계 = 기본 4종 합(444,700원)
- **체크박스**: 가방+향수+안경/선글라스 → 3행 추가 · 카운터 `선택 3/5종` · 합계 1,121,700원 · `localStorage` 저장 · 새로고침·다른 룩에서도 유지
- **키즈 20룩**: 선글라스·벨트 null(해당 없음), 나머지 3종 선택 가능 — `f_kids_daily_fw`·`m_kids_daily_fw` 드로어로 검증(키커 `여성·키즈`/`남성·키즈`, `모델 기준 128cm`/`132cm`, 합계 일치)
- **10대 룩 선택 5종 전부 활성**: `f_10_pleated_fw` 비활성 0 · 5종 라벨 · 합계 일치
- **120룩 × 1,040개 상품 전수**: 모든 행 3링크(판매처/검색 → 실제 후기 보기 → 쿠팡 검색) · 후기 링크 = PDP `#reviews` 또는 정확 검색 후기 · **쿠팡 버튼 1,040/1,040행 맨 뒤(오른쪽 끝)** · `+ 담기` 버튼은 쿠팡 앞 · 120룩 모두 `model_spec`·`fit_notes`·선택 5종 · 합계 일치 · 제휴 파라미터 0 · null product_url 25행(상품 5종 · 모델명 검색)
- **내 코디 바구니**: 3상품(무신사 2 · 29CM 1) 담기 → 토글 라벨 `담김 ✓` → 헤더 `바구니 (3)` → 새로고침 유지(`localStorage yozm.bag.v1`) → 드로어 열기(상점 그룹) → 열 상점 `쿠팡` 토글 → `다음 상품 열기`(새 탭 1회 · `✓ 열었음`) → 삭제 `×` → 닫기 `×`·`ESC` → `전체 비우기`(0원)
- 모바일 드로어(390px) · 모바일 바구니(390px, 오버플로 0) · 닫기 3종 · 드로어 인라인 사이즈 재계산
- 엔진 전수: 120룩 × 성별 3 × 핏 4 × 연령 6 = 72조합 × 120룩 계산 실패 0
- 정적 검사: 인라인 style/스크립트/이벤트 0, 외부 정적 리소스 0, 금지어 0, canonical, 룩북 120컷 800×1000, catalog 120룩/1,040개/링크 1,015, **성별×컨셉 실제 집계(여 12/13/12/12/13 · 남 12/12/11/11/12) · 연령 실제 집계(여 10/10/14/14/14 · 남 10/10/13/13/12) · `t26_` 20룩 맨 앞** · 여친룩·남친룩 성인 전용 · 키즈 20룩 null, 전 룩 model_spec·fit_notes·tags, HTML에 `wisestar` 0, 전 HTML `?v=11`, CSP, 푸터 카운터 + QA 스킵 코드

### 최근 검증 결과 (2026-12-26, Phase 5 · v4.6 · 120룩)

- 전 페이지 16/16 OK · **FAILURES 0**
- 첫 화면(FOLD) 데스크톱·모바일 OK (120컷 · 4:5 · 2026 트렌드 `t26_` 20컷 맨 앞 · 모델 기준 1줄 · 태그 칩 · 키즈 pill · 카운터 `오늘 12 · 누적 345` 스텁)
- 필터 desk/mob 전부 OK (성별 58/62/120 · 연령 20/20/27/27/26 · 컨셉 24/25/23/23/13/12) · 인라인 연동 OK (여성 62컷 · 여성+20대 14컷) · 드로어 기본/체크박스/10대 5종/키즈/닫기/재계산 OK
- 120룩 × 1,040개 상품 링크 전수 OK · **BUY ORDER: 1,040/1,040행 쿠팡 버튼 맨 뒤** · 후기 링크 1,040/1,040 · null 25행 `무신사 검색` → `실제 후기 보기` → `+ 담기` → `쿠팡 검색`
- 바구니 데스크톱/모바일 OK · 엔진 72조합×120룩 실패 0 · 모바일 오버플로 0
- 정적 검사 전부 OK (`?v=11`, HTML `wisestar` 0, lookbook 120컷 800×1000, (성별×컨셉) 실제 집계 120 · `t26_` 20룩 맨 앞 · 기존 100룩 무변경)

---

## 7. 법적·안전 원칙

- **브랜드 공식 사진·로고 0%** — 비주얼은 스타일 참고용 AI 생성 룩북 이미지(실제 판매 상품과 색상·디테일이 다를 수 있음). 카드마다 `AI 참고 이미지` 태그, 드로어·푸터에 전체 고지
- **가짜 후기 0건** — 후기는 `실제 후기 보기`로 원사이트 상품 페이지 후기 영역에 연결. 드로어의 `에디터 핏·체형 노트`는 편집부 스타일링 조언으로 명시
- **정확한 링크만** — 확인된 `product_url` 원문 또는 모델명 그대로의 정확 검색. 넓은 검색어·추측 URL 없음
- **가짜 제휴 코드 0건** — 제휴 파라미터 없음, 승인 시에만 교체 + 대가성 문구 자동 표시
- **의료·외모 평가 표현 0건** — BMI·비만 판정 없이 중립 핏 안내만 사용
- **룩북 입력값 서버 저장 0%** — 룩북 입력·체크는 100% 브라우저 로컬. `localStorage`는 내 정보(`yozm.profile.v3`) · 선택 체크(`yozm.optional.v3`) · 내 코디 바구니(`yozm.bag.v1`)만. 방문 카운터는 집계 횟수만. **비공개 문의게시판**(`/inquiry/`, v4.5)에 작성한 글만 Cloudflare Worker+KV에 비공개로 저장(비밀번호는 PBKDF2-SHA256 단방향 해시 · 이메일 주소 미수집 · IP는 스팸 방지용으로 최대 10분 임시 보관)
- **외부 스크립트 0건** — 분석·광고 없음, CSP `default-src 'self'` (`_headers`)
- **공개 페이지에 개인 계정 식별자 없음** — HTML에 `wisestar823` 노출 0 (카운터 Worker·문의게시판 API Worker 주소는 동작 유지용으로 JS 파일과 CSP 헤더에만 존재, 추후 커스텀 도메인 라우트로 교체 예정)
- **이메일 문의 없음** — 공개 페이지에 이메일 주소·`mailto:` 링크 0건. 모든 문의는 `/inquiry/` 비공개 게시판으로 접수


---

## 8. 비공개 문의게시판 (v4.5 · 2026-12-26)

이메일 문의를 없애고 **비공개 게시판 문의**로 전환했습니다.

### 페이지
- `/inquiry/` — 문의 작성(유형·닉네임(선택)·제목·내용·비밀번호 4~16자·허니팟·개인정보 동의) + **내 문의 확인**(글번호+비밀번호 → 원문·운영자 답변) + **최근 문의** 목록(비공개: 유형·날짜·답변 상태만 표시, 제목·본문·닉네임은 API가 절대 반환하지 않음)
- `/inquiry/admin/` — 관리자 페이지(`noindex`, 사이트 메뉴·sitemap 미연결). 관리자 키를 입력하면 문의 확인·답변 등록·삭제. 키는 탭의 `sessionStorage`에만 임시 보관
- 푸터 메뉴(전 페이지) · 소개 페이지 FAQ·버튼 · 개인정보 처리방침 2항(문의게시판 수집 항목) · sitemap에 `/inquiry/` 추가

### Cloudflare Worker + KV (`yozmlook-inquiry`)
- 소스: `worker/yozmlook-inquiry.js` (배포본은 Cloudflare 대시보드 Worker `yozmlook-inquiry` — `https://yozmlook-inquiry.wisestar823.workers.dev`)
- KV: `INQUIRY_KV` → namespace `yozmlook-inquiry-kv` (id `849a22b00657408991c1af01a0298c21`). 기존 방문 카운터 `visit-counter` Worker/KV와 완전 분리
- 환경 변수: `ADMIN_KEY_SHA256` = 관리자 키의 SHA-256 hex (키 원문은 Cloudflare에 저장하지 않음 · 사용자 vault named secret `YOZMLOOK_INQUIRY_ADMIN_KEY`). Worker는 `ADMIN_KEY`(평문 Secret)도 지원
- KV 키 구조: `inq:000001`(문의 레코드 JSON) · `meta:seq`(글번호 시퀀스) · `rl:create:<ip>` / `rl:view:<ip>`(레이트리밋 타임스탬프, TTL 10분/1분)
- 레코드: `{no, type, nickname, title, body, pw:{alg:'pbkdf2-sha256', iter:100000, salt, hash}, createdAt, status:'waiting'|'answered', reply, repliedAt}` — 비밀번호 평문 저장 없음, 응답에 `pw` 절대 미포함
- API
  - `GET /inquiries?limit=20` — 공개 목록(메타만)
  - `POST /inquiries` — 작성 `{type, nickname?, title, body, password, agree:true, website(허니팟)}` → 201 `{ok, no}`
  - `POST /inquiries/view` — `{no, password}` → 원문+답변. 틀린 비밀번호 403 `wrong_password`, 없는 글번호 404
  - `GET /admin/inquiries` · `POST /admin/reply` · `POST /admin/delete` — 헤더 `x-admin-key` 필요(없거나 틀리면 401)
- 스팸·악용 방지: 허니팟(`website` 값이 있으면 저장 없이 200 응답) · 서버측 길이 검증(제목 2~80자, 내용 5~2000자, 닉네임 20자, 비밀번호 4~16자 공백 불가) · IP당 작성 10분에 최대 5건 + 최소 15초 간격, 열람 시도 1분에 20회(초과 시 429 + `retryAfter`) · CORS는 `https://yozmlook.com`·`https://www.yozmlook.com`만 허용
- CSP(`_headers`·`_serve.py`) `connect-src`에 문의 Worker 호스트 추가. `form-action 'none'` 유지(폼은 JS `fetch`로 전송)

### 검증(로컬 `_verify.py`)
- `/inquiry/`·`/inquiry/admin/` 데스크톱·모바일 HTTP 200 · 콘솔/CSP 오류 0 · 가로 오버플로 0 (문의 Worker는 스텁)
- 정적 검사: 인라인 style/script/event 0 · 금지어 0 · HTML에 `wisestar` 0 · 전 페이지 `?v=10` · CSP 키 4종 OK · `FAILURES: 0`
