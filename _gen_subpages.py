# -*- coding: utf-8 -*-
"""요즘룩 (YOZM LOOK) — 부가 페이지(정적 HTML) 생성 스크립트 (1회성 빌드 도구).
실제 배포 산출물은 같은 폴더의 size-guide/, about/, privacy/, terms/, 404.html 입니다."""
import io, os

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://yozmlook.pages.dev"

MARK = '<svg class="brand-mark" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="1" y="1" width="22" height="22" rx="3" fill="#1a1815"/><path d="M12 5.2a1.6 1.6 0 1 1 1.55 1.7L12 7v1.6L4.8 14c-.8.5-.5 1.8.5 1.8h13.4c1 0 1.3-1.3.5-1.8L12 8.6" fill="none" stroke="#e07a55" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'

THEME_BTN = '''<button class="theme-btn" id="theme-toggle" type="button" aria-label="다크 모드로 전환" aria-pressed="false">
      <svg class="ico-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.6v2.2M12 19.2v2.2M2.6 12h2.2M19.2 12h2.2M5.2 5.2l1.6 1.6M17.2 17.2l1.6 1.6M18.8 5.2l-1.6 1.6M6.8 17.2l-1.6 1.6"/></svg>
      <svg class="ico-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20.4 14.2A8.6 8.6 0 0 1 9.8 3.6a8.6 8.6 0 1 0 10.6 10.6Z"/></svg>
    </button>'''


def header(active):
    def cur(key):
        return ' aria-current="page"' if active == key else ''
    return f'''<a class="skip-link" href="#main">본문으로 건너뛰기</a>

<div class="edition-strip" role="note" aria-label="트렌드 업데이트">
  <span class="dot" aria-hidden="true"></span><span>2026 겨울 트렌드 업데이트 · 2026.12</span>
</div>

<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/" aria-label="요즘룩 홈">
      {MARK}
      <span class="brand-word">요즘룩</span>
      <span class="brand-latin">YOZM LOOK</span>
    </a>
    <nav class="site-nav" aria-label="주요 메뉴">
      <a href="/size-guide/"{cur("size-guide")}>사이즈 가이드</a>
      <a href="/about/"{cur("about")}>소개</a>
    </nav>
    {THEME_BTN}
  </div>
</header>'''


def footer():
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand" href="/" aria-label="요즘룩 홈">
          {MARK}
          <span class="brand-word">요즘룩</span>
          <span class="brand-latin">YOZM LOOK</span>
        </a>
        <p>요즘룩(YOZM LOOK)은 키·몸무게·성별·연령·스타일을 바탕으로 체형에 맞는 사이즈와 요즘 유행 브랜드 코디, 추천템(신발·시계·가방·액세서리·향수)을 제안하는 독립 추천 가이드입니다. 각 브랜드의 공식 앱이 아닙니다.</p>
      </div>
      <div class="footer-col">
        <h4>Explore</h4>
        <ul>
          <li><a href="/">코디·사이즈 추천</a></li>
          <li><a href="/size-guide/">사이즈 가이드</a></li>
          <li><a href="/about/">소개</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h4>Notice</h4>
        <p id="affiliate-notice-foot">현재 모든 구매 링크는 제휴 수수료가 없는 일반 검색 링크입니다. (쿠팡 · 무신사 · 29CM · 올리브영 · Mytheresa · YOOX)</p>
        <p>브랜드명·상표는 각 소유자의 자산이며, 브랜드 공식 사진은 사용하지 않고 자체 SVG 일러스트와 컬러 팔레트로 표현합니다.</p>
      </div>
    </div>
    <div class="footer-legal">
      <span>© 2026 요즘룩 (YOZM LOOK). All rights reserved.</span>
      <span><a href="/privacy/">개인정보 처리방침</a> · <a href="/terms/">이용약관</a></span>
    </div>
  </div>
</footer>

<div class="toast" id="toast" role="status" aria-live="polite"></div>'''


def page(slug, title, desc, body, jsonld="", noindex=False, active=""):
    path = os.path.join(ROOT, slug, "index.html") if slug else os.path.join(ROOT, "404.html")
    if slug:
        os.makedirs(os.path.dirname(path), exist_ok=True)
    canonical = f"{SITE}/{slug}/" if slug else ""
    robots = '\n<meta name="robots" content="noindex, follow">' if noindex else ""
    canon_tag = f'\n<link rel="canonical" href="{canonical}">' if canonical else ""
    ld = ""
    if jsonld:
        ld = f'\n<script type="application/ld+json">{jsonld}</script>'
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
<meta property="og:description" content="{desc}">{f'<meta property="og:url" content="{canonical}">' if canonical else ''}
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="theme-color" content="#191714">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
<script src="/assets/config.js" defer></script>
<script src="/assets/app.js" defer></script>{ld}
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
    out = []
    for code, label, chest, sh, ln, slv in data:
        out.append(f'<tr><td>{label} ({code})</td><td>{chest}cm</td><td>{sh}cm</td><td>{ln}cm</td><td>{slv}cm</td></tr>')
    return "\n".join(out)


INCH = [(24, 61), (26, 66), (28, 71), (30, 76), (32, 81), (34, 86), (36, 91), (38, 97), (40, 102), (42, 107)]
inch_rows = "\n".join(f'<tr><td>{i}인치</td><td>{c}cm</td></tr>' for i, c in INCH)

BRAND_FIT = [
    ("무신사 스탠다드", "기본~세미오버 실루엣", "정사이즈가 무난. 오버핏을 원하면 상의 한 사이즈 업"),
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
  <p class="overline">SIZE GUIDE · YOZM LOOK</p>
  <h1>브랜드별 실측·오버핏<br>사이즈 고르는 법</h1>
  <p>요즘룩이 추천 사이즈를 계산하는 기준과, 온라인으로 옷을 살 때 실패를 줄이는 실측 확인 요령을 정리했습니다. 아래 수치는 일반 체형 기준 참고용 추정치이며 브랜드·시즌·제품별 실측 차이가 있습니다.</p>
</div>
<div class="wrap prose">
  <h2>1. 한국 상의 호칭과 대표 실측</h2>
  <p>국내 온라인몰의 호칭(85·90·95·100…)은 가슴둘레 기준입니다. 아래 표의 가슴둘레는 착용 권장 가슴둘레, 어깨·총장·소매는 일반적인 제품 실측 추정값이에요.</p>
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
  <p class="note">같은 100(L)이라도 브랜드·품목에 따라 가슴 단면이 2~4cm씩 다릅니다. 반드시 상세페이지 실측표의 ‘가슴 단면 × 2’를 확인하세요.</p>

  <h2>2. 하의 인치 ↔ cm 변환</h2>
  <p>데님·치노·슬랙스는 인치 표기를 씁니다. 요즘룩의 하의 추천은 허리둘레 기준이며, 와이드 팬츠는 밑위와 총장도 함께 보는 것이 좋습니다.</p>
  <div class="table-wrap"><table class="data">
    <thead><tr><th>인치</th><th>허리둘레</th></tr></thead>
    <tbody>
{inch_rows}
    </tbody>
  </table></div>

  <h2>3. 브랜드별 핏 경향 (참고)</h2>
  <p>아래는 일반적으로 알려진 브랜드별 핏 경향입니다. 시즌·라인·제품에 따라 달라지므로 실제 구매 전에는 항상 상세 실측표를 우선하세요.</p>
  <div class="table-wrap"><table class="data">
    <thead><tr><th>브랜드</th><th>핏 경향</th><th>선택 팁</th></tr></thead>
    <tbody>
{brand_rows}
    </tbody>
  </table></div>

  <h2>4. 오버핏 사이즈 고르는 공식</h2>
  <ul>
    <li><strong>‘살짝 넉넉(세미오버)’</strong> — 기본 사이즈에서 상의·아우터 모두 한 사이즈 업.</li>
    <li><strong>‘오버핏’</strong> — 상의 두 사이즈 업, 아우터 한 사이즈 업. 아우터는 안에 니트·후드 레이어를 입을 여유를 포함한 기준입니다.</li>
    <li><strong>‘딱 맞게’</strong> — 상의는 한 사이즈 다운까지 고려하되, 신축성 없는 셔츠·재킷은 가슴 단면을 먼저 확인하세요.</li>
    <li><strong>어깨가 넓은 제품보다 구김이 적은 셋업·니트</strong>가 오버핏에서 자연스럽게 떨어집니다.</li>
  </ul>

  <h2>5. 실측표 읽는 법</h2>
  <ul>
    <li><strong>가슴 단면</strong> — 겨드랑이 아래 좌우 폭. ×2 하면 둘레입니다. 내 권장 가슴둘레보다 4~8cm 여유가 있으면 편한 핏이에요.</li>
    <li><strong>어깨너비</strong> — 등판 좌우 봉제선 사이. 내 어깨 추정값보다 ±2cm 안쪽이 깔끔합니다.</li>
    <li><strong>총장</strong> — 목 뒤 중앙~밑단. 상의는 골반을 살짝 덮는 길이(키 170cm 기준 약 68~72cm), 아우터는 그보다 4~8cm 긴 제품이 비율이 안정적입니다.</li>
    <li><strong>소매 길이</strong> — 어깨 봉제선~소매 끝. 키가 큰 편이면 소매가 짧게 나오는 제품은 피하세요.</li>
  </ul>

  <h2>6. 내 체형 추천 사이즈 바로 확인하기</h2>
  <p>키·몸무게·선호 핏을 입력하면 아우터·상의·하의·신발 추천 사이즈와 핏 팁을 한 번에 확인할 수 있습니다.</p>
  <div class="cta-row">
    <a class="btn-primary" href="/">코디·사이즈 추천받기 <span aria-hidden="true">→</span></a>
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
  <p class="overline">ABOUT · YOZM LOOK</p>
  <h1>요즘룩 (YOZM LOOK)</h1>
  <p>키와 몸무게로 내 사이즈를 찾고, 요즘 유행 브랜드 코디 3세트와 신발·가방·시계·액세서리·향수까지 한 번에 제안하는 에디토리얼 패션 가이드입니다.</p>
</div>
<div class="wrap prose">
  <h2>무엇을 해주나요</h2>
  <ul>
    <li><strong>내 체형 추천 사이즈</strong> — 아우터·상의·하의(인치·cm)·신발 사이즈와 어깨·총장·기장 보정 팁.</li>
    <li><strong>요즘 유행 브랜드 코디 3세트</strong> — 스타일 5종 × 계절 3종 × 3세트 = 45개 룩 템플릿에 아우터·상의·하의·신발 4피스와 포인트 액세서리 2개.</li>
    <li><strong>이 착장을 완성하는 추천템</strong> — 신발·시계·가방·액세서리(벨트·머플러·모자·주얼리)·향수까지 계절·성별·연령·스타일·예산에 맞춰 추천.</li>
    <li><strong>명품·하이엔드 한 끗 픽</strong> — 업그레이드 예산이나 특별한 날을 위한 하이엔드 아이템과 Mytheresa·YOOX·올리브영 일반 검색 링크.</li>
    <li><strong>결과 링크 공유</strong> — 내 입력값이 담긴 주소를 복사해 카톡·인스타·스레드로 바로 공유.</li>
  </ul>

  <h2>숫자로 보는 요즘룩</h2>
  <ul>
    <li>기본 조합 <strong>675가지</strong> — 성별 3 × 연령 5 × 스타일 5 × 계절 3 × 예산 3 (선호 핏 4종 포함 시 2,700가지).</li>
    <li>의류·신발 브랜드 <strong>26개</strong> + 액세서리 브랜드 <strong>26개</strong> + 향수 <strong>22종</strong> + 하이엔드 픽 <strong>13종</strong>.</li>
    <li>모든 계산은 브라우저에서 즉시 — 서버 왕복 없이 0.1초 안에 결과가 나옵니다.</li>
  </ul>

  <h2>지키는 원칙</h2>
  <ul>
    <li><strong>공식 사진·로고 미사용</strong> — 브랜드 공식 쇼핑몰 이미지를 크롤링하거나 쓰지 않습니다. 모든 비주얼은 자체 제작 SVG 실루엣과 컬러 팔레트입니다.</li>
    <li><strong>의료·외모 평가 표현 없음</strong> — BMI·비만 판정 같은 표현 없이, 중립적인 핏 안내(슬림 핏 · 레귤러 · 세미오버 · 오버핏)만 사용합니다.</li>
    <li><strong>서버 저장 없음</strong> — 입력값은 서버로 전송되지 않고 브라우저 로컬 저장소에만 선택적으로 남습니다. 외부 분석·광고 스크립트는 0건입니다.</li>
    <li><strong>정직한 링크 안내</strong> — 현재 모든 구매 버튼은 제휴 수수료가 없는 일반 검색 링크이며, 제휴 승인 시에만 제휴 링크로 교체하고 대가성 문구를 표시합니다.</li>
    <li><strong>가격은 추정치</strong> — 표시 가격은 브랜드·시즌·세일에 따라 달라지는 일반 판매가 기준 추정 범위입니다. 실제 가격·재고는 판매처에서 확인하세요.</li>
  </ul>

  <h2>트렌드 업데이트</h2>
  <p>현재 에디션은 <strong>2026 겨울 트렌드 업데이트 · 2026.12</strong>입니다. 트렌드 배지·시즌 키워드·시즌 추천 신발·향수·하이엔드 픽은 <code>data/trends.json</code> 한 파일로 분리되어 있어, 주간·월간 업데이트 때 이 파일만 교체하면 전체 사이트가 자동 갱신됩니다.</p>
  <p>계절 탭은 현재 날짜의 계절을 자동으로 감지해 기본 선택되며, 필요할 때 다른 계절을 미리 볼 수 있습니다.</p>

  <h2>자주 받는 질문</h2>
  <ul>
    <li><strong>브랜드 공식 앱인가요?</strong> 아닙니다. 요즘룩은 독립 추천 가이드이며 브랜드명·상표는 각 소유자의 자산입니다.</li>
    <li><strong>사이즈가 정확한가요?</strong> 일반 체형 기준 참고용 추정치입니다. 브랜드 상세페이지 실측표가 항상 우선입니다.</li>
    <li><strong>입력한 정보가 저장되나요?</strong> 서버에는 저장되지 않으며, 브라우저 로컬 저장소에만 남습니다.</li>
  </ul>
  <div class="cta-row">
    <a class="btn-primary" href="/">코디·사이즈 추천받기 <span aria-hidden="true">→</span></a>
    <a class="btn-ghost" href="/size-guide/">사이즈 가이드</a>
  </div>
</div>'''

about_ld = ('{"@context":"https://schema.org","@graph":['
            f'{{"@type":"AboutPage","name":"요즘룩 (YOZM LOOK) 소개","url":"{SITE}/about/","inLanguage":"ko"}},'
            f'{{"@type":"Organization","name":"요즘룩 (YOZM LOOK)","alternateName":"YOZM LOOK","url":"{SITE}/"}},'
            f'{{"@type":"BreadcrumbList","itemListElement":[{{"@type":"ListItem","position":1,"name":"요즘룩","item":"{SITE}/"}},{{"@type":"ListItem","position":2,"name":"소개","item":"{SITE}/about/"}}]}}]}}')

page("about",
     "요즘룩 (YOZM LOOK) 소개 — 키·몸무게로 찾는 요즘 코디와 사이즈",
     "요즘룩(YOZM LOOK)은 키·몸무게로 내 사이즈를 찾고 요즘 유행 브랜드 코디와 추천템을 제안하는 에디토리얼 패션 가이드입니다. 사진 미사용·서버 저장 없음·정직한 링크 안내 원칙을 지킵니다.",
     about_body, about_ld, active="about")

# ─────────────────────────────────────────────────────────────
# 3. 개인정보 처리방침
# ─────────────────────────────────────────────────────────────
privacy_body = f'''<div class="wrap page-head">
  <p class="overline">PRIVACY POLICY</p>
  <h1>개인정보 처리방침</h1>
  <p>시행일: 2026년 12월 25일 · 요즘룩 (YOZM LOOK)</p>
</div>
<div class="wrap prose">
  <h2>1. 수집하는 개인정보</h2>
  <p>요즘룩 (YOZM LOOK)은 회원가입·로그인 기능이 없으며, 키·몸무게·성별·연령 등 입력값을 서버로 수집하거나 전송하지 않습니다. 모든 입력과 계산은 이용자의 브라우저 안에서만 이뤄집니다.</p>

  <h2>2. 브라우저 로컬 저장소(localStorage)</h2>
  <p>편의를 위해 아래 정보가 이용자 기기의 브라우저 로컬 저장소에만 저장될 수 있습니다. 서버로 전송되지 않으며, 브라우저의 사이트 데이터 삭제를 통해 언제든 지울 수 있습니다.</p>
  <ul>
    <li>최근 입력값(성별·연령·키·몸무게·선호 핏·스타일·계절·예산대)</li>
    <li>선택한 화면 테마(라이트/다크)</li>
  </ul>

  <h2>3. 쿠키·추적 도구</h2>
  <p>요즘룩은 쿠키를 사용하지 않으며, Google Analytics 등 외부 분석 도구, 광고 스크립트, 픽셀을 현재 일체 사용하지 않습니다.</p>

  <h2>4. 외부 링크</h2>
  <p>구매 버튼은 쿠팡·무신사·29CM·올리브영·Mytheresa·YOOX의 일반 검색 페이지로 이동하는 외부 링크입니다. 링크를 누르면 해당 사이트의 개인정보 처리방침과 이용약관이 적용됩니다.</p>

  <h2>5. 제휴(어필리에이트) 안내</h2>
  <p>현재 요즘룩의 모든 구매 링크에는 제휴 코드·태그가 없으며 제휴 수수료가 발생하지 않습니다. 향후 제휴 프로그램 승인을 받게 되면 제휴 링크로 교체하고, 해당 버튼에 대가성 문구를 표시하며 본 방침을 개정합니다.</p>

  <h2>6. 보관 기간 및 파기</h2>
  <p>서버에 보관하는 개인정보가 없으므로 별도의 파기 절차가 없습니다. 브라우저 로컬 저장소의 값은 이용자가 직접 삭제할 수 있습니다.</p>

  <h2>7. 아동의 개인정보</h2>
  <p>요즘룩은 만 14세 미만 아동을 대상으로 개인정보를 수집하지 않습니다.</p>

  <h2>8. 방침의 변경 및 문의</h2>
  <p>본 방침이 변경되면 이 페이지에 시행일과 함께 게시합니다. 문의는 사이트 운영자에게 전달해 주세요.</p>
</div>'''

privacy_ld = ('{"@context":"https://schema.org","@type":"WebPage","name":"개인정보 처리방침 | 요즘룩 (YOZM LOOK)","url":"'
              + SITE + '/privacy/","inLanguage":"ko"}')

page("privacy",
     "개인정보 처리방침 | 요즘룩 (YOZM LOOK)",
     "요즘룩(YOZM LOOK)의 개인정보 처리방침. 서버 수집 없음, 브라우저 로컬 저장소만 사용, 쿠키·분석·광고 도구 없음, 외부 링크 및 제휴 안내.",
     privacy_body, privacy_ld)

# ─────────────────────────────────────────────────────────────
# 4. 이용약관
# ─────────────────────────────────────────────────────────────
terms_body = f'''<div class="wrap page-head">
  <p class="overline">TERMS OF SERVICE</p>
  <h1>이용약관 및 면책 안내</h1>
  <p>시행일: 2026년 12월 25일 · 요즘룩 (YOZM LOOK)</p>
</div>
<div class="wrap prose">
  <h2>1. 목적</h2>
  <p>본 약관은 요즘룩 (YOZM LOOK)(이하 “서비스”)이 제공하는 코디·사이즈 추천 정보와 관련하여 서비스와 이용자의 권리·의무를 정합니다.</p>

  <h2>2. 서비스 내용</h2>
  <p>서비스는 입력한 성별·연령·키·몸무게·선호 핏·스타일·계절·예산대를 바탕으로 추천 사이즈, 코디 3세트, 추천템(신발·시계·가방·액세서리·향수), 하이엔드 픽을 무료로 제공합니다. 모든 계산은 이용자의 브라우저에서 이뤄집니다.</p>

  <h2>3. 추천 정보의 한계</h2>
  <ul>
    <li>사이즈·핏 정보는 일반 체형 기준 참고용 추정치이며 의학적·의료적 판단이 아닙니다.</li>
    <li>실제 제품의 실측은 브랜드·시즌·제품별로 차이가 있습니다. 주문 전 브랜드 상세페이지의 실측표를 확인해 주세요.</li>
    <li>가격은 일반 판매가 기준 추정 범위이며 실제 판매가·재고·배송 조건은 판매처 기준입니다.</li>
  </ul>

  <h2>4. 외부 링크 및 제휴 안내</h2>
  <ul>
    <li>구매 버튼은 쿠팡·무신사·29CM·올리브영·Mytheresa·YOOX의 일반 검색 링크로 연결됩니다.</li>
    <li>현재 모든 링크에는 제휴 코드·태그가 없으며, 서비스는 이로부터 수수료를 받지 않습니다.</li>
    <li>향후 제휴 프로그램 승인을 받을 경우, 해당 링크는 제휴 링크로 교체되고 버튼 또는 배너에 “제휴 활동의 일환으로 일정액의 수수료를 제공받을 수 있습니다”와 같은 대가성 문구를 표시합니다.</li>
    <li>외부 사이트의 상품 정보·거래·개인정보 처리에 대해서는 서비스가 책임지지 않습니다.</li>
  </ul>

  <h2>5. 지식재산권</h2>
  <p>서비스에 표시되는 브랜드명·상표는 각 소유자의 자산이며, 서비스는 브랜드와 제휴·후원·보증 관계가 없는 독립 추천 가이드입니다. 서비스의 모든 비주얼은 자체 제작한 SVG 일러스트와 컬러 팔레트이며, 브랜드 공식 사진·로고를 사용하지 않습니다.</p>

  <h2>6. 이용자의 의무</h2>
  <p>이용자는 서비스의 정보를 상업적으로 무단 복제·배포하거나, 서비스 운영을 방해하는 행위를 해서는 안 됩니다.</p>

  <h2>7. 책임의 제한</h2>
  <p>서비스는 정보의 정확성을 위해 노력하지만, 추천 정보를 근거로 한 구매·사이즈 교환·반품 등 거래 결과에 대해 책임을 지지 않습니다. 최종 구매 결정은 이용자 본인의 판단으로 이루어집니다.</p>

  <h2>8. 약관의 변경</h2>
  <p>본 약관은 필요에 따라 개정될 수 있으며, 개정 시 이 페이지에 시행일과 함께 게시합니다.</p>
</div>'''

terms_ld = ('{"@context":"https://schema.org","@type":"WebPage","name":"이용약관 및 면책 안내 | 요즘룩 (YOZM LOOK)","url":"'
            + SITE + '/terms/","inLanguage":"ko"}')

page("terms",
     "이용약관 및 면책 안내 | 요즘룩 (YOZM LOOK)",
     "요즘룩(YOZM LOOK) 이용약관. 추천 정보의 한계, 외부 링크·제휴 안내, 지식재산권, 책임의 제한을 정리했습니다.",
     terms_body, terms_ld)

# ─────────────────────────────────────────────────────────────
# 5. 404
# ─────────────────────────────────────────────────────────────
notfound_body = '''<div class="wrap not-found">
  <p class="code" aria-hidden="true">404</p>
  <h1>페이지를 찾을 수 없어요</h1>
  <p>주소가 바뀌었거나 삭제된 페이지입니다. 요즘룩 홈에서 코디와 사이즈 추천을 바로 받아 보세요.</p>
  <div class="cta-row">
    <a class="btn-primary" href="/">요즘룩 홈으로 <span aria-hidden="true">→</span></a>
    <a class="btn-ghost" href="/size-guide/">사이즈 가이드</a>
  </div>
</div>'''

page(None,
     "404 — 페이지를 찾을 수 없어요 | 요즘룩 (YOZM LOOK)",
     "요청하신 페이지를 찾을 수 없습니다. 요즘룩 홈에서 코디·사이즈 추천을 확인하세요.",
     notfound_body, noindex=True)
