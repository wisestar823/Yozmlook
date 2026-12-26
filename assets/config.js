/* 요즘룩 (YOZM LOOK) — 사이트 단일 설정 (v3)
 * 도메인을 연결하면 SITE_URL 한 곳만 바꾸면 됩니다. (HTML의 canonical/OG·sitemap.xml·robots.txt도 함께 교체 — README 참고)
 */
window.YOZM_CONFIG = {
  SITE_URL: 'https://yozmlook.com',
  SITE_URL_CANDIDATE: 'https://yozmlook.pages.dev',
  BRAND_KO: '요즘룩',
  BRAND_EN: 'YOZM LOOK',
  BRAND_TAGLINE: '실착 룩북으로 보는 요즘 코디와 내 사이즈',

  /* ── v3 럭셔리 에디토리얼 룩북 카탈로그 ─────────────────────
   * /assets/catalog_v3.json : 룩 120컷 × 실제 상품 1,040행 (2026-12-26 Phase 5 · 추정가 · 3색 팔레트 · 스타일 노트)
   *   - meta.core_keys     : 아우터 · 상의 · 하의 · 신발 (항상 표시)
   *   - meta.optional_keys : 악세서리 · 안경/선글라스 · 가방 · 향수 · 벨트 (드로어 체크박스로 표시)
   *   - 모든 사진은 스타일 참고용 AI 생성 이미지이며 실제 판매 상품의 색상·디테일과 다를 수 있습니다.
   *   - 브랜드 로고·상표·실존 인물은 사용하지 않았습니다.
   * 시즌이 바뀌면 /assets/lookbook/ 에 사진을 추가하고 catalog_v3.json 의 looks 배열만 갱신하면 됩니다.
   */
  CATALOG_URL: '/assets/catalog_v3.json',
  LOOKBOOK_NOTICE: 'AI 스타일 참고 이미지 · 실제 판매 상품과 색상·디테일이 다를 수 있음',

  /* 상세 드로어 선택 아이템 (기본값: 모두 꺼짐 — 체크하면 행이 나타나고 예상 합계에 더해짐) */
  OPTIONAL_KEYS: ['accessory', 'sunglasses', 'bag', 'perfume', 'belt']
};
