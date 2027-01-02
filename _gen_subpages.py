# -*- coding: utf-8 -*-
"""요즘룩 (YOZM LOOK) — 부가 페이지(정적 HTML) 생성 스크립트 (1회성 빌드 도구).
실제 배포 산출물은 같은 폴더의 size-guide/, about/, privacy/, terms/, 404.html 입니다.
v2 화이트 룩북형 리뉴얼 — 헤더/푸터/서브페이지 톤 통일.
"""
import io, os

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://yozmlook.com"


def header(active):
    def cur(key):
        return ' aria-current="page"' if active == key else ''
    return f'''<a class="skip-link" href="#main">본문으로 건너뛰기</a>

<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/" aria-label="요즘룩 홈">
      <span class="brand-word">YOZM LOOK</span>
      <span class="brand-ko">요즘룩</span>
    </a>
    <nav class="site-nav" aria-label="주요 메뉴">
      <a href="/#lookbook">LOOK</a>
      <a href="/size-guide/"{cur("size-guide")}>SIZE</a>
      <a href="/gift/"{cur("gift")}>GIFT</a>
      <a href="/about/"{cur("about")}>INFO</a>
    </nav>
    <a class="size-pill" href="/#info">내 사이즈</a>
  </div>
</header>'''


def footer():
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <a class="brand" href="/" aria-label="요즘룩 홈"><span class="brand-word">YOZM LOOK</span><span class="brand-ko">요즘룩</span></a>
        <p>실착 룩북으로 요즘 코디를 먼저 보고, 선택하면 내 사이즈와 이미지 속 아이템 구성·비슷한 스타일 검색 링크를 보여 주는 독립 패션 가이드입니다. 각 브랜드의 공식 앱이 아닙니다.</p>
      </div>
      <nav class="footer-nav" aria-label="바닥 메뉴">
        <a href="/">룩북</a>
        <a href="/gift/">선물 추천</a>
        <a href="/size-guide/">사이즈 가이드</a>
        <a href="/about/">소개</a>
        <a href="/inquiry/">비공개 문의</a>
        <a href="/privacy/">개인정보 처리방침</a>
        <a href="/terms/">이용약관</a>
      </nav>
    </div>
    <nav class="footer-nav footer-collections" aria-label="추천 코디 컬렉션">
      <span class="footer-collections-label">추천 컬렉션</span>
      <a href="/collections/20s-women-winter-date/">20대 여자 겨울 데이트룩</a>
      <a href="/collections/30s-men-office/">30대 남자 출근 코디</a>
      <a href="/collections/20s-men-daily/">20대 남자 데일리 캐주얼</a>
      <a href="/collections/30s-women-business/">30대 여자 오피스룩·하객룩</a>
      <a href="/collections/10s-student-winter/">10대 중·고등학생 겨울 사복</a>
      <a href="/collections/40s-modern-daily/">40대 모던·미니멀 데일리</a>
    </nav>
    <p class="footer-note" id="affiliate-notice-foot">이 사이트는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
    <p class="footer-note">브랜드명·상표는 각 소유자의 자산이며, 브랜드 공식 사진·로고는 사용하지 않습니다. 비주얼은 스타일 참고용 AI 생성 룩북 이미지(실제 판매 상품 아님)로 구성됩니다. 룩북 입력값은 서버로 전송되지 않고 브라우저에만 저장되며, 비공개 문의게시판에 작성한 글만 서버에 저장됩니다.</p>
    <p class="footer-copy">© 2026 요즘룩 (YOZM LOOK). All rights reserved.</p>
    <p class="footer-count" id="site-counter" data-site="yozmlook"></p>
  </div>
</footer>

<div class="toast" id="toast" role="status" aria-live="polite"></div>'''


def page(slug, title, desc, body, jsonld="", noindex=False, active="", extra_scripts=""):
    path = os.path.join(ROOT, slug, "index.html") if slug else os.path.join(ROOT, "404.html")
    if slug:
        os.makedirs(os.path.dirname(path), exist_ok=True)
    canonical = f"{SITE}/{slug}/" if slug else ""
    robots = '\n<meta name="robots" content="noindex, follow">' if noindex else ""
    canon_tag = f'\n<link rel="canonical" href="{canonical}">' if canonical else ""
    ld = ""
    if jsonld:
        ld = f'\n<script type="application/ld+json">{jsonld}</script>'
    ogurl = f'\n<meta property="og:url" content="{canonical}">' if canonical else ""
    html = f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">{robots}{canon_tag}
<meta property="og:type" content="website">
<meta property="og:site_name" content="요즘룩 (YOZM LOOK)">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">{ogurl}
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/favicon.svg?v=28" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/style.css?v=28">
<script src="/assets/config.js?v=28" defer></script>
<script src="/assets/app.js?v=28" defer></script>
<script src="/assets/counter.js?v=28" defer></script>
<script src="/assets/ga4.js" defer></script>{extra_scripts}{ld}
</head>
<body>
{header(active)}

<main id="main">
{body}
</main>

{footer()}
</body>
</html>
'''
    with io.open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", os.path.relpath(path, ROOT))


# ─────────────────────────────────────────────────────────────
# 1. 사이즈 가이드
# ─────────────────────────────────────────────────────────────
MEN = [
    ("85", "XS", "90", "41", "64", "58"), ("90", "S", "95", "43", "66", "60"),
    ("95", "M", "100", "44.5", "68", "61"), ("100", "L", "105", "46", "70", "62.5"),
    ("105", "XL", "110", "47.5", "72", "64"), ("110", "2XL", "115", "49", "74", "65.5"),
    ("115", "3XL", "120", "50.5", "76", "67"),
]
WOMEN = [
    ("80", "XS", "80", "36", "57", "55"), ("85", "S", "85", "37.5", "59", "56.5"),
    ("90", "M", "90", "39", "61", "58"), ("95", "L", "95", "40.5", "63", "59.5"),
    ("100", "XL", "100", "42", "65", "61"),
]


def rows(data):
    return "\n".join(
        f'<tr><td>{label} ({code})</td><td>{chest}cm</td><td>{sh}cm</td><td>{ln}cm</td><td>{slv}cm</td></tr>'
        for code, label, chest, sh, ln, slv in data
    )


INCH = [(24, 61), (26, 66), (28, 71), (30, 76), (32, 81), (34, 86), (36, 91), (38, 97), (40, 102), (42, 107)]
inch_rows = "\n".join(f'<tr><td>{i}인치</td><td>{c}cm</td></tr>' for i, c in INCH)

BRAND_FIT = [
    ("유니클로", "라인마다 핏 차이가 큼", "정사이즈 기준, 릴렉스·와이드 라인은 실측표 우선 확인"),
    ("자라", "슬림~정사이즈", "오버핏 룩은 한 사이즈 업, 코트는 정사이즈 추천"),
    ("코스", "드롭숄더·루즈 실루엣", "정사이즈가 이미 여유 있는 핏 — 오버핏이면 한 사이즈 다운도 고려"),
    ("에잇세컨즈 · 스파오 · 탑텐", "정사이즈 스탠다드", "가성비 라인은 정사이즈, 오버핏은 한 사이즈 업"),
    ("지오다노", "남성 정사이즈 클래식", "정사이즈 기본, 셔츠는 목둘레 실측 확인"),
    ("8SECONDS · 미쏘", "여성 정사이즈", "정사이즈 기준, 오버핏은 한 사이즈 업"),
    ("마뗑킴", "여성 오버핏 실루엣", "정사이즈~한 사이즈 다운이 자연스러운 룩"),
    ("마리떼 · 디스이즈네버댓", "스트릿 오버핏", "정사이즈가 넉넉, 딱 맞게를 원하면 한 사이즈 다운"),
    ("세터 · 던스트", "여성 미니멀 정사이즈", "정사이즈 기준, 아우터는 이너 여유로 한 사이즈 업도 가능"),
    ("폴로 랄프로렌", "클래식 레귤러 핏", "정사이즈, 오버핏은 한 사이즈 업"),
    ("노스페이스 · K2 · 디스커버리", "기능성 아웃도어 핏", "레이어를 고려해 한 사이즈 업, 다운 자켓은 실측표 확인"),
    ("뉴발란스 · 아식스 · 나이키", "운동화 정사이즈", "정사이즈 기준, 발볼이 넓으면 반 사이즈 업"),
    ("살로몬", "기능성 타이트 핏", "정사이즈~반 사이즈 업, 두꺼운 양말은 반 사이즈 업"),
    ("컨버스 · 반스", "캔버스 정사이즈", "정사이즈 기준, 발이 넓으면 반 사이즈 업"),
]
brand_rows = "\n".join(f'<tr><td>{b}</td><td>{f}</td><td>{t}</td></tr>' for b, f, t in BRAND_FIT)

size_guide_body = f'''<div class="wrap page-head">
  <p class="overline">SIZE GUIDE</p>
  <h1>브랜드별 실측 · 오버핏<br>사이즈 고르는 법</h1>
  <p>요즘룩이 추천 사이즈를 계산하는 기준과 온라인으로 옷을 살 때 실패를 줄이는 실측 확인 요령입니다. 일반 체형 기준 참고용 추정치이며 브랜드·시즌·제품별 실측 차이가 있습니다.</p>
</div>
<div class="wrap prose">
  <h2>1. 상의 호칭과 대표 실측</h2>
  <p>국내 온라인몰의 호칭(85·90·95·100…)은 가슴둘레 기준입니다. 어깨·총장·소매는 일반적인 제품 실측 추정값입니다.</p>
  <h3>남성 · 유니섹스 상의</h3>
  <div class="table-wrap"><table class="data">
    <thead><tr><th>호칭</th><th>권장 가슴둘레</th><th>어깨</th><th>총장</th><th>소매</th></tr></thead>
    <tbody>
{rows(MEN)}
    </tbody>
  </table></div>
  <h3>여성 상의</h3>
  <div class="table-wrap"><table class="data">
    <thead><tr><th>호칭</th><th>권장 가슴둘레</th><th>어깨</th><th>총장</th><th>소매</th></tr></thead>
    <tbody>
{rows(WOMEN)}
    </tbody>
  </table></div>
  <p class="note">같은 100(L)이라도 브랜드·품목에 따라 가슴 단면이 2~4cm씩 다릅니다. 상세페이지 실측표의 ‘가슴 단면 × 2’를 먼저 확인하세요.</p>

  <h2>2. 하의 인치 ↔ cm</h2>
  <p>데님·치노·슬랙스는 인치 표기를 씁니다. 요즘룩의 하의 추천은 허리둘레 기준이며, 와이드 팬츠는 밑위와 총장도 함께 보는 것이 좋습니다.</p>
  <div class="table-wrap"><table class="data">
    <thead><tr><th>인치</th><th>허리둘레</th></tr></thead>
    <tbody>
{inch_rows}
    </tbody>
  </table></div>

  <h2>3. 브랜드별 핏 경향</h2>
  <p>일반적으로 알려진 브랜드별 핏 경향입니다. 시즌·라인·제품에 따라 달라지므로 구매 전에는 항상 상세 실측표를 우선하세요.</p>
  <div class="table-wrap"><table class="data">
    <thead><tr><th>브랜드</th><th>핏 경향</th><th>선택 팁</th></tr></thead>
    <tbody>
{brand_rows}
    </tbody>
  </table></div>

  <h2>4. 오버핏 사이즈 공식</h2>
  <ul>
    <li><strong>슬림(딱 맞게)</strong> — 상의는 한 사이즈 다운까지 고려. 신축성 없는 셔츠·재킷은 가슴 단면부터 확인.</li>
    <li><strong>스탠다드(기본)</strong> — 표기 사이즈 그대로.</li>
    <li><strong>여유(세미오버)</strong> — 상의·아우터 모두 한 사이즈 업.</li>
    <li><strong>오버핏</strong> — 상의 두 사이즈 업, 아우터 한 사이즈 업. 어깨가 지나치게 넓은 제품보다 셋업·니트가 자연스럽습니다.</li>
  </ul>

  <h2>5. 실측표 읽는 법</h2>
  <ul>
    <li><strong>가슴 단면</strong> — 겨드랑이 아래 좌우 폭 × 2. 권장 가슴둘레보다 4~8cm 여유가 있으면 편한 핏입니다.</li>
    <li><strong>어깨너비</strong> — 등판 좌우 봉제선 사이. 내 어깨 추정값 ±2cm 안쪽이 깔끔합니다.</li>
    <li><strong>총장</strong> — 상의는 골반을 살짝 덮는 길이, 아우터는 그보다 4~8cm 긴 제품이 비율이 안정적입니다.</li>
    <li><strong>소매 길이</strong> — 키가 큰 편이면 소매가 짧게 나오는 제품은 피하세요.</li>
  </ul>

  <h2>6. 내 추천 사이즈 바로 보기</h2>
  <p>홈의 620컷 룩북에서 사진을 선택하면 상의·하의·신발 추천 사이즈와 이미지 속 아이템명·AI 이미지 기준 비슷한 스타일 검색 링크를 바로 확인할 수 있습니다.</p>
  <div class="cta-row">
    <a class="btn-primary" href="/#lookbook">룩북 보기 <span aria-hidden="true">→</span></a>
    <a class="btn-ghost" href="/about/">요즘룩 소개</a>
  </div>
  <p class="note">요즘룩의 사이즈 정보는 일반 체형 기준 참고용 추정치이며, 의학적·의료적 판단이 아닙니다. 브랜드 상세페이지 실측표가 항상 우선입니다.</p>
</div>'''

size_guide_ld = ('{"@context":"https://schema.org","@graph":['
                 f'{{"@type":"Article","headline":"브랜드별 실측·오버핏 사이즈 고르는 법","inLanguage":"ko","url":"{SITE}/size-guide/","author":{{"@type":"Organization","name":"요즘룩 (YOZM LOOK)"}},"publisher":{{"@type":"Organization","name":"요즘룩 (YOZM LOOK)"}}}},'
                 f'{{"@type":"BreadcrumbList","itemListElement":[{{"@type":"ListItem","position":1,"name":"요즘룩","item":"{SITE}/"}},{{"@type":"ListItem","position":2,"name":"사이즈 가이드","item":"{SITE}/size-guide/"}}]}}]}}')

page("size-guide",
     "사이즈 가이드 — 브랜드별 실측·오버핏 사이즈 고르는 법 | 요즘룩 (YOZM LOOK)",
     "한국 상의 호칭과 실측표, 하의 인치↔cm 변환, 브랜드별 핏 경향, 오버핏 사이즈 고르는 법. 요즘룩 사이즈 추천의 기준을 정리했습니다.",
     size_guide_body, size_guide_ld, active="size-guide")

# ─────────────────────────────────────────────────────────────
# 2. 소개
# ─────────────────────────────────────────────────────────────
about_body = f'''<div class="wrap page-head">
  <p class="overline">ABOUT</p>
  <h1>요즘룩 (YOZM LOOK)</h1>
  <p>620컷의 실착 룩북에서 마음에 드는 코디를 고르면, 내 키·몸무게에 맞는 추천 사이즈와 이미지 속 아이템 구성·AI 이미지 기준 비슷한 스타일 검색 링크를 한 번에 보여 주는 패션 가이드입니다. 마음에 드는 룩은 ♥ 찜으로 모아 보거나 공유 링크로 바로 보낼 수 있습니다.</p>
</div>
<div class="wrap prose">
  <h2>이렇게 동작합니다</h2>
  <ul>
    <li><strong>620컷 룩북 먼저</strong> — 여성 388컷 · 남성 232컷(키즈 · 10대 14세~ · 20대 · 30대 · 40대+)의 착용 모습을 갤러리로 먼저 보여 줍니다. 맨 앞 0~9번에는 최신 v20 40대 남녀 와이드 팬츠 신규 10컷(40대 여 5컷·40대 남 5컷 · 다크 인디고·생지 와이드 데님·아이보리·브라운 투턱 와이드 팬츠·차콜·미드 그레이 투턱 와이드 울 슬랙스·코듀로이 와이드 팬츠·베이지·올리브 와이드 치노 · 바지통이 넓은 와이드 실루엣 · 전원 정면)이 먼저 오고, 이어서 10~19번에는 v19 30대 남녀 와이드 팬츠 신규 10컷(30대 여 5컷·30대 남 5컷 · 생지·중청·흑청 와이드 데님·원턱·투턱 와이드 울 슬랙스·코듀로이 와이드 팬츠·크림 코튼 와이드 팬츠·베이지 와이드 치노 · 바지통이 넓은 와이드 실루엣 · 전원 정면), 이어서 20~29번에는 v18 3040 남성 도톰한 목티 신규 10컷(30대 남 5컷·40대 남 5컷 · 세미오버핏·클래식 스탠다드핏 · 골지·케이블·캐시미어 혼방 헤비 터틀넥 · 전원 정면), 이어서 40~79번에는 v16 20·30대 남녀 우유빛 하이키 신규 40컷(20대 여 10컷·30대 여 10컷·20대 남 10컷·30대 남 10컷 · 5컨셉×2컷 · 우유빛 하이키 스튜디오 배경), 이어서 80~129번에는 v15 20대 여성 우유빛 하이키 신규 50컷(데일리 10컷·미니멀 10컷·비즈니스 10컷·클래식 10컷·여친룩 10컷 · 우유빛 하이키 카페·크림 스튜디오 배경), 이어서 130~131번에는 v14 20대 여성 우유빛 하이키 신규 2컷(여친룩 1컷·미니멀 1컷 · 밝은 카페·크림 스튜디오 배경), 이어서 132~231번에는 v12 20·30대 다양한 스타일 100컷(20대 여 25·30대 여 25·20대 남 25·30대 남 25 · 5컨셉×5컷: 데일리·미니멀·비즈니스·클래식·여친룩[남성은 남친룩] · 스트릿·고프코어·프레피·올드머니·레더·시어링·무스탕·트렌치·맥코트·바시티·퀼팅·다운·데님온데님·카고·조거·플리츠·머메이드·새틴원피스), 이어서 232~381번에는 v11 20·30대 100컷(전원 정면)과 10대 50컷(중·고등학생 일상 사복 5컨셉×남·여×5컷)이 교차 배치되어 있고, 그 뒤로 v10 7등신·롱다리 3컷(30대 초반 여 22·23·24세: 연남동·한남동·성수동 · 여친룩·데이트·데일리)과 v8 99컷(3040 여성 5컨셉×20 · 서울 50여 지명)과 v7 스커트 9컷(머메이드·레더 H라인·울 랩·새틴 슬립·코듀로이·하운드투스 펜슬·샤 레이어드·울 맥시 플레어·워시드 데님)과 2026 F/W 트렌드 20컷이 이어집니다.</li>
    <li><strong>♥ 찜 · 1초 공유</strong> — 카드 왼쪽 위 하트와 룩 상세의 찜 버튼으로 마음에 드는 룩을 모아 <strong>♥ 찜 (N)</strong> 필터로 다시 볼 수 있습니다. 룩 상세의 <strong>공유</strong> 버튼은 모바일에서는 기기 공유 시트를, PC에서는 <code>/look/룩ID/</code> 룩 상세 페이지 링크 복사를 제공하며, 받은 링크로 열면 해당 룩의 정적 상세 페이지가 바로 열립니다. 홈에서 사진을 누를 때 열리는 상세 드로어에도 <strong>상세 페이지 보기</strong> 링크가 있습니다.</li>
    <li><strong>오늘 기온 맞는 코디 배너</strong> — 서울 현재 기온을 무료 공개 API(Open-Meteo)로 읽어 <strong>오늘 서울 ○°C · 딱 맞는 겨울 코디 보기</strong> 배너를 보여 주고, 누르면 기온에 맞는 아우터 두께·스타일의 룩만 한 번에 걸러 줍니다.</li>
    <li><strong>엄격 필터</strong> — 성별(전체·남성·여성) · 연령(전체·키즈·10대 (14세~)·20대·30대·40대+) · 컨셉(전체·데일리·미니멀·비즈니스·클래식·여친룩·남친룩)을 고르면 조건에 맞는 룩만 보여 줍니다. 상단 성별·연령 설정도 같은 필터와 바로 연동됩니다.</li>
    <li><strong>사진 선택 → 상세 구성</strong> — 사진을 누르면 왼쪽 컬럼에 룩 이미지 3컷(전신 · 상의 디테일 · 하의·슈즈 클로즈업, 누르면 크게 보기)이 세로로 보이고, 추천 사이즈, 3색 팔레트와 스타일 노트, 기본 4종(아우터·상의·하의·신발)의 AI 이미지 기준 아이템명과 추천 사이즈 칩, AI 코디 이미지 기준 비슷한 스타일 검색 버튼을 보여 줍니다.</li>
    <li><strong>쿠팡 비슷한 옷 찾기</strong> — 각 상품 행은 AI 코디 이미지에 보이는 아이템의 성별·컬러·소재·핏·품목을 검색어로 삼아 <strong>쿠팡 비슷한 옷 찾기</strong>(쿠팡 파트너스 추적 링크 · 기본 검정 강조) 1개 버튼으로 연결합니다. 드로어에는 편집부의 <strong>에디터 핏·체형 노트</strong>(장점·주의점)를 함께 제공합니다.</li>
    <li><strong>내 정보는 화면에서 바로</strong> — 키·몸무게·성별·연령·핏은 인라인 바에서 언제든 수정할 수 있고, 브라우저에만 저장됩니다.</li>
  </ul>

  <h2>숫자로 보는 요즘룩</h2>
  <ul>
    <li>룩북 컷 <strong>620컷</strong> — 여성 388컷 · 남성 232컷 (키즈 20 · 10대 50 · 20대 202 · 30대 224 · 40대 92 · 40대+ 27 / 데일리 125 · 미니멀 125 · 비즈니스 123 · 클래식 124 · 여친룩 78 · 남친룩 45)</li>
    <li>구성 상품 <strong>5,540개</strong> — 아우터 · 상의 · 하의 · 신발 기본 4종을 룩 상세에 표시(카탈로그에는 악세서리·안경/선글라스·가방·향수·벨트 참고 데이터 포함)</li>
    <li>검색 버튼 <strong>5,540행 전부</strong> — 모든 상품 행에 <strong>쿠팡 비슷한 옷 찾기</strong>(쿠팡 파트너스 추적 링크) 1종. 검색어는 AI 코디 이미지에 보이는 아이템의 컬러·소재·핏·품목 기준</li>
    <li>추천 컬렉션 6종 — 20대 여자 겨울 데이트룩 · 30대 남자 출근 코디 · 20대 남자 데일리 캐주얼 · 30대 여자 오피스룩·하객룩 · 10대 중·고등학생 겨울 사복 · 40대 모던·미니멀 데일리 (검색 롱테일 정적 페이지)</li>
    <li>모델 기준 사이즈 — 각 룩 카드와 드로어에 AI 룩북 피규어의 참고 사이즈(키·몸무게·상의/하의)를 표시해 내 추천 사이즈와 바로 비교할 수 있습니다.</li>
  </ul>

  <h2>지키는 원칙</h2>
  <ul>
    <li><strong>공식 사진·로고 미사용</strong> — 브랜드 공식 쇼핑몰 이미지를 사용하지 않습니다. 룩북은 스타일 참고용 AI 생성 이미지이며 실제 판매 상품의 색상·디테일과 다를 수 있습니다.</li>
    <li><strong>의료·외모 평가 표현 없음</strong> — BMI·비만 판정 같은 표현 없이 중립적인 핏 안내(슬림 · 스탠다드 · 여유 · 오버핏)만 사용합니다.</li>
    <li><strong>룩북 입력값은 서버 저장 없음</strong> — 키·몸무게·성별·연령은 서버로 전송되지 않고 브라우저 로컬 저장소에만 남습니다. 비공개 문의게시판(/inquiry/)에 작성한 글만 서버에 비공개로 저장됩니다.</li>
    <li><strong>정직한 링크</strong> — AI 코디 이미지와 다른 단품으로 바로 이동하던 고정 상품 링크 대신, AI 코디 이미지에 보이는 아이템의 컬러·소재·핏·품목 검색어로 비슷한 스타일 검색 결과에 연결합니다. 상품 행에는 AI 코디 이미지 속 아이템명과 추천 사이즈만 표시하며, 실제 구입은 검색 결과에서 직접 고릅니다.</li>
    <li><strong>정직한 링크 안내</strong> — 쿠팡 비슷한 옷 찾기 버튼과 상단 쿠팡 간편링크는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다(파트너스 ID AF8094267).</li>
    <li><strong>가격 표시 없음</strong> — 요즘룩은 참고 상품의 가격을 표시하지 않습니다. 실제 가격·재고·배송 조건은 판매처에서 확인하세요.</li>
  </ul>

  <h2>자주 받는 질문</h2>
  <ul>
    <li><strong>룩북 사진은 실제 판매 상품인가요?</strong> 아니요. 스타일 참고용 AI 생성 이미지입니다. 각 아이템은 AI 코디 이미지에 보이는 아이템명(검색어)을 기준으로 비슷한 스타일 검색 결과에 연결하며, 실제 구매는 검색 결과에서 직접 고릅니다.</li>
    <li><strong>브랜드 공식 앱인가요?</strong> 아닙니다. 요즘룩은 독립 패션 가이드이며 브랜드명·상표는 각 소유자의 자산입니다.</li>
    <li><strong>입력한 정보가 저장되나요?</strong> 룩북 입력값은 서버에 저장되지 않고 브라우저 로컬 저장소에만 남습니다. 문의게시판에 작성한 글은 비공개로 서버에 저장되며 글번호와 비밀번호를 아는 본인만 열람할 수 있습니다.</li>
    <li><strong>문의는 어떻게 보내나요?</strong> 이메일 대신 <strong>비공개 문의게시판</strong>(<a href="/inquiry/">/inquiry/</a>)에서 접수합니다. 이메일 주소는 받지 않으며, 답변은 같은 게시판에서 글번호와 비밀번호로 확인합니다.</li>
    <li><strong>구매 링크는 제휴 링크인가요?</strong> 쿠팡 비슷한 옷 찾기 버튼과 상단 쿠팡 간편링크는 쿠팡 파트너스 활동의 일환으로 일정액의 수수료를 제공받습니다(파트너스 ID AF8094267).</li>
  </ul>
  <div class="cta-row">
    <a class="btn-primary" href="/#lookbook">룩북 보기 <span aria-hidden="true">→</span></a>
    <a class="btn-ghost" href="/inquiry/">비공개 문의게시판</a>
    <a class="btn-ghost" href="/size-guide/">사이즈 가이드</a>
  </div>
</div>'''

about_ld = ('{"@context":"https://schema.org","@graph":['
            f'{{"@type":"AboutPage","name":"요즘룩 (YOZM LOOK) 소개","url":"{SITE}/about/","inLanguage":"ko"}},'
            f'{{"@type":"Organization","name":"요즘룩 (YOZM LOOK)","alternateName":"YOZM LOOK","url":"{SITE}/"}},'
            f'{{"@type":"BreadcrumbList","itemListElement":[{{"@type":"ListItem","position":1,"name":"요즘룩","item":"{SITE}/"}},{{"@type":"ListItem","position":2,"name":"소개","item":"{SITE}/about/"}}]}}]}}')

page("about",
     "요즘룩 (YOZM LOOK) 소개 — 실착 룩북과 내 사이즈",
     "요즘룩(YOZM LOOK)은 실착 룩북을 먼저 보여 주고, 선택한 룩의 추천 사이즈와 이미지 속 아이템 구성·검색 링크를 안내하는 패션 가이드입니다. 공식 사진 미사용·서버 저장 없음·정직한 링크 안내 원칙을 지킵니다.",
     about_body, about_ld, active="about")

# ─────────────────────────────────────────────────────────────
# 3. 개인정보 처리방침
# ─────────────────────────────────────────────────────────────
privacy_body = f'''<div class="wrap page-head">
  <p class="overline">PRIVACY POLICY</p>
  <h1>개인정보 처리방침</h1>
  <p>시행일: 2027년 1월 1일 · 요즘룩 (YOZM LOOK)</p>
</div>
<div class="wrap prose">
  <h2>1. 수집하는 개인정보</h2>
  <p>요즘룩 (YOZM LOOK)은 회원가입·로그인 기능이 없으며, 키·몸무게·성별·연령 등 룩북 입력값을 서버로 수집하거나 전송하지 않습니다. 모든 입력과 계산은 이용자의 브라우저 안에서만 이뤄집니다. 다만 <strong>비공개 문의게시판</strong>(/inquiry/)을 이용할 때에 한해 아래 2항의 정보만 수집합니다. 이메일 주소는 문의 수단으로도 수집하지 않습니다.</p>

  <h2>2. 비공개 문의게시판에서 수집하는 정보</h2>
  <ul>
    <li><strong>작성자가 입력한 정보</strong> — 문의 유형(제휴·협업 / 사이즈·코디 문의 / 오류 제보 / 기타), 닉네임(선택, 최대 20자), 제목, 내용, 본인 글 열람용 비밀번호(4~16자). 비밀번호는 원문을 저장하지 않고 <strong>복원할 수 없는 단방향 해시(PBKDF2-SHA256, 개별 무작위 솔트)</strong>로만 저장합니다.</li>
    <li><strong>운영자 답변</strong> — 답변 내용과 작성·답변 일시.</li>
    <li><strong>스팸·악용 방지용 정보</strong> — 같은 접속지에서 짧은 시간에 문의를 반복 접수하는 것을 막기 위해 접속 IP 주소를 최대 10분 동안만 임시 보관한 뒤 자동으로 삭제합니다. 이 기록은 문의 데이터와 분리되어 있으며 다른 목적으로 사용하지 않습니다.</li>
  </ul>
  <p>수집 목적은 문의 접수, 작성자 본인 확인(글번호·비밀번호), 답변 등록·열람에 한정되며, 위 정보를 제3자에게 판매·제공하지 않습니다. 요즘룩의 서버 저장 인프라로 Cloudflare(KV)를 이용합니다.</p>
  <p>문의 글은 목록에 <strong>비공개</strong>로만 표시(유형·날짜·답변 상태)되며, 원문과 답변은 글번호와 비밀번호를 입력한 작성자 본인(과 운영자)만 열람할 수 있습니다.</p>

  <h2>3. 브라우저 로컬 저장소(localStorage)</h2>
  <p>편의를 위해 최근 입력값(성별·연령·키·몸무게·선호 핏), 바구니에 담은 상품, <strong>♥ 찜한 룩 목록</strong>, 그리고 <strong>클릭 통계</strong>(쿠팡 검색 버튼, 공유, 찜 클릭 횟수의 합계 숫자)가 이용자 기기의 브라우저 로컬 저장소에만 저장됩니다. 서버로 전송되지 않으며, 브라우저의 사이트 데이터 삭제를 통해 언제든 지울 수 있습니다.</p>

  <h2>4. 쿠키·추적 도구</h2>
  <p>요즘룩은 입력값·이름·연락처처럼 이용자를 직접 식별하는 정보를 분석 도구로 보내지 않으며, 광고 스크립트나 광고 픽셀은 사용하지 않습니다. 다만 방문 현황과 인기 룩·선물·버튼 클릭을 파악해 사이트 구성을 개선하기 위해 <strong>Google Analytics 4 (GA4)</strong>, 쿠키를 사용하지 않는 <strong>Cloudflare Web Analytics</strong>, 자체 방문 카운터를 사용합니다.</p>
  <p><strong>Google Analytics 4</strong> — 측정 ID <code>G-YH11GGJFCE</code>(Google LLC)의 측정 스크립트를 <code>www.googletagmanager.com</code>에서 불러와 <code>*.google-analytics.com</code>·<code>*.analytics.google.com</code>으로 집계 데이터를 전송합니다. GA4는 브라우저에 분석 쿠키(<code>_ga</code>, <code>_ga_*</code>, 최대 14개월 보관)를 저장해 무작위 방문자 식별자로 페이지 조회수·체류 시간·유입 경로·국가·기기 유형을 집계하고, 아래 사이트 상호작용 이벤트를 함께 기록합니다.</p>
  <ul>
    <li><code>look_click</code> — 룩 카드·룩 상세 열기 (룩 ID, 성별·연령, 컨셉 필터, 페이지 경로)</li>
    <li><code>gift_click</code> — /gift/ 선물 카드·선물 추천 바로가기 클릭 (선물 ID·이름, 페이지 경로)</li>
    <li><code>shop_click</code> — 쿠팡 검색·&lsquo;쿠팡 비슷한 옷 찾기&rsquo; 링크 클릭 (버튼 이름, 이동 호스트, 룩 ID·부위, 페이지 경로)</li>
    <li><code>filter_click</code> — 컨셉·대상·예산·상황·성별·연령·핏·날씨·찜·검색어 필터 선택 (필터 종류·값, 페이지 경로)</li>
  </ul>
  <p>이 이벤트에는 키·몸무게·이메일·닉네임·문의 내용 등 이용자가 입력한 정보가 포함되지 않으며, 룩북 입력값은 지금처럼 브라우저에만 저장됩니다. GA4 속성의 이벤트 데이터 보관 기간은 <strong>14개월</strong>이며, 기간이 지난 데이터는 자동 삭제됩니다.</p>
  <p>유럽경제지역(EEA)·영국·스위스에서는 Google Consent Mode v2 기본값에 따라 동의 전까지 분석 쿠키가 저장되지 않고 쿠키 없는 익명 집계만 전송됩니다. 대한민국을 포함한 그 밖의 지역에서는 분석 쿠키가 기본으로 사용됩니다. 이용자는 브라우저 설정에서 쿠키를 차단하거나 삭제할 수 있고, Google이 제공하는 &lsquo;Google Analytics 차단 브라우저 부가기능(Opt-out Browser Add-on)&rsquo;을 설치해 GA4 수집을 거부할 수도 있습니다. 쿠키를 차단해도 룩북·선물 추천 등 사이트 기능은 모두 그대로 이용할 수 있습니다.</p>
  <p>오늘 기온 맞춤 코디 배너를 위해 서울 지역의 현재 기온만 무료 공개 날씨 API(Open-Meteo, <code>api.open-meteo.com</code>)에 요청하며, 이 요청에는 입력값·접속 기록 등 개인을 식별할 수 있는 정보가 담기지 않습니다. 날씨 요청이 실패하면 배너는 기본 겨울 안내로 대체됩니다.</p>
  <p>쿠키를 사용하지 않는 <strong>Cloudflare Web Analytics</strong>는 쿠키·브라우저 저장소·기기 지문을 사용하지 않으며, 페이지 조회 수·유입 경로·국가·브라우저·기기 유형 같은 집계 통계만 기록합니다. 측정 스크립트는 <code>static.cloudflareinsights.com</code>에서 불러와 <code>cloudflareinsights.com</code>으로 전송하며, 입력값은 포함되지 않습니다.</p>
  <p>푸터의 방문 카운터(오늘·누적)는 자체 Cloudflare Workers 방문 카운터가 사이트별 방문 횟수만 집계합니다. IP 주소·쿠키·기기 정보 등 개인을 식별하는 정보는 저장하지 않으며, 같은 브라우저 세션에서는 한 번만 방문으로 셉니다. 이 세션 구분 표시는 브라우저의 sessionStorage에만 남고 서버로 전송되지 않습니다.</p>

  <h2>5. 외부 링크</h2>
  <p>구매 버튼은 각 아이템의 AI 코디 이미지 기준 검색어로 쿠팡 비슷한 옷 찾기 검색 결과로 이동하는 외부 링크입니다. 링크를 누르면 쿠팡의 개인정보 처리방침과 이용약관이 적용됩니다.</p>

  <h2>6. 제휴(어필리에이트) 안내</h2>
  <p>요즘룩은 쿠팡 파트너스 활동의 일환으로, 쿠팡 검색 버튼과 상단 쿠팡 간편링크를 통해 구매가 이루어질 경우 이에 따른 일정액의 수수료를 제공받습니다. 쿠팡으로 이동하는 링크에는 쿠팡 파트너스 추적 파라미터(lptag=AF8094267 등)가 포함되며, 이동한 쿠팡 사이트의 쿠키·개인정보 처리에는 쿠팡의 개인정보 처리방침이 적용됩니다.</p>

  <h2>7. 보관 기간 및 파기</h2>
  <p>룩북 입력값은 서버에 보관하지 않으므로 별도의 파기 절차가 없습니다. 브라우저 로컬 저장소의 값은 이용자가 직접 삭제할 수 있습니다. Google Analytics 4의 분석 쿠키(<code>_ga</code>, <code>_ga_*</code>)와 이벤트 데이터는 최대 14개월 동안 보관된 뒤 자동으로 만료·삭제됩니다.</p>
  <p>비공개 문의게시판의 글과 답변은 운영자가 삭제할 때까지 보관됩니다. 작성자는 본인 글을 열람하는 화면에서 운영자 답변을 확인할 수 있으며, 삭제를 원하면 문의게시판에 <strong>삭제 요청</strong> 글(유형: 기타, 확인할 글번호 기재)을 남겨 주세요. 운영자가 확인 후 지체 없이 삭제합니다. IP 임시 기록은 최대 10분 뒤 자동으로 파기됩니다.</p>

  <h2>8. 아동의 개인정보</h2>
  <p>요즘룩은 만 14세 미만 아동을 대상으로 개인정보를 수집하지 않습니다.</p>

  <h2>9. 방침의 변경 및 문의</h2>
  <p>본 방침이 변경되면 이 페이지에 시행일과 함께 게시합니다. 개인정보 관련 문의는 이메일 대신 사이트의 <a href="/inquiry/">비공개 문의게시판</a>을 이용해 주세요.</p>
</div>'''

privacy_ld = ('{"@context":"https://schema.org","@type":"WebPage","name":"개인정보 처리방침 | 요즘룩 (YOZM LOOK)","url":"'
              + SITE + '/privacy/","inLanguage":"ko"}')

page("privacy",
     "개인정보 처리방침 | 요즘룩 (YOZM LOOK)",
     "요즘룩(YOZM LOOK)의 개인정보 처리방침. 룩북 입력값 서버 미전송, 비공개 문의게시판의 수집 항목(비밀번호 단방향 해시)·보관·파기, 브라우저 로컬 저장소, Google Analytics 4 통계 쿠키(14개월)와 상호작용 이벤트, 외부 상품 링크 및 제휴 안내.",
     privacy_body, privacy_ld)

# ─────────────────────────────────────────────────────────────
# 4. 이용약관
# ─────────────────────────────────────────────────────────────
terms_body = f'''<div class="wrap page-head">
  <p class="overline">TERMS OF SERVICE</p>
  <h1>이용약관 및 면책 안내</h1>
  <p>시행일: 2026년 12월 28일 · 요즘룩 (YOZM LOOK)</p>
</div>
<div class="wrap prose">
  <h2>1. 목적</h2>
  <p>본 약관은 요즘룩 (YOZM LOOK)(이하 “서비스”)이 제공하는 룩북·코디·사이즈 추천 정보와 관련하여 서비스와 이용자의 권리·의무를 정합니다.</p>

  <h2>2. 서비스 내용</h2>
  <p>서비스는 입력한 성별·연령·키·몸무게·선호 핏을 바탕으로 620컷 룩북의 추천 사이즈, AI 코디 이미지 기준 아이템 구성(기본 4종)과 비슷한 스타일 검색 링크를 무료로 제공합니다. 모든 계산은 이용자의 브라우저에서 이뤄집니다. 또한 비공개 문의게시판(/inquiry/)에서 제휴·협업, 사이즈·코디 문의, 오류 제보 등을 접수하고 답변합니다.</p>

  <h2>3. 추천 정보의 한계</h2>
  <ul>
    <li>룩북 사진은 스타일 참고용 AI 생성 이미지이며 실제 판매 상품과 색상·디테일이 다를 수 있습니다.</li>
    <li>사이즈·핏 정보는 일반 체형 기준 참고용 추정치이며 의학적·의료적 판단이 아닙니다.</li>
    <li>실제 제품의 실측은 브랜드·시즌·제품별로 차이가 있습니다. 주문 전 브랜드 상세페이지의 실측표를 확인해 주세요.</li>
    <li>요즘룩은 상품 가격을 표시하지 않으며, 실제 판매가·재고·배송 조건은 판매처 기준입니다.</li>
  </ul>

  <h2>4. 외부 링크 및 제휴 안내</h2>
  <ul>
    <li>구매 버튼은 각 아이템의 AI 코디 이미지 기준 검색어로 쿠팡 비슷한 옷 찾기 검색 결과에 연결됩니다.</li>
    <li>쿠팡 검색 버튼과 상단 쿠팡 간편링크는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다(파트너스 ID AF8094267). 서비스는 이 수수료로 운영됩니다.</li>
    <li>외부 사이트의 상품 정보·거래·개인정보 처리에 대해서는 서비스가 책임지지 않습니다.</li>
  </ul>

  <h2>5. 지식재산권</h2>
  <p>서비스에 표시되는 브랜드명·상표는 각 소유자의 자산이며, 서비스는 브랜드와 제휴·후원·보증 관계가 없는 독립 추천 가이드입니다. 서비스의 룩북 비주얼은 자체 제작한 스타일 참고용 AI 생성 이미지이며, 브랜드 공식 사진·로고를 사용하지 않습니다.</p>

  <h2>6. 이용자의 의무</h2>
  <p>이용자는 서비스의 정보를 상업적으로 무단 복제·배포하거나, 서비스 운영을 방해하는 행위를 해서는 안 됩니다. 문의게시판에 타인을 비방하거나 불법·유해한 내용, 광고·스팸을 게시해서는 안 되며, 운영자는 이러한 게시물을 사전 통지 없이 삭제할 수 있습니다. 타인의 문의글을 권한 없이 열람·수집하려는 시도는 금지됩니다.</p>

  <h2>7. 책임의 제한</h2>
  <p>서비스는 정보의 정확성을 위해 노력하지만, 추천 정보를 근거로 한 구매·사이즈 교환·반품 등 거래 결과에 대해 책임을 지지 않습니다. 최종 구매 결정은 이용자 본인의 판단으로 이루어집니다.</p>

  <h2>8. 약관의 변경</h2>
  <p>본 약관은 필요에 따라 개정될 수 있으며, 개정 시 이 페이지에 시행일과 함께 게시합니다.</p>
</div>'''

terms_ld = ('{"@context":"https://schema.org","@type":"WebPage","name":"이용약관 및 면책 안내 | 요즘룩 (YOZM LOOK)","url":"'
            + SITE + '/terms/","inLanguage":"ko"}')

page("terms",
     "이용약관 및 면책 안내 | 요즘룩 (YOZM LOOK)",
     "요즘룩(YOZM LOOK) 이용약관. 추천 정보의 한계, 외부 상품 링크·제휴 안내, 지식재산권, 책임의 제한을 정리했습니다.",
     terms_body, terms_ld)

# ─────────────────────────────────────────────────────────────
# 4-2. 비공개 문의게시판 (/inquiry/) — v4.5
# ─────────────────────────────────────────────────────────────
inquiry_body = '''<div class="wrap page-head">
  <p class="overline">PRIVATE INQUIRY</p>
  <h1>비공개 문의게시판</h1>
  <p>제휴·협업, 사이즈·코디 문의, 오류 제보를 <strong>비공개 글</strong>로 접수합니다. 작성한 문의는 <strong>글번호와 비밀번호</strong>를 아는 본인만 원문과 답변을 열람할 수 있습니다. 이메일 주소는 받지 않습니다.</p>
</div>
<div class="wrap inq-wrap">
  <div class="inq-grid">
    <section class="inq-card" aria-labelledby="inq-form-title">
      <h2 id="inq-form-title">문의 작성</h2>
      <form id="inq-form" class="inq-form" novalidate>
        <div class="inq-field">
          <label for="inq-type">유형</label>
          <select id="inq-type" name="type">
            <option value="partnership">제휴·협업</option>
            <option value="size">사이즈·코디 문의</option>
            <option value="bug">오류 제보</option>
            <option value="etc" selected>기타</option>
          </select>
        </div>
        <div class="inq-field">
          <label for="inq-nickname">닉네임 <em>선택 · 최대 20자</em></label>
          <input id="inq-nickname" name="nickname" type="text" maxlength="20" autocomplete="off" placeholder="익명">
        </div>
        <div class="inq-field">
          <label for="inq-title">제목</label>
          <input id="inq-title" name="title" type="text" maxlength="80" required placeholder="예) 제휴 문의드립니다">
        </div>
        <div class="inq-field">
          <label for="inq-body">내용 <em><span id="inq-body-count">0</span>/2000</em></label>
          <textarea id="inq-body" name="body" rows="8" maxlength="2000" required placeholder="문의 내용을 적어 주세요. (5자 이상)"></textarea>
        </div>
        <div class="inq-field">
          <label for="inq-password">비밀번호 <em>4~16자 · 본인 글 열람용</em></label>
          <input id="inq-password" name="password" type="password" minlength="4" maxlength="16" autocomplete="new-password" required placeholder="글 확인에 사용할 비밀번호">
        </div>
        <div class="inq-hp" aria-hidden="true">
          <label for="inq-website">홈페이지</label>
          <input id="inq-website" name="website" type="text" tabindex="-1" autocomplete="off">
        </div>
        <label class="inq-agree"><input id="inq-agree" name="agree" type="checkbox"><span>비공개 문의 접수와 답변을 위해 닉네임(선택)·제목·내용·비밀번호(복원할 수 없는 해시로 저장)를 서버에 저장하는 것에 동의합니다. <a href="/privacy/">개인정보 처리방침</a></span></label>
        <p class="inq-error" id="inq-form-error" role="alert" hidden></p>
        <button class="btn-primary inq-submit" id="inq-submit" type="submit">비공개 문의 접수</button>
      </form>
      <div class="inq-result" id="inq-created" role="status" hidden></div>
    </section>

    <aside class="inq-side">
      <section class="inq-card" aria-labelledby="inq-check-title">
        <h2 id="inq-check-title">내 문의 확인</h2>
        <form id="inq-check-form" class="inq-form" novalidate>
          <div class="inq-field">
            <label for="inq-check-no">글번호</label>
            <input id="inq-check-no" name="no" type="text" inputmode="numeric" autocomplete="off" placeholder="예) 12">
          </div>
          <div class="inq-field">
            <label for="inq-check-pw">비밀번호</label>
            <input id="inq-check-pw" name="password" type="password" autocomplete="off" placeholder="작성할 때 정한 비밀번호">
          </div>
          <p class="inq-error" id="inq-check-error" role="alert" hidden></p>
          <button class="btn-ghost inq-check-btn" id="inq-check-submit" type="submit">문의 열람</button>
        </form>
        <article class="inq-view" id="inq-view" aria-live="polite" hidden></article>
      </section>

      <section class="inq-card" aria-labelledby="inq-list-title">
        <div class="inq-list-head">
          <h2 id="inq-list-title">최근 문의</h2>
          <button class="inq-refresh" id="inq-refresh" type="button">새로고침</button>
        </div>
        <ul class="inq-list" id="inq-list"><li class="inq-empty">문의 목록을 불러오는 중…</li></ul>
        <p class="inq-note">모든 문의는 비공개로 접수됩니다. 목록에는 유형·날짜·답변 상태만 표시되며, 원문과 답변은 글번호와 비밀번호를 아는 본인만 열람할 수 있습니다.</p>
      </section>
    </aside>
  </div>
</div>'''

inquiry_ld = ('{"@context":"https://schema.org","@type":"WebPage","name":"비공개 문의게시판 | 요즘룩 (YOZM LOOK)","url":"' + SITE + '/inquiry/","inLanguage":"ko"}')

page("inquiry",
     "비공개 문의게시판 — 제휴·협업 · 사이즈·코디 문의 · 오류 제보 | 요즘룩 (YOZM LOOK)",
     "요즘룩(YOZM LOOK) 비공개 문의게시판. 글번호와 비밀번호로 본인만 원문과 답변을 확인하는 비공개 문의 접수. 이메일 주소는 받지 않습니다.",
     inquiry_body, inquiry_ld, extra_scripts='\n<script src="/assets/inquiry.js?v=28" defer></script>')

# ─────────────────────────────────────────────────────────────
# 4-3. 문의게시판 관리자 (/inquiry/admin/, noindex, 메뉴 비노출)
# ─────────────────────────────────────────────────────────────
inquiry_admin_body = '''<div class="wrap page-head">
  <p class="overline">ADMIN · NOINDEX</p>
  <h1>문의게시판 관리자</h1>
  <p>관리자 키를 입력하면 비공개 문의를 확인하고 답변을 등록할 수 있습니다. 이 페이지는 검색엔진에 노출되지 않으며 사이트 메뉴에 연결하지 않습니다.</p>
</div>
<div class="wrap inq-wrap">
  <p class="inq-error" id="inq-admin-msg" role="alert" hidden></p>
  <form id="inq-key-form" class="inq-key-form" novalidate>
    <label class="visually-hidden" for="inq-key">관리자 키</label>
    <input id="inq-key" type="password" autocomplete="off" placeholder="관리자 키 입력">
    <button type="submit">문의 불러오기</button>
  </form>
  <div class="inq-admin-bar">
    <span class="inq-meta" id="inq-admin-count">총 0건</span>
    <span class="inq-admin-actions">
      <button class="inq-refresh" id="inq-admin-refresh" type="button">새로고침</button>
      <button class="inq-refresh" id="inq-admin-logout" type="button">키 지우기</button>
    </span>
  </div>
  <div id="inq-admin-list"></div>
  <p class="inq-note">관리자 키는 이 탭을 닫으면 지워집니다(브라우저 탭 저장소에만 임시 보관).</p>
</div>'''

page("inquiry/admin",
     "문의게시판 관리자 | 요즘룩 (YOZM LOOK)",
     "요즘룩 문의게시판 관리자 페이지입니다.",
     inquiry_admin_body, noindex=True, extra_scripts='\n<script src="/assets/inquiryadmin.js?v=28" defer></script>')

# ─────────────────────────────────────────────────────────────
# 5. 404
# ─────────────────────────────────────────────────────────────
notfound_body = '''<div class="wrap not-found">
  <p class="code" aria-hidden="true">404</p>
  <h1>페이지를 찾을 수 없어요</h1>
  <p>주소가 바뀌었거나 삭제된 페이지입니다. 요즘룩 홈에서 실착 룩북과 내 사이즈를 바로 확인해 보세요.</p>
  <div class="cta-row">
    <a class="btn-primary" href="/">요즘룩 홈으로 <span aria-hidden="true">→</span></a>
    <a class="btn-ghost" href="/size-guide/">사이즈 가이드</a>
  </div>
</div>'''

page(None,
     "404 — 페이지를 찾을 수 없어요 | 요즘룩 (YOZM LOOK)",
     "요청하신 페이지를 찾을 수 없습니다. 요즘룩 홈에서 룩북·사이즈 추천을 확인하세요.",
     notfound_body, noindex=True)
