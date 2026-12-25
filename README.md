# 요즘룩 (YOZM LOOK) — 코디·사이즈 추천 정적 웹앱

`https://yozmlook.pages.dev` (후보 도메인 `yozmlook.com`) · **Cloudflare Pages 정적 배포용** · 빌드 스텝 없음 · 백엔드 없음.

성별·연령·키·몸무게·선호 핏·스타일·계절·예산대를 입력하면

1. **내 체형 추천 사이즈** (아우터·상의·하의 인치/cm·신발 + 어깨·총장·기장 보정 팁)
2. **요즘 유행 브랜드 코디 3세트** (아우터·상의·하의·신발 4피스 + 포인트 액세서리 2개)
3. **이 착장을 완성하는 추천템** (신발·시계·가방·액세서리·향수) + **명품·하이엔드 한 끗 픽**

을 브라우저 안에서 즉시 계산해 보여 줍니다.

---

## 1. 사이트 구조

| 경로 | 내용 |
|---|---|
| `index.html` | 홈 — 에디션 배지, 계절 탭(현재 계절 자동 선택), 입력 폼, 결과 렌더링, FAQ |
| `assets/style.css` | 에디토리얼 디자인 시스템 (딥 차콜 · 웜 아이보리 · 테라코타, 1px 헤어라인, 다크모드) |
| `assets/config.js` | **단일 `SITE_URL`·브랜드 상수** |
| `assets/data.js` | 브랜드 카탈로그(의류·신발 26개, 액세서리 26개), 코디 룩 45개 템플릿, 컬러 팔레트, 사이즈 표 |
| `assets/art.js` | 자체 제작 SVG 일러스트 생성기 (의류·신발·가방·시계·모자·머플러·주얼리·향수병) |
| `assets/lookbook/` | **AI 생성 에디토리얼 룩북 8컷** (800×1000 JPG, 품질 84, EXIF 제거, 80~150KB) — 매핑은 `assets/config.js`의 `LOOKBOOK_IMAGES` |
| `assets/app.js` | 추천 엔진(사이즈·브랜드 매칭·가격·URL 공유) + UI + 제휴 전환 슬롯 |
| `data/trends.json` | **트렌드 데이터 (주간·월간 업데이트 시 이 파일만 교체)** — 에디션 배지, 시즌 키워드, 시즌 추천 신발, 향수 21종, 하이엔드 픽 13종 |
| `size-guide/` | 브랜드별 실측·오버핏 사이즈 가이드 |
| `about/`, `privacy/`, `terms/` | 소개 · 개인정보 처리방침 · 이용약관 |
| `404.html`, `favicon.svg`, `robots.txt`, `sitemap.xml`, `_headers` | 기술 파일 (CSP는 `_headers`) |
| `_gen_subpages.py` | 부가 페이지 정적 HTML 생성 스크립트(1회성 빌드 도구) |
| `_serve.py`, `_verify.py` | 로컬 CSP 재현 서버 + Playwright 검증 스크립트 |

---

## 2. 지원 범위

- **기본 조합 675가지** = 성별 3 × 연령 5 × 스타일 5 × 계절 3 × 예산 3
- **선호 핏 4종 포함 2,700가지** (키 140~200cm, 몸무게 35~130kg 연속 입력)
- 코디 룩 템플릿 45개 (스타일 5 × 계절 3 × 3세트)
- 의류·신발 브랜드 26개 + 액세서리 브랜드 26개 + 향수 21종 + 하이엔드 픽 13종
- 결과 URL 공유: `?g=m&a=30&h=178&w=74&f=regular&st=minimal&s=winter&b=basic`

---

## 3. 트렌드 업데이트 방법 (주간/월간)

`data/trends.json` **한 파일만 교체**하면 배지·시즌 키워드·시즌 추천 신발·향수·하이엔드 픽이 전체 사이트에 자동 반영됩니다.

| 필드 | 설명 |
|---|---|
| `meta.editionBySeason.{winter,fw,summer}` | 상단 스트립·히어로 배지 문구 (예: `2026 겨울 트렌드 업데이트 · 2026.12`) |
| `seasonMonths` | 계절 자동 감지용 월 매핑 (기본: 12·1·2 겨울 / 3·4·5·9·10·11 봄·가을 / 6·7·8 여름) |
| `seasonKeywords` | 계절 탭 아래 키워드 칩 |
| `seasonNotes` | "이 착장을 완성하는 추천템" 섹션 설명 |
| `seasonShoes` | 추천템 섹션의 시즌 신발 픽 (라벨·실루엣·컬러·검색어) |
| `perfumes[]` | 향수 픽 (`brand, name, family, notes, seasons[], genders[], ages[], styles[], tiers[], price[lo,hi], query, note`) |
| `highend[]` | 명품·하이엔드 픽 (`brand, item, category, note, price, genders[], seasons[], ages[], styles[], query, platforms[]`) |

- `tiers` 값: `value`(가성비) · `basic`(기본) · `premium`(업그레이드)
- `platforms` 값: `mytheresa` · `yoox` · `oliveyoung`
- 로드 실패(오프라인 등) 시 `assets/data.js`의 `TRENDS_FALLBACK`으로 자동 폴백합니다.
- 데이터를 바꾼 뒤 `_verify.py`를 다시 돌리면 전 조합(2,700개)이 깨지지 않는지 자동 점검합니다.

---

## 4. 제휴(어필리에이트) 전환 방법

현재는 **모든 버튼이 제휴 코드·태그가 없는 일반 검색 링크**입니다. (`assets/app.js`)

| 플랫폼 | 일반 검색 URL (현재) |
|---|---|
| 쿠팡 | `https://www.coupang.com/np/search?q=…` |
| 무신사 | `https://www.musinsa.com/search/goods?keyword=…` |
| 29CM | `https://www.29cm.co.kr/store/search?keyword=…` |
| 올리브영 | `https://www.oliveyoung.co.kr/store/search/getSearchMain.do?query=…` |
| Mytheresa | `https://www.mytheresa.com/kr/ko/search?q=…` |
| YOOX | `https://www.yoox.com/kr/{여성\|남성}/shoponline?text=…` |

> YOOX는 자동화 접근을 차단(Akamai)해 curl·헤드리스로 최종 리다이렉트 확인이 불가능했습니다. YOOX 공개 카테고리 URL(`/kr/여성/shoponline/…`)의 `?text=` 검색 형식을 따른 것이므로, 실제 오픈 전 일반 브라우저에서 한 번 눌러 확인해 주세요.

### 승인 후 켜는 법 (코드 수정 2곳)

1. `assets/app.js`의 `AFFILIATE_MAP[platform][검색어] = '발급받은 제휴 링크'` 입력
   - 키(검색어)는 화면에 표시되는 검색어와 정확히 같아야 합니다. 예: `'무신사 스탠다드 숏패딩'`, `'논픽션 포 레스트'`
2. 같은 파일 `AFFILIATE_CONFIG.enabled = true`, 그리고 사용할 플랫폼의 `on: true`

→ 해당 플랫폼 버튼만 제휴 링크로 바뀌고, 하단 안내 문구가 자동으로 대가성 문구로 교체됩니다.
(쿠팡 파트너스 문구 예: "이 링크는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받을 수 있습니다." — 플랫폼별 대가성 문구는 승인 안내에 맞춰 조정하세요.)

---

## 5. `image_url` 실사 사진 슬롯 (4:5)

모든 아이템 카드·추천템 카드의 프레임은 `aspect-ratio: 4 / 5`입니다.

- 데이터에 `image_url`이 없으면 **자체 SVG 일러스트가 빈틈없이 채웁니다** (현재 상태).
- `assets/data.js`의 `P(...)` / `A(...)` 또는 `data/trends.json` 항목에 `image_url: 'https://…/photo.jpg'`를 넣으면 사진이 자동으로 표시되고, 로드 실패 시 SVG로 폴백합니다.
- 외부 사진 도메인을 쓰려면 `_headers`의 CSP `img-src`에 해당 도메인을 추가하세요. (예: `img-src 'self' data: blob: https://img.example.com`)
- 브랜드 공식몰 사진·로고를 무단으로 쓰지 말고, **허용된 제휴 API가 제공하는 이미지**만 사용하세요.

---

## 5-1. AI 에디토리얼 룩북 (결과 상단 4:5 쇼케이스)

결과 상단(결과 헤더 바로 아래, 사이즈 카드 위)에 선택한 **성별·스타일·계절**에 가장 맞는 룩북 1컷을 크게 보여 줍니다. 기존 4피스 개별 SVG 카드와 구매 버튼은 그대로 유지됩니다.

- 매핑: `assets/config.js` → `LOOKBOOK_IMAGES` 배열 (`gender` · `styles` · `near` · `seasons` · `title` · `caption` · `items` · `palette` · `alt`)
- 선택 로직: `assets/app.js` → `pickLookbook(state)` — 같은 계절 → 같은 성별(없으면 유니섹스 컷) → 스타일 일치(`styles`), 없으면 `near`(가까운 대표 컷), 그래도 없으면 같은 성별·계절 첫 컷. 정확히 같은 컷이 아니면 안내 문구(`fitNote`)를 함께 표시합니다.
- 시즌 교체: `assets/lookbook/`에 새 JPG(4:5, 800×1000 권장)를 넣고 `LOOKBOOK_IMAGES` 항목만 바꾸면 자동 반영됩니다.
- **고지**: 모든 룩북 이미지 프레임에 `AI 생성 이미지` 배지, 이미지 하단 캡션에 `스타일 참고용 AI 생성 이미지 · 실제 판매 상품과 다를 수 있음`을 표시합니다(`LOOKBOOK_NOTICE`).
- 로드 실패 시 룩북 블록은 통째로 숨겨집니다 (깨진 이미지·빈 프레임 노출 방지).
- **현실 코디 원칙** — 런웨이·화보 핏, 과한 오버사이즈, 난해한 레이어드는 금지. 실제 한국 20~40대가 출근·데이트·주말에 그대로 입고 나갈 수 있는 스탠다드~세미오버 핏, 깔끔한 기장, 무난한 컬러(네이비·차콜·베이지·아이보리·블랙·데님), 한국 길거리·카페·사무실 앞 배경으로 생성합니다.
- 브랜드 로고·상표·실존 인물 닮은꼴 0% — 무지 의류, 자체 제작 AI 이미지만 사용합니다.

---

## 6. 도메인·`SITE_URL` 교체

1. `assets/config.js` → `SITE_URL` 변경
2. 정적 HTML의 `canonical` / `og:url` / JSON-LD / `sitemap.xml` / `robots.txt`의 `https://yozmlook.pages.dev`를 새 도메인으로 일괄 치환

```bash
grep -rl "yozmlook.pages.dev" --include="*.html" --include="*.xml" --include="*.txt" . | xargs sed -i "s#https://yozmlook.pages.dev#https://yozmlook.com#g"
```

---

## 7. 로컬 미리보기·검증

```bash
cd work/yojeum-fashion
python3 -m http.server 8080            # 또는 CSP 헤더까지 재현: python3 _serve.py 8765

# Playwright 검증 (PEP 668 환경의 chromium 공유 라이브러리 경로 포함)
(python3 _serve.py 8765 &) ; sleep 1
LD_LIBRARY_PATH=/workspace/.local/chromium-libs/usr/lib/x86_64-linux-gnu python3 _verify.py
```

`_verify.py`가 확인하는 것:

- 데스크톱(1440)·모바일(390) 전 페이지 HTTP 200, 콘솔/페이지 오류 0, 페이지 외 요청 0, 가로 오버플로 0
- 8개 대표 조합 × 2 뷰포트 스팟체크 (사이즈·코디 3세트·추천템 6개·하이엔드·구매 링크)
- 폼 입력 → 결과 → URL 쿼리 복원 → 링크 복사 → 슬라이더 라이브 업데이트
- 브라우저 내 엔진으로 **전 조합 2,700개** 전수 계산 (실패 0, 가격·브랜드·링크 유효성)
- 정적 검사: 인라인 style/스크립트/이벤트 0, 외부 정적 리소스 0, 금지어(회사명·실명 등) 0, 가짜 제휴 파라미터(`af=`, `tag=` 등) 0
- 스크린샷: `downloads/yojeum_fashion_home_mob_1225.png`, `downloads/yojeum_fashion_result_desk_1225.png` (+ QA 컷 `_shots/`)

### 최근 검증 결과 (2026-12-25)

- 전 페이지 12/12 OK (status 200 · overflow 0px · errors 0)
- 조합 스팟체크 16/16 OK (데스크톱 8 + 모바일 8)
- 전 조합 2,700/2,700 성공 (실패 0)
- 외부 이미지 0 · 가짜 제휴 파라미터 0 · 회사명/실명 0
- 계절 자동 선택: 12월 → `winter`, 배지 `2026 겨울 트렌드 업데이트 · 2026.12`

---

## 8. Cloudflare Pages 배포

1. GitHub에 새 저장소 생성(예: `yozmlook`) 후 이 폴더를 push
   ```bash
   git remote add origin https://github.com/<계정>/yozmlook.git
   git push -u origin main
   ```
2. Cloudflare 대시보드 → **Workers & Pages → Create → Pages → Connect to Git** → 저장소 선택
3. Framework preset: **None**, Build command: 비움, Build output directory: **`/`**
4. **Save and Deploy** → `https://<프로젝트명>.pages.dev` (프로젝트명을 `yozmlook`으로 하면 `https://yozmlook.pages.dev`)
5. 도메인 연결 시 6번 절차로 `SITE_URL` 교체

---

## 9. 법적·안전 원칙

- **브랜드 공식 사진·로고 무단 사용 0%** — 모든 비주얼은 자체 SVG 실루엣·컬러 팔레트 카드
- **가짜 제휴 코드 0건** — 일반 검색 링크만 사용, 하단·결과 하단에 사실 안내 문구 상시 표시
- **의료·외모 평가 표현 0건** — BMI·비만 판정 없이 중립 핏 안내(슬림 핏 · 레귤러 · 세미오버 · 오버핏)만 사용
- **서버 저장 0%** — 100% 브라우저 로컬 계산, `localStorage`는 최근 입력값·테마만
- **외부 스크립트 0건** — 분석·광고 없음, CSP `default-src 'self'` (`_headers`)
