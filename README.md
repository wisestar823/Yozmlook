# 요즘룩 (YOZM LOOK) — 화이트 룩북형 코디·사이즈 추천 정적 웹앱 (v3)

`https://yozmlook.com` (Cloudflare Pages `yozmlook` 프로젝트 · `yozmlook.pages.dev` 병행) · **정적 배포 · 빌드 없음 · 백엔드 없음**.

**v4.1 에디토리얼 스튜디오 룩북** — 16컷(남성 8 · 여성 8, 키즈·10대·20대·30대·40대+)의 AI 스타일 참고 룩북을 먼저 보여 주고, 룩을 누르면 **추천 사이즈 + 실제 상품 138개 구성 스펙 + 정확한 상품 링크 + 예상 합계**를 드로어/시트에서 보여 줍니다.

> 2026-12-26 **v4.1 룩북 전면 교체**: 웜화이트 회벽 + 페일 그레이 콘크리트 스튜디오, 로우앵글 롱레그 구도, 60-30-10 팔레트의 16컷. 룩북 이미지 URL에 `?v=5` 캐시 버스터를 붙여 방문자 캐시(v3 사진)를 즉시 갱신합니다.
>
> 2026-12-26 **v4.2 구매 버튼 순서**: 상세 드로어의 모든 상품 행에서 **쿠팡 버튼(`쿠팡` · `쿠팡 검색`)을 항상 맨 뒤(오른쪽 끝)** 에 배치합니다. 비(非)쿠팡 판매처·검색 버튼이 먼저 오고, `product_url`이 없는 5개 상품은 `무신사 검색` → `쿠팡 검색` 순서입니다. HTML 자산 캐시 버스터 `?v=6`.
상단 성별·연령·키·몸무게·핏 인라인 바의 **성별·연령은 갤러리 필터와 같은 상태**여서, `남성`을 고르면 남성 룩만, `여성`을 고르면 여성 룩만 엄격하게 보입니다.

---

## 1. 사용자 흐름

1. **헤더** (sticky): `YOZM LOOK` · `LOOK` / `SIZE` / `INFO` · `내 사이즈`(인라인 바 포커스)
2. **인라인 내 정보 바**: 성별(남성/여성/전체) · 연령(전체/키즈/10대/20대/30대/40대+) · 키(cm) · 몸무게(kg) · 핏(4종) · 내 사이즈 요약 · `추천 보기`
   - 성별·연령을 바꾸면 아래 필터 pill과 갤러리가 **즉시 엄격 필터**됩니다.
   - 키·몸무게·핏은 드로어의 추천 사이즈 계산에 반영되고 `localStorage`(`yozm.profile.v3`)에 저장됩니다.
3. **필터 바 (필터 1행)**
   - 성별: `전체` · `남성`(8) · `여성`(8)
   - 연령: `전체` · `키즈`(2) · `10대`(2) · `20대`(4) · `30대`(4) · `40대+`(4)
   - 컨셉: `전체` · `데일리`(8) · `미니멀`(4) · `비즈니스`(2) · `클래식`(3) — 룩 제목·id에서 파생(한 룩이 두 컨셉에 속할 수 있음, 예: 키즈 남 = 데일리+클래식)
   - 세 그룹은 AND 조합이며 결과가 없으면 안내 문구를 보여 줍니다.
4. **룩북 갤러리**: 데스크톱 4열 / 모바일 2열, 4:5(800×1000) 사진. 카드 캡션은 2줄(제목 · 컬러) + 우상단 `AI 참고 이미지` 태그
5. **상세 스펙 드로어/시트**: 사진 클릭
   - 추천 사이즈 4칸(아우터 · 상의 · 하의 · 신발) + 드로어 안 인라인 사이즈 입력
   - 3색 팔레트 스와치(원형 점 + hex) + `style_note`
   - **상세 구성 스펙 — 기본 4종 항상 표시**: `아우터` · `상의` · `하의` · `신발` (브랜드 · 모델명 · 컬러/핏 · 추정가 · 추천 사이즈 칩 · **정확 상품 링크**)
   - **선택 5종 체크박스(기본 꺼짐)**: `악세서리` · `안경/선글라스` · `가방` · `향수` · `벨트` — 체크하면 해당 행이 바로 나타나고 예상 합계에 더해짐. 체크 상태는 `localStorage`(`yozm.optional.v3`)에 저장되어 모든 룩에서 유지. 벨트가 없는 룩(키즈 2컷)은 `벨트 (해당 없음)` 비활성, **키즈·10대 4컷은 착용 규칙(10대 이하 선글라스 미착용·운동화만)에 따라 `안경/선글라스 (해당 없음)`도 비활성**
   - **예상 합계 바**(드로어 하단 고정): 보이는 상품 추정가 합계 (`기본 4종` / `기본 4종 + 선택 N종`)
   - **정확 상품 링크**: `catalog_v3.json`의 `product_url`을 그대로(새 탭 · `noopener noreferrer`) 연결하고 URL 호스트로 판매처 라벨을 붙임(`무신사` · `29CM` · `W컨셉` · `KREAM` · `오늘의집` · `공식몰 보기` · `쿠팡`). 보조로 `exact_search_query`의 `쿠팡 검색`(모델명 정확 검색) 1개. `product_url`이 없는 5개 상품은 `무신사 검색` + `쿠팡 검색`. **버튼 순서 규칙: 비(非)쿠팡 버튼이 먼저, `쿠팡`/`쿠팡 검색` 버튼은 항상 맨 뒤(오른쪽 끝)** — `product_url` 자체가 쿠팡 주소여도 렌더 단계에서 쿠팡 버튼을 맨 뒤로 보냄
   - 닫기: `×` · 배경 클릭 · `ESC` · `?look=<id>` 딥링크
6. **푸터 방문 카운터**: `#site-counter[data-site=yozmlook]` + `assets/counter.js` (Cloudflare Worker `visit-counter.wisestar823.workers.dev`, 세션당 1회, 개인정보 없음)

---

## 2. 사이트 구조

| 경로 | 내용 |
|---|---|
| `index.html` | 홈 — 인라인 내 정보 바, 필터 바(성별·연령·컨셉), 룩북 갤러리, 드로어 컨테이너, JSON-LD |
| `assets/style.css` | v3 화이트 시스템 (pure white `#FFFFFF`, ink `#111`, hairline `#E5E5E5`, muted `#767676`, pill 필터, 팔레트 스와치, 체크박스 칩, 합계 바) |
| `assets/config.js` | 단일 `SITE_URL`·브랜드 상수 + `CATALOG_URL` · `LOOKBOOK_NOTICE` · `OPTIONAL_KEYS` |
| `assets/catalog_v3.json` | **v3 카탈로그 (v4.1 룩북 기준)** — 룩 16 × 실제 상품 138개 (딥링크 133 · 추정가 · 3색 팔레트 · 스타일 노트 · `meta`) |
| `assets/lookbook/` | **AI 생성 룩북 16컷** (800×1000 JPG, 4:5) — 파일명 = 룩 id |
| `assets/data.js` | 추천 사이즈 엔진용 사이즈 표·브랜드 데이터(기존 유지) |
| `assets/app.js` | 추천 사이즈 엔진 + v3 UI(필터·갤러리·드로어·체크박스·합계) + 제휴 전환 슬롯 |
| `assets/counter.js` | 푸터 방문 카운터 |
| `data/trends.json` | 트렌드 데이터(시즌 판별 폴백 등) |
| `size-guide/`, `about/`, `privacy/`, `terms/`, `404.html` | 같은 화이트 톤 정적 서브페이지 (`_gen_subpages.py`로 생성) |
| `favicon.svg`, `robots.txt`, `sitemap.xml`, `_headers` | 정적 기술 파일 — CSP는 `_headers`(Cloudflare Web Analytics·방문 카운터 Worker만 허용), 인라인 스크립트/스타일 0 |
| `_build_v3_data.py` | `work/yozmlook_v3/` 카탈로그·사진 복사 도구 (image 경로 정규화, 800×1000 검증, 구 v2 컷 삭제) |
| `_gen_subpages.py` | 서브페이지 HTML 생성 스크립트 (빌드 도구) |
| `_serve.py`, `_verify.py` | 로컬 CSP 재현 서버(프로덕션 `_headers`와 동일 CSP) + Playwright 검증 스크립트 |

모든 HTML은 자산 캐시 무효화 쿼리 **`?v=6`** 로 CSS·JS를 불러오고, 룩북 이미지 URL에는 `?v=5`가 붙습니다(`app.js` `deriveLook`). 자산을 고치면 이 번호를 올려 주세요.

---

## 3. 룩북 컷·상품 추가·교체

1. `work/yozmlook_v3/catalog_v3.json`(또는 `assets/catalog_v3.json` 직접) 수정
   - 룩 필드: `id` · `title` · `subtitle` · `age_group`(`키즈(10대 이하)`/`10대`/`20대`/`30대`/`40대+`) · `gender`(`m`/`f`) · `palette`([[hex, 이름] × 3]) · `style_note` · `items`
   - `items` 키: `outer` `top` `bottom` `shoes`(기본 4) + `accessory` `sunglasses` `bag` `perfume` `belt`(선택 5, 없으면 `null`)
   - 상품 필드: `brand` · `model_name` · `color` · `fit` · `est_price_krw` · `product_url`(없으면 `null`) · `exact_search_query` · `note`
2. `assets/lookbook/<id>.jpg` 4:5(800×1000) 추가 → `python3 _build_v3_data.py` 로 정규화·검증
3. 컨셉 필터는 룩 id·제목의 키워드(`daily`/`데일리`/`casual`, `minimal`/`미니멀`, `business`/`비즈니스`, `classic`/`클래식`)에서 파생됩니다.
4. `python3 _gen_subpages.py` (문구 변경 시) → `_verify.py` 실행

---

## 4. 제휴(어필리에이트) 전환 방법

현재는 **모든 링크가 제휴 코드·태그가 없는 일반 상품 링크·정확 검색 링크**입니다. (`assets/app.js`)

- **정확 상품 딥링크 래핑 슬롯**: `AFFILIATE_MAP.deeplink['<원본 product_url>'] = '발급받은 제휴 링크'` 를 채우고 `AFFILIATE_CONFIG.enabled = true`, `AFFILIATE_CONFIG.deepLink = true` → `productUrlFor()` 가 해당 링크만 자동 교체
- **검색 링크 슬롯(기존)**: `AFFILIATE_MAP[platform][검색어] = '제휴 링크'` + `AFFILIATE_CONFIG.platforms[platform].on = true`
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

`_verify.py`(v3)가 확인하는 것:

- 6개 페이지 × 데스크톱(1440×900)·모바일(390×844): HTTP 200, 콘솔/CSP/페이지 오류 0, 외부 요청 0(방문 카운터 Worker는 로컬에서 스텁), 가로 오버플로 0, 깨진 이미지 0
- **첫 화면**: 16컷 전부 로드(800×1000 · 렌더 4:5 0.800) · 캡션 2줄 · `AI 참고 이미지` 태그 · 필터 3그룹 pill · 카운터 `오늘 N · 누적 N` · pure white
- **엄격 필터**: 남성 8(전부 m) · 여성 8(전부 f) · 전체 16 · 키즈 2 · 10대 2 · 20대 4 · 30대 4 · 40대+ 4 · 데일리 8 · 미니멀 4 · 비즈니스 2 · 클래식 3 · 조합(남+20대=2, 여+클래식=1) · 빈 결과 안내 · 초기화
- **인라인 바 연동**: pill 남성 클릭 → 라디오 남성 · 라디오 여성 → 8컷 female + pill 여성 active · 연령 20대 → 2컷 · 저장값 · 새로고침 유지
- **드로어 기본**: 기본 4행만(선택 0·체크박스 5개 전부 꺼짐) · 각 행 링크 = `product_url` 원문 · 보조 `쿠팡 검색` = `exact_search_query` 인코딩 일치 · **모든 행에서 쿠팡 버튼이 맨 뒤(오른쪽 끝)** · 합계 = 기본 4종 합(444,700원) · 스와치 3 · style_note · 패널 폭 ≥ 800
- **체크박스**: 가방+향수+안경/선글라스 → 3행 추가 · 링크 원문 일치 · 합계 1,121,700원 · `localStorage` 저장 · 새로고침·다른 룩에서도 유지 · 벨트까지 체크 시 4행
- **null 항목(키즈·10대)**: 키즈 2컷 `벨트 (해당 없음)`·`안경/선글라스 (해당 없음)`, 10대 2컷 `안경/선글라스 (해당 없음)` — 비활성·미체크·합계 제외
- **16룩 × 138개 상품 전수**: 모든 표시 링크 = catalog `product_url` 원문(없으면 `무신사 검색` + `쿠팡 검색`) · 138행 전부 쿠팡 버튼이 맨 뒤(오른쪽 끝) · 합계 일치 · 제휴 파라미터 0
- 모바일 드로어(390px) · 닫기 3종(`×`·배경·`ESC`) · 드로어 인라인 사이즈 재계산
- 엔진 전수: 16룩 × 성별 3 × 핏 4 × 연령 6 = 72조합 × 16룩 계산 실패 0
- 정적 검사: 인라인 style/스크립트/이벤트 0, 외부 정적 리소스 0, 금지어 0, canonical, 룩북 16컷 800×1000, catalog 16룩/138개/딥링크 133, 전 HTML `?v=6`, CSP(Cloudflare Analytics·Worker), 푸터 카운터

### 최근 검증 결과 (2026-12-26, v4.2 구매 버튼 순서)

- 전 페이지 12/12 OK · FAILURES 0
- 첫 화면(FOLD) 데스크톱·모바일 OK (16컷 · 4:5 · 카운터 `오늘 12 · 누적 345` 스텁)
- 필터 desk/mob 각 18/18 OK · 인라인 연동 OK · 드로어 기본/체크박스/벨트 null/닫기/재계산 OK
- 16룩 × 138개 상품 링크 전수 OK · **BUY ORDER: 138/138행 쿠팡 버튼 맨 뒤(오른쪽 끝)** · null 5행 `무신사 검색` → `쿠팡 검색` · 모바일 드로어 OK · 엔진 72조합 실패 0
- 정적 검사 전부 OK (`?v=6`)
- 라이브(`https://yozmlook.com`) 헤드리스 확인: m_20_daily_fw(표준) · m_kids_daily_fw(sneakers null) · m_10_daily_fw(가방 null) 모든 행 쿠팡 버튼 오른쪽 끝 · 콘솔/CSP 오류 0 · 푸터 카운터·robots.txt 유지 (스크린샷 `downloads/yozmlook_coupang_last_1226.png`)

---

## 7. 법적·안전 원칙

- **브랜드 공식 사진·로고 0%** — 비주얼은 스타일 참고용 AI 생성 룩북 이미지(실제 판매 상품과 색상·디테일이 다를 수 있음). 카드마다 `AI 참고 이미지` 태그, 드로어·푸터에 전체 고지
- **정확한 링크만** — 확인된 `product_url` 원문 또는 모델명 그대로의 정확 검색. 넓은 검색어·추측 URL 없음
- **가짜 제휴 코드 0건** — 제휴 파라미터 없음, 승인 시에만 교체 + 대가성 문구 자동 표시
- **의료·외모 평가 표현 0건** — BMI·비만 판정 없이 중립 핏 안내만 사용
- **서버 저장 0%** — 100% 브라우저 로컬, `localStorage`는 내 정보(`yozm.profile.v3`)와 선택 체크 상태(`yozm.optional.v3`)만. 방문 카운터는 집계 횟수만
- **외부 스크립트 0건** — 분석·광고 없음, CSP `default-src 'self'` (`_headers`)
