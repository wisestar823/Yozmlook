# 요즘룩 (YOZM LOOK) — 화이트 룩북형 코디·사이즈 추천 정적 웹앱 (v2)

`https://yozmlook.com` (Cloudflare Pages `yozmlook` 프로젝트 · `yozmlook.pages.dev` 병행) · **정적 배포 · 빌드 없음 · 백엔드 없음**.

**v2 화이트 룩북형 리뉴얼** — 다크 히어로/긴 설명 대신, **실제 입은 모습의 룩북 사진을 먼저** 보여 주고 마음에 드는 룩을 누르면 **추천 사이즈 + 상세 구성 스펙 + 구매 검색 링크**를 한 화면(드로어/시트)에서 보여 줍니다.

---

## 1. 사용자 흐름

1. **헤더** (sticky, 52px): `YOZM LOOK` · `LOOK` / `SIZE` / `INFO` · `내 사이즈`(인라인 바 포커스)
2. **인라인 내 정보 바** (항상 표시, 슬림 1행 · 모바일 2행): 성별(남성/여성/전체) · 연령 · 키(cm) · 몸무게(kg) · 핏(슬림/스탠다드/여유/오버핏) · `추천 보기`
   - 값을 바꾸면 즉시: 내 성별 룩이 갤러리 위로 정렬 + 카드마다 `내 추천 상의 L · 하의 30 · 신발 265` 배지 + 필터 바 오른쪽 내 사이즈 요약 갱신 + `localStorage`(`yozm.profile.v1`) 저장
3. **카테고리 필터 바**: `전체`(8) · `남성`(4) · `여성`(3) · `유니섹스`(1) · `N LOOKS`
4. **룩북 갤러리** (사진 먼저): 데스크톱 4열 / 모바일 2열, 4:5 실착 사진. 카드 캡션은 **제목 · 키워드 한 줄 · 추천 사이즈** 3줄 + 우상단 `AI 참고 이미지` 태그
5. **상세 스펙 드로어/시트** (사진 클릭): 데스크톱 우측 슬라이드 드로어(좌 4:5 사진 / 우 스펙) · 모바일 풀스크린 시트
   - 추천 사이즈 4칸(아우터 · 상의 · 하의 · 신발) + 기준(성별·키·몸무게·핏)
   - 드로어 안 인라인 사이즈 입력(성별·연령·키·몸무게·핏) → 즉시 재계산 + 상단 바·`localStorage` 동기화
   - 상세 구성 스펙: 아우터 / 상의 / 하의 / 신발 4피스 (브랜드 · 아이템 · 핏 메모 · 사이즈 칩 · 추정가 · `쿠팡` `무신사` `29CM`)
   - 포인트 아이템(시계·가방 등) · 향수(`올리브영` `쿠팡`) · 하이엔드 한 끗 픽(접기, `Mytheresa` `YOOX`)
   - 닫기: `×` · 배경 클릭 · `ESC`
   - `?look=m_minimal_winter` 로 드로어 딥링크 가능

---

## 2. 사이트 구조

| 경로 | 내용 |
|---|---|
| `index.html` | 홈 — 룩북 갤러리, 인라인 내 정보 바, 필터, 드로어 컨테이너, JSON-LD |
| `assets/style.css` | v2 화이트 시스템 (pure white `#FFFFFF`, ink `#111`, hairline `#E5E5E5`, muted `#767676`, 4px 라운드, pill 필터) |
| `assets/config.js` | **단일 `SITE_URL`·브랜드 상수** + `LOOKBOOK_IMAGES`(8컷 매핑: `title`·`subtitle`·`gender`·`styles`·`season`·`look_index`·`items`·`palette`·`alt`) |
| `assets/data.js` | 브랜드 카탈로그(의류·신발 26개, 액세서리 26개), 코디 룩 45개 템플릿, 컬러, 사이즈 표 |
| `assets/art.js` | 자체 제작 SVG 일러스트 생성기 (v2 화면에는 미사용 — 엔진 호환용으로 유지) |
| `assets/app.js` | 추천 엔진(사이즈·브랜드 매칭·가격·링크) + v2 UI(갤러리·필터·인라인 바·드로어) + 제휴 전환 슬롯 |
| `assets/lookbook/` | **AI 생성 실착 룩북 8컷** (800×1000 JPG, 4:5) — v2에서도 원본 그대로 유지 |
| `data/trends.json` | 트렌드 데이터 — 향수 22종, 하이엔드 픽 13종, 시즌 라벨 등 (로드 실패 시 `data.js` 폴백) |
| `size-guide/`, `about/`, `privacy/`, `terms/`, `404.html` | 같은 화이트 톤의 정적 서브페이지 (`_gen_subpages.py`로 생성) |
| `favicon.svg`, `robots.txt`, `sitemap.xml`, `_headers` | 정적 기술 파일 (CSP는 `_headers`, 인라인 스크립트/스타일 0) |
| `_gen_subpages.py` | 서브페이지 HTML 생성 스크립트 (빌드 도구) |
| `_serve.py`, `_verify.py` | 로컬 CSP 재현 서버 + Playwright 검증 스크립트 |

---

## 3. 지원 범위

- 추천 엔진 조합 **2,700가지** = 성별 3 × 연령 5 × 스타일 5 × 계절 3 × 예산 3 × 선호 핏 4 (키 140~200cm · 몸무게 35~130kg 연속 입력)
- 룩북 8컷 × 성별 3 × 핏 4 = 96컷 조합 사이즈·스펙 계산 검증
- 의류·신발 브랜드 26개 + 액세서리 브랜드 26개 + 향수 22종 + 하이엔드 픽 13종
- 시즌: 현재 날짜 기준 자동(12·1·2 겨울 / 3·4·5·9·10·11 봄·가을 / 6·7·8 여름). 유니섹스 컷은 대표 계절 `fw`

---

## 4. 룩북 컷 추가·교체

1. `assets/lookbook/`에 4:5 JPG(800×1000 권장, 무지 의류·스타일 참고용 AI 이미지) 추가
2. `assets/config.js` → `LOOKBOOK_IMAGES`에 항목 추가/수정
   - `gender`: `['m']` | `['f']` | `['u']` (필터 분류)
   - `styles`: `daily` | `minimal` | `street` | `business` | `outdoor`
   - `season`: 이 사진의 옷차림과 가장 가까운 계절 (`winter` | `fw` | `summer`) — 스펙 계산에 사용
   - `look_index`: 이 사진과 가장 비슷한 엔진 코디 세트(0·1·2). 없으면 자동 매칭
   - `title`(짧은 제목) · `subtitle`(키워드 한 줄) · `items`(사진 속 아이템 — 스펙 매칭 참고) · `alt`
3. `_verify.py` 실행 → 깨진 이미지 0 · 800×1000 확인

---

## 5. 제휴(어필리에이트) 전환 방법

현재는 **모든 버튼이 제휴 코드·태그가 없는 일반 검색 링크**입니다. (`assets/app.js`)

| 플랫폼 | 일반 검색 URL (현재) |
|---|---|
| 쿠팡 | `https://www.coupang.com/np/search?q=…` |
| 무신사 | `https://www.musinsa.com/search/goods?keyword=…` |
| 29CM | `https://www.29cm.co.kr/store/search?keyword=…` |
| 올리브영 | `https://www.oliveyoung.co.kr/store/search/getSearchMain.do?query=…` |
| Mytheresa | `https://www.mytheresa.com/kr/ko/search?q=…` |
| YOOX | `https://www.yoox.com/kr/{여성\|남성}/shoponline?text=…` |

### 승인 후 켜는 법 (코드 수정 2곳)

1. `AFFILIATE_MAP[platform][검색어] = '발급받은 제휴 링크'` 입력 (검색어는 `brand.name + ' ' + item` 등 화면 검색어와 정확히 일치)
2. `AFFILIATE_CONFIG.enabled = true`, 사용할 플랫폼 `on: true`

→ 해당 플랫폼 버튼만 제휴 링크로 바뀌고, 드로어 하단·푸터 안내가 대가성 문구로 자동 교체됩니다.

---

## 6. 도메인·`SITE_URL` 교체

현재 `SITE_URL = https://yozmlook.com` (`yozmlook.pages.dev`도 병행 동작). 도메인을 바꾸려면:

1. `assets/config.js` → `SITE_URL`
2. `_gen_subpages.py` → `SITE` 후 `python3 _gen_subpages.py` 재생성
3. `index.html` · `sitemap.xml` · `robots.txt`의 `https://yozmlook.com` 일괄 치환

---

## 7. 로컬 미리보기·검증

```bash
cd work/yojeum-fashion
python3 _serve.py 8765 &
LD_LIBRARY_PATH=/workspace/.local/chromium-libs/usr/lib/x86_64-linux-gnu python3 _verify.py
```

`_verify.py`가 확인하는 것:

- 6개 페이지 × 데스크톱(1440×900)·모바일(390×844): HTTP 200, 콘솔/페이지 오류 0, 외부 요청 0, 가로 오버플로 0, 깨진 이미지 0, h1 ≥ 1, 배경 pure white
- **Above the fold**: 첫 화면에서 룩북 사진이 바로 보이고(데스크톱 4장 / 모바일 2장 이상 완전 노출), 인라인 내 정보 바가 슬림하게 표시
- 필터 칩: 전체 8 · 남성 4 · 여성 3 · 유니섹스 1, `aria-pressed`·카운트 일치
- 인라인 바 → 프로필 저장(`localStorage`) · 룩 정렬 · 카드 추천 사이즈 배지(엔진 값과 일치) · 새로고침 후 유지
- 드로어: 열림 · 추천 사이즈 4칸 · 상세 스펙 4행 + 포인트/향수/하이엔드 · 구매 링크 6개 플랫폼 안전 URL(제휴 파라미터 0) · 드로어 내 사이즈 변경 즉시 반영 · 닫기 3종(`×`·배경·`ESC`)
- 모바일 드로어 풀스크린 시트(390px) 동작
- 브라우저 내 엔진 전 조합 **2,700개** + 룩북 96컷 계산 실패 0
- 정적 검사: 인라인 style/스크립트/이벤트 0, 외부 정적 리소스 0, 금지어 0, `yozmlook.com` canonical·sitemap·robots 일치, 룩북 8컷 800×1000
- 스크린샷: `downloads/yozmlook_v2_home_desk_1225.png`, `yozmlook_v2_detail_desk_1225.png`, `yozmlook_v2_home_mob_1225.png`, `yozmlook_v2_detail_mob_1225.png` (+ QA 컷 `_shots/`)

### 최근 검증 결과 (2026-12-25, v2)

- 전 페이지 12/12 OK (status 200 · overflow 0px · errors 0 · broken 0)
- 첫 화면(FOLD) 데스크톱·모바일 OK (body bg `rgb(255,255,255)`, 사진 top 163px / 172px)
- 필터 8/8 OK · 드로어 3종 닫기 OK · 인라인 사이즈 갱신 OK · 모바일 드로어 OK
- 전 조합 2,700/2,700 + 룩북 96/96 성공 (실패 0)
- 정적 검사: 인라인 0 · 외부 리소스 0 · 금지어 0 · 룩북 8컷 800×1000 유지

---

## 8. 법적·안전 원칙

- **브랜드 공식 사진·로고 0%** — 비주얼은 스타일 참고용 AI 생성 룩북 이미지(실제 판매 상품 아님)만 사용. 카드마다 `AI 참고 이미지` 태그, 드로어·푸터에 전체 고지
- **가짜 제휴 코드 0건** — 일반 검색 링크만 사용, 대가성 안내 문구 상시 표시
- **의료·외모 평가 표현 0건** — BMI·비만 판정 없이 중립 핏 안내만 사용
- **서버 저장 0%** — 100% 브라우저 로컬 계산, `localStorage`는 내 정보(성별·연령·키·몸무게·핏)만
- **외부 스크립트 0건** — 분석·광고 없음, CSP `default-src 'self'` (`_headers`)
