/* 요즘룩 — 정적 데이터 (브랜드·코디 룩·액세서리·사이즈 표)
 * 외부 요청 없음. 모든 가격대는 "일반적인 온라인 판매가 범위"를 참고용으로 추정한 값입니다.
 */
(function (global) {
  'use strict';

  const GENDERS = {
    m: { name: '남성' },
    f: { name: '여성' },
    u: { name: '유니섹스' }
  };

  const AGES = {
    10: { name: '10대' },
    20: { name: '20대' },
    30: { name: '30대' },
    40: { name: '40대' },
    50: { name: '50대+' }
  };

  const STYLES = {
    daily: { name: '꾸안꾸 데일리', short: '데일리' },
    minimal: { name: '미니멀', short: '미니멀' },
    street: { name: '스트릿', short: '스트릿' },
    business: { name: '비즈니스 캐주얼', short: '비즈니스' },
    outdoor: { name: '아웃도어·고프코어', short: '아웃도어' }
  };

  /* 스타일이 정확히 맞지 않을 때 인접 스타일로 완화 */
  const STYLE_ADJ = {
    daily: ['minimal', 'street', 'outdoor', 'business'],
    minimal: ['daily', 'business'],
    street: ['daily', 'outdoor'],
    business: ['minimal', 'daily'],
    outdoor: ['daily', 'street']
  };

  const SEASONS = {
    fw: { name: '봄/가을' },
    summer: { name: '여름' },
    winter: { name: '겨울' }
  };

  const BUDGETS = {
    value: { name: '가성비', range: '~15만원', tier: 'value' },
    basic: { name: '기본', range: '15~30만원', tier: 'basic' },
    upgrade: { name: '업그레이드', range: '30만원+', tier: 'premium' }
  };

  const TIER_ADJ = {
    value: ['basic'],
    basic: ['value', 'premium'],
    premium: ['basic']
  };

  const FITS = {
    fitted: { name: '딱 맞게', badge: '슬림 핏', top: -1, outer: 0 },
    regular: { name: '기본', badge: '레귤러', top: 0, outer: 0 },
    relaxed: { name: '살짝 넉넉', badge: '세미오버', top: 1, outer: 1 },
    over: { name: '오버핏', badge: '오버핏', top: 2, outer: 1 }
  };

  const SLOTS = ['outer', 'top', 'bottom', 'shoes'];
  const SLOT_NAMES = { outer: '아우터', top: '상의', bottom: '하의', shoes: '신발', acc: '포인트 아이템' };

  /* 컬러 팔레트 (자체 SVG 실루엣 색상) */
  const COLORS = {
    black: { hex: '#171614', name: '블랙' },
    charcoal: { hex: '#2a2824', name: '차콜' },
    grey: { hex: '#76777a', name: '그레이' },
    lightgrey: { hex: '#b9b7b0', name: '라이트 그레이' },
    ivory: { hex: '#e6dfcd', name: '아이보리' },
    cream: { hex: '#f1eadb', name: '크림' },
    white: { hex: '#f7f5ef', name: '화이트' },
    oatmeal: { hex: '#cdbfa6', name: '오트밀' },
    beige: { hex: '#d8c8ad', name: '베이지' },
    camel: { hex: '#b5895a', name: '카멜' },
    brown: { hex: '#6b4a34', name: '브라운' },
    taupe: { hex: '#7a6f63', name: '토프' },
    stone: { hex: '#8d8880', name: '스톤' },
    olive: { hex: '#5b6046', name: '올리브' },
    sage: { hex: '#a6ad98', name: '세이지' },
    navy: { hex: '#263247', name: '네이비' },
    denim: { hex: '#4a6383', name: '데님 블루' },
    lightdenim: { hex: '#8fa6bd', name: '라이트 데님' },
    sky: { hex: '#a9c0d4', name: '스카이 블루' },
    terracotta: { hex: '#b95a3c', name: '테라코타' },
    burgundy: { hex: '#5d2a2f', name: '버건디' },
    forest: { hex: '#364c3f', name: '포레스트' },
    silver: { hex: '#b8bcc0', name: '실버' },
    gold: { hex: '#c9a24a', name: '골드' }
  };

  /* ─────────────────────────────────────────────
   * 브랜드 카탈로그 (의류·신발)
   * price: 슬롯별 일반 판매가 범위(원). tiers: 어울리는 예산대.
   * ───────────────────────────────────────────── */
  const ALL_AGES = [10, 20, 30, 40, 50];
  const G_ALL = ['m', 'f', 'u'];

  const BRANDS = [
    { id: 'musinsa', name: '무신사 스탠다드', gender: G_ALL, ages: ALL_AGES, slots: ['outer', 'top', 'bottom'],
      styles: ['daily', 'minimal', 'street', 'business'], tiers: ['value', 'basic'],
      price: { outer: [49000, 89000], top: [19000, 39000], bottom: [29000, 49000] } },
    { id: 'uniqlo', name: '유니클로', gender: G_ALL, ages: ALL_AGES, slots: ['outer', 'top', 'bottom'],
      styles: ['daily', 'minimal', 'business'], tiers: ['value', 'basic'],
      price: { outer: [49000, 99000], top: [19000, 39000], bottom: [29000, 49000] } },
    { id: 'zara', name: '자라', gender: G_ALL, ages: [20, 30, 40, 50], slots: ['outer', 'top', 'bottom'],
      styles: ['daily', 'minimal', 'street', 'business'], tiers: ['basic', 'premium'],
      price: { outer: [79000, 129000], top: [29000, 49000], bottom: [39000, 69000] } },
    { id: 'cos', name: '코스', gender: G_ALL, ages: [20, 30, 40, 50], slots: ['outer', 'top', 'bottom'],
      styles: ['minimal', 'business'], tiers: ['premium'],
      price: { outer: [179000, 299000], top: [79000, 139000], bottom: [99000, 159000] } },
    { id: 'eightseconds', name: '에잇세컨즈', gender: G_ALL, ages: [10, 20, 30], slots: ['outer', 'top', 'bottom'],
      styles: ['daily', 'street', 'minimal'], tiers: ['value'],
      price: { outer: [39000, 69000], top: [15000, 25000], bottom: [25000, 35000] } },
    { id: 'spao', name: '스파오', gender: G_ALL, ages: [10, 20, 30, 40], slots: ['outer', 'top', 'bottom'],
      styles: ['daily', 'street', 'outdoor', 'minimal'], tiers: ['value'],
      price: { outer: [39000, 69000], top: [15000, 25000], bottom: [25000, 35000] } },
    { id: 'giordano', name: '지오다노', gender: ['m', 'u'], ages: [20, 30, 40, 50], slots: ['outer', 'top', 'bottom'],
      styles: ['daily', 'business', 'minimal'], tiers: ['value', 'basic'],
      price: { outer: [49000, 89000], top: [19000, 29000], bottom: [29000, 49000] } },
    { id: '8seconds', name: '8SECONDS', gender: ['f'], ages: [10, 20, 30], slots: ['outer', 'top', 'bottom'],
      styles: ['daily', 'street', 'minimal'], tiers: ['value'],
      price: { outer: [39000, 69000], top: [15000, 25000], bottom: [25000, 35000] } },
    { id: 'topten', name: '탑텐', gender: G_ALL, ages: ALL_AGES, slots: ['outer', 'top', 'bottom'],
      styles: ['daily', 'minimal', 'street', 'outdoor'], tiers: ['value'],
      price: { outer: [39000, 69000], top: [15000, 25000], bottom: [25000, 39000] } },
    { id: 'mixxo', name: '미쏘', gender: ['f'], ages: [20, 30, 40], slots: ['outer', 'top', 'bottom'],
      styles: ['daily', 'business', 'minimal'], tiers: ['value'],
      price: { outer: [49000, 79000], top: [19000, 29000], bottom: [29000, 39000] } },
    { id: 'newbalance', name: '뉴발란스', gender: G_ALL, ages: ALL_AGES, slots: ['shoes'],
      styles: ['daily', 'street', 'minimal', 'business', 'outdoor'], tiers: ['basic', 'premium'],
      price: { shoes: [89000, 149000] } },
    { id: 'asics', name: '아식스', gender: G_ALL, ages: ALL_AGES, slots: ['shoes'],
      styles: ['street', 'daily', 'outdoor', 'business'], tiers: ['basic'],
      price: { shoes: [79000, 129000] } },
    { id: 'salomon', name: '살로몬', gender: G_ALL, ages: [20, 30, 40], slots: ['shoes'],
      styles: ['outdoor', 'street'], tiers: ['premium'],
      price: { shoes: [159000, 239000] } },
    { id: 'nike', name: '나이키', gender: G_ALL, ages: ALL_AGES, slots: ['shoes'],
      styles: ['street', 'daily', 'outdoor'], tiers: ['basic'],
      price: { shoes: [79000, 129000] } },
    { id: 'northface', name: '노스페이스', gender: G_ALL, ages: ALL_AGES, slots: ['outer', 'top', 'shoes'],
      styles: ['outdoor', 'daily'], tiers: ['premium'],
      price: { outer: [199000, 349000], top: [89000, 139000], shoes: [119000, 189000] } },
    { id: 'matinkim', name: '마뗑킴', gender: ['f'], ages: [20, 30], slots: ['outer', 'top', 'bottom'],
      styles: ['minimal', 'street', 'daily'], tiers: ['premium'],
      price: { outer: [149000, 249000], top: [59000, 99000], bottom: [79000, 129000] } },
    { id: 'marithe', name: '마리떼', gender: G_ALL, ages: [10, 20, 30], slots: ['outer', 'top', 'bottom'],
      styles: ['street', 'daily'], tiers: ['premium'],
      price: { outer: [129000, 199000], top: [59000, 89000], bottom: [79000, 119000] } },
    { id: 'thisisneverthat', name: '디스이즈네버댓', gender: G_ALL, ages: [10, 20, 30, 40], slots: ['outer', 'top', 'bottom'],
      styles: ['street', 'daily'], tiers: ['premium'],
      price: { outer: [129000, 199000], top: [49000, 89000], bottom: [79000, 119000] } },
    { id: 'setter', name: '세터', gender: ['f'], ages: [20, 30, 40], slots: ['outer', 'top', 'bottom'],
      styles: ['minimal', 'street'], tiers: ['premium'],
      price: { outer: [149000, 229000], top: [59000, 99000], bottom: [79000, 129000] } },
    { id: 'dunst', name: '던스트', gender: G_ALL, ages: [20, 30, 40], slots: ['outer', 'top', 'bottom'],
      styles: ['minimal', 'daily', 'business', 'street'], tiers: ['premium'],
      price: { outer: [149000, 239000], top: [59000, 99000], bottom: [89000, 139000] } },
    { id: 'polo', name: '폴로 랄프로렌', gender: G_ALL, ages: [30, 40, 50], slots: ['outer', 'top', 'bottom'],
      styles: ['business', 'minimal', 'daily'], tiers: ['premium'],
      price: { outer: [199000, 349000], top: [79000, 139000], bottom: [99000, 169000] } },
    { id: 'converse', name: '컨버스', gender: G_ALL, ages: ALL_AGES, slots: ['shoes'],
      styles: ['daily', 'street'], tiers: ['value'],
      price: { shoes: [49000, 79000] } },
    { id: 'vans', name: '반스', gender: G_ALL, ages: ALL_AGES, slots: ['shoes'],
      styles: ['daily', 'street'], tiers: ['value'],
      price: { shoes: [49000, 79000] } },
    { id: 'adidas', name: '아디다스', gender: G_ALL, ages: ALL_AGES, slots: ['shoes', 'outer', 'top'],
      styles: ['street', 'daily', 'outdoor'], tiers: ['basic'],
      price: { shoes: [79000, 119000], outer: [89000, 149000], top: [39000, 69000] } },
    { id: 'k2', name: 'K2', gender: G_ALL, ages: ALL_AGES, slots: ['outer', 'top', 'shoes'],
      styles: ['outdoor', 'daily'], tiers: ['basic'],
      price: { outer: [89000, 149000], top: [49000, 79000], shoes: [79000, 119000] } },
    { id: 'discovery', name: '디스커버리 익스페디션', gender: G_ALL, ages: [30, 40, 50], slots: ['outer', 'top', 'shoes'],
      styles: ['outdoor', 'daily'], tiers: ['premium'],
      price: { outer: [199000, 299000], top: [89000, 129000], shoes: [109000, 159000] } }
  ];

  /* ─────────────────────────────────────────────
   * 액세서리 브랜드 (시계·가방·모자·벨트·목걸이·머플러)
   * types: 액세서리 종류, price: 종류별 가격 범위(원)
   * ───────────────────────────────────────────── */
  const ACCESSORY_BRANDS = [
    { id: 'newera', name: '뉴에라', gender: G_ALL, ages: ALL_AGES, types: ['hat'],
      styles: ['daily', 'street', 'outdoor'], tiers: ['value', 'basic'], price: { hat: [29000, 49000] } },
    { id: 'mlb', name: 'MLB', gender: G_ALL, ages: [10, 20, 30, 40], types: ['hat'],
      styles: ['daily', 'street'], tiers: ['basic'], price: { hat: [39000, 69000] } },
    { id: 'casio', name: '카시오', gender: G_ALL, ages: ALL_AGES, types: ['watch'],
      styles: ['daily', 'minimal', 'street', 'business', 'outdoor'], tiers: ['value', 'basic'], price: { watch: [29000, 79000] } },
    { id: 'danielwellington', name: '다니엘 웰링턴', gender: G_ALL, ages: [20, 30, 40], types: ['watch'],
      styles: ['minimal', 'business', 'daily'], tiers: ['basic', 'premium'], price: { watch: [139000, 239000] } },
    { id: 'tissot', name: '티소', gender: G_ALL, ages: [30, 40, 50], types: ['watch'],
      styles: ['business', 'minimal'], tiers: ['premium'], price: { watch: [249000, 420000] } },
    { id: 'stonehenge', name: '스톤헨지', gender: G_ALL, ages: [20, 30, 40, 50], types: ['necklace', 'watch'],
      styles: ['minimal', 'business', 'daily'], tiers: ['basic'], price: { necklace: [39000, 99000], watch: [89000, 149000] } },
    { id: 'lloyd', name: '로이드', gender: ['f'], ages: [10, 20, 30, 40], types: ['necklace', 'watch'],
      styles: ['daily', 'street', 'minimal', 'business'], tiers: ['value'], price: { necklace: [19000, 49000], watch: [49000, 89000] } },
    { id: 'amus', name: '무신사 스탠다드', gender: G_ALL, ages: ALL_AGES, types: ['bag', 'belt', 'hat', 'scarf'],
      styles: ['daily', 'minimal', 'street', 'business'], tiers: ['value', 'basic'],
      price: { bag: [29000, 59000], belt: [19000, 29000], hat: [19000, 29000], scarf: [19000, 29000] } },
    { id: 'auniqlo', name: '유니클로', gender: G_ALL, ages: ALL_AGES, types: ['scarf'],
      styles: ['daily', 'minimal', 'business'], tiers: ['value', 'basic'], price: { scarf: [19000, 29000] } },
    { id: 'acos', name: '코스', gender: G_ALL, ages: [20, 30, 40, 50], types: ['bag', 'belt', 'scarf'],
      styles: ['minimal', 'business'], tiers: ['premium'],
      price: { bag: [129000, 199000], belt: [69000, 99000], scarf: [59000, 89000] } },
    { id: 'amatikim', name: '마뗑킴', gender: ['f'], ages: [20, 30], types: ['bag', 'necklace'],
      styles: ['minimal', 'street', 'daily'], tiers: ['premium'], price: { bag: [99000, 159000], necklace: [49000, 79000] } },
    { id: 'amarithe', name: '마리떼', gender: G_ALL, ages: [10, 20, 30], types: ['bag', 'hat', 'necklace'],
      styles: ['street', 'daily'], tiers: ['premium'],
      price: { bag: [89000, 139000], hat: [39000, 59000], necklace: [39000, 69000] } },
    { id: 'athis', name: '디스이즈네버댓', gender: G_ALL, ages: [10, 20, 30, 40], types: ['hat', 'necklace'],
      styles: ['street', 'daily'], tiers: ['premium'], price: { hat: [39000, 59000], necklace: [39000, 69000] } },
    { id: 'adunst', name: '던스트', gender: G_ALL, ages: [20, 30, 40], types: ['bag', 'hat', 'belt'],
      styles: ['minimal', 'daily', 'business', 'street'], tiers: ['premium'],
      price: { bag: [119000, 179000], hat: [49000, 69000], belt: [49000, 79000] } },
    { id: 'asetter', name: '세터', gender: ['f'], ages: [20, 30, 40], types: ['bag', 'necklace'],
      styles: ['minimal', 'street'], tiers: ['premium'], price: { bag: [119000, 169000], necklace: [49000, 79000] } },
    { id: 'apolo', name: '폴로 랄프로렌', gender: G_ALL, ages: [30, 40, 50], types: ['hat', 'belt'],
      styles: ['business', 'minimal', 'daily'], tiers: ['premium'], price: { hat: [59000, 89000], belt: [69000, 99000] } },
    { id: 'aadidas', name: '아디다스', gender: G_ALL, ages: ALL_AGES, types: ['bag', 'hat'],
      styles: ['street', 'daily', 'outdoor'], tiers: ['basic'], price: { bag: [39000, 69000], hat: [29000, 39000] } },
    { id: 'anike', name: '나이키', gender: G_ALL, ages: ALL_AGES, types: ['bag', 'hat'],
      styles: ['street', 'daily', 'outdoor'], tiers: ['basic'], price: { bag: [39000, 69000], hat: [29000, 39000] } },
    { id: 'atnf', name: '노스페이스', gender: G_ALL, ages: ALL_AGES, types: ['bag', 'hat', 'scarf'],
      styles: ['outdoor', 'daily'], tiers: ['premium'],
      price: { bag: [89000, 139000], hat: [49000, 69000], scarf: [59000, 79000] } },
    { id: 'asalomon', name: '살로몬', gender: G_ALL, ages: [20, 30, 40], types: ['bag'],
      styles: ['outdoor', 'street'], tiers: ['premium'], price: { bag: [79000, 139000] } },
    { id: 'anb', name: '뉴발란스', gender: G_ALL, ages: ALL_AGES, types: ['bag', 'hat'],
      styles: ['daily', 'street', 'minimal', 'business', 'outdoor'], tiers: ['basic', 'premium'],
      price: { bag: [49000, 89000], hat: [29000, 49000] } },
    { id: 'aconverse', name: '컨버스', gender: G_ALL, ages: [10, 20, 30, 40], types: ['bag', 'hat'],
      styles: ['daily', 'street'], tiers: ['value', 'basic'], price: { bag: [39000, 69000], hat: [29000, 39000] } },
    { id: 'aeight', name: '에잇세컨즈', gender: G_ALL, ages: [10, 20, 30], types: ['bag', 'belt'],
      styles: ['daily', 'street', 'minimal'], tiers: ['value'], price: { bag: [29000, 49000], belt: [19000, 29000] } },
    { id: 'aspao', name: '스파오', gender: G_ALL, ages: [10, 20, 30, 40], types: ['bag', 'belt', 'hat', 'scarf'],
      styles: ['daily', 'street', 'outdoor'], tiers: ['value'],
      price: { bag: [29000, 49000], belt: [19000, 29000], hat: [19000, 29000], scarf: [19000, 29000] } },
    { id: 'agiordano', name: '지오다노', gender: ['m', 'u'], ages: [20, 30, 40, 50], types: ['belt', 'hat', 'scarf'],
      styles: ['daily', 'business', 'minimal'], tiers: ['value', 'basic'],
      price: { belt: [19000, 29000], hat: [19000, 29000], scarf: [19000, 29000] } },
    { id: 'atopten', name: '탑텐', gender: G_ALL, ages: ALL_AGES, types: ['scarf', 'hat', 'belt'],
      styles: ['daily', 'street', 'outdoor', 'minimal'], tiers: ['value'],
      price: { scarf: [19000, 29000], hat: [19000, 29000], belt: [19000, 29000] } }
  ];

  /* ─────────────────────────────────────────────
   * 코디 룩 템플릿: 스타일 5 × 계절 3 × 룩 3세트 = 45개
   * P(표시명, 실루엣, 컬러키, 가격계수, 검색어)
   * A(종류, 표시명, 실루엣, 검색어, 가격계수)
   * ───────────────────────────────────────────── */
  function P(label, shape, color, f, query) {
    return { label: label, shape: shape, color: color, f: f, query: query, image_url: null };
  }
  function A(type, label, shape, query, f) {
    return { type: type, label: label, shape: shape, query: query, f: f || 1, image_url: null };
  }

  const LOOKS = {
    minimal: {
      winter: [
        { title: '모노 크롬 레이어', mood: '무채색만 쌓아 올린 차분한 겨울 미니멀',
          pieces: {
            outer: P('숏 패딩', 'puffer', 'charcoal', 1.1, '숏패딩'),
            top: P('터틀넥 니트', 'knit-turtle', 'ivory', 0.95, '터틀넥 니트'),
            bottom: P('와이드 슬랙스', 'slacks', 'charcoal', 1.0, '와이드 슬랙스'),
            shoes: P('레더 스니커즈', 'sneaker', 'black', 1.0, '레더 스니커즈')
          },
          acc: [A('watch', '가죽 손목시계', 'watch', '가죽 손목시계'), A('bag', '크로스백', 'bag-cross', '크로스백')] },
        { title: '울 코트 실루엣', mood: '롱 코트로 세로 라인을 살린 도시 미니멀',
          pieces: {
            outer: P('울 코트', 'coat', 'camel', 1.3, '울 코트'),
            top: P('라운드 니트', 'knit', 'cream', 0.9, '라운드 니트'),
            bottom: P('스트레이트 데님', 'denim', 'navy', 1.0, '스트레이트 데님'),
            shoes: P('첼시 부츠', 'boot', 'black', 1.1, '첼시 부츠')
          },
          acc: [A('scarf', '캐시미어 머플러', 'scarf', '캐시미어 머플러'), A('bag', '토트백', 'bag-tote', '토트백')] },
        { title: '퀼팅 무드', mood: '가볍게 걸치는 퀼팅 자켓 한 장',
          pieces: {
            outer: P('퀼팅 자켓', 'puffer', 'olive', 1.0, '퀼팅 자켓'),
            top: P('옥스퍼드 셔츠', 'shirt', 'white', 0.9, '옥스퍼드 셔츠'),
            bottom: P('테이퍼드 슬랙스', 'slacks', 'stone', 1.0, '테이퍼드 슬랙스'),
            shoes: P('레더 스니커즈', 'sneaker', 'ivory', 1.0, '레더 스니커즈')
          },
          acc: [A('watch', '메탈 손목시계', 'watch', '메탈 손목시계', 1.1), A('bag', '크로스백', 'bag-cross', '크로스백')] }
      ],
      fw: [
        { title: '트렌치 에센셜', mood: '트렌치 코트와 니트의 정석 조합',
          pieces: {
            outer: P('트렌치 코트', 'coat', 'stone', 1.25, '트렌치 코트'),
            top: P('라운드 니트', 'knit', 'black', 0.9, '라운드 니트'),
            bottom: P('스트레이트 데님', 'denim', 'denim', 1.0, '스트레이트 데님'),
            shoes: P('레더 스니커즈', 'sneaker', 'white', 1.0, '레더 스니커즈')
          },
          acc: [A('watch', '가죽 손목시계', 'watch', '가죽 손목시계'), A('bag', '숄더백', 'bag-shoulder', '숄더백')] },
        { title: '워크 자켓 스탠다드', mood: '담백한 워크 자켓에 셔츠 한 장',
          pieces: {
            outer: P('워크 자켓', 'jacket', 'charcoal', 1.0, '워크 자켓'),
            top: P('옥스퍼드 셔츠', 'shirt', 'sky', 0.9, '옥스퍼드 셔츠'),
            bottom: P('와이드 슬랙스', 'slacks', 'charcoal', 1.0, '와이드 슬랙스'),
            shoes: P('데저트 부츠', 'boot', 'taupe', 1.1, '데저트 부츠')
          },
          acc: [A('belt', '가죽 벨트', 'belt', '가죽 벨트'), A('bag', '크로스백', 'bag-cross', '크로스백')] },
        { title: '가디건 클린', mood: '오트밀 가디건으로 마무리하는 깔끔한 레이어',
          pieces: {
            outer: P('니트 가디건', 'cardigan', 'oatmeal', 0.85, '니트 가디건'),
            top: P('헤비웨이트 티셔츠', 'tee', 'white', 0.8, '헤비웨이트 티셔츠'),
            bottom: P('테이퍼드 슬랙스', 'slacks', 'navy', 1.0, '테이퍼드 슬랙스'),
            shoes: P('레더 스니커즈', 'sneaker', 'black', 1.0, '레더 스니커즈')
          },
          acc: [A('watch', '메탈 손목시계', 'watch', '메탈 손목시계', 1.1), A('necklace', '실버 목걸이', 'necklace', '실버 목걸이')] }
      ],
      summer: [
        { title: '린넨 블레이저', mood: '린넨 블레이저 한 장으로 완성하는 여름 미니멀',
          pieces: {
            outer: P('린넨 블레이저', 'blazer', 'navy', 1.1, '린넨 블레이저'),
            top: P('코튼 반팔 티셔츠', 'tee', 'white', 0.75, '코튼 반팔 티셔츠'),
            bottom: P('린넨 팬츠', 'slacks', 'oatmeal', 1.0, '린넨 팬츠'),
            shoes: P('레더 스니커즈', 'sneaker', 'brown', 1.0, '레더 스니커즈')
          },
          acc: [A('watch', '가죽 손목시계', 'watch', '가죽 손목시계'), A('bag', '크로스백', 'bag-cross', '크로스백')] },
        { title: '셔츠 자켓 쿨', mood: '화이트 셔츠 자켓과 쿨링 슬랙스',
          pieces: {
            outer: P('린넨 셔츠 자켓', 'shirt-jacket', 'white', 0.9, '린넨 셔츠 자켓'),
            top: P('피케 폴로 셔츠', 'polo', 'navy', 0.9, '피케 폴로 셔츠'),
            bottom: P('쿨링 슬랙스', 'slacks', 'charcoal', 1.0, '쿨링 슬랙스'),
            shoes: P('메쉬 러너', 'runner', 'grey', 1.05, '메쉬 러너')
          },
          acc: [A('belt', '가죽 벨트', 'belt', '가죽 벨트'), A('bag', '토트백', 'bag-tote', '토트백')] },
        { title: '라이트 레이어', mood: '반팔 셔츠를 가볍게 걸친 레이어드',
          pieces: {
            outer: P('반팔 셔츠', 'shirt-jacket', 'sky', 0.75, '반팔 셔츠'),
            top: P('코튼 반팔 티셔츠', 'tee', 'ivory', 0.75, '코튼 반팔 티셔츠'),
            bottom: P('와이드 반바지', 'shorts', 'charcoal', 0.8, '와이드 반바지'),
            shoes: P('스포츠 샌들', 'sandal', 'black', 0.85, '스포츠 샌들')
          },
          acc: [A('watch', '메탈 손목시계', 'watch', '메탈 손목시계', 1.1), A('hat', '볼캡', 'cap', '볼캡')] }
      ]
    },

    daily: {
      winter: [
        { title: '데일리 패딩 캐주얼', mood: '숏 패딩과 데님의 가장 편한 공식',
          pieces: {
            outer: P('숏 패딩', 'puffer', 'black', 1.1, '숏패딩'),
            top: P('기모 맨투맨', 'sweatshirt', 'grey', 0.9, '기모 맨투맨'),
            bottom: P('스트레이트 데님', 'denim', 'denim', 1.0, '스트레이트 데님'),
            shoes: P('레더 스니커즈', 'sneaker', 'white', 1.0, '레더 스니커즈')
          },
          acc: [A('bag', '크로스백', 'bag-cross', '크로스백'), A('hat', '비니', 'beanie', '비니')] },
        { title: '플리스 릴랙스', mood: '아이보리 플리스로 밝힌 데일리 룩',
          pieces: {
            outer: P('플리스 집업', 'zip', 'ivory', 0.85, '플리스 집업'),
            top: P('후드티', 'hoodie', 'charcoal', 0.95, '후드티'),
            bottom: P('기모 조거 팬츠', 'jogger', 'grey', 0.9, '기모 조거 팬츠'),
            shoes: P('캔버스 스니커즈', 'sneaker', 'black', 1.0, '캔버스 스니커즈')
          },
          acc: [A('bag', '백팩', 'bag-backpack', '백팩'), A('hat', '볼캡', 'cap', '볼캡')] },
        { title: '코트 + 데님', mood: '더플 코트를 데님으로 캐주얼하게',
          pieces: {
            outer: P('더플 코트', 'coat', 'navy', 1.3, '더플 코트'),
            top: P('라운드 니트', 'knit', 'oatmeal', 0.9, '라운드 니트'),
            bottom: P('와이드 데님', 'denim', 'denim', 1.0, '와이드 데님'),
            shoes: P('첼시 부츠', 'boot', 'brown', 1.1, '첼시 부츠')
          },
          acc: [A('scarf', '머플러', 'scarf', '머플러'), A('bag', '크로스백', 'bag-cross', '크로스백')] }
      ],
      fw: [
        { title: '바머 + 티', mood: '올리브 바머에 화이트 티 한 장',
          pieces: {
            outer: P('블루종 바머', 'blouson', 'olive', 1.0, '바머 자켓'),
            top: P('헤비웨이트 티셔츠', 'tee', 'white', 0.8, '헤비웨이트 티셔츠'),
            bottom: P('와이드 데님', 'denim', 'denim', 1.0, '와이드 데님'),
            shoes: P('캔버스 스니커즈', 'sneaker', 'black', 1.0, '캔버스 스니커즈')
          },
          acc: [A('bag', '크로스백', 'bag-cross', '크로스백'), A('hat', '볼캡', 'cap', '볼캡')] },
        { title: '가디건 데님', mood: '오트밀 가디건과 스트라이프 셔츠',
          pieces: {
            outer: P('니트 가디건', 'cardigan', 'oatmeal', 0.85, '니트 가디건'),
            top: P('스트라이프 셔츠', 'shirt', 'sky', 0.9, '스트라이프 셔츠'),
            bottom: P('스트레이트 데님', 'denim', 'denim', 1.0, '스트레이트 데님'),
            shoes: P('레더 스니커즈', 'sneaker', 'white', 1.0, '레더 스니커즈')
          },
          acc: [A('bag', '숄더백', 'bag-shoulder', '숄더백'), A('watch', '가죽 손목시계', 'watch', '가죽 손목시계')] },
        { title: '워크 자켓 데일리', mood: '브라운 워크 자켓과 치노 팬츠',
          pieces: {
            outer: P('워크 자켓', 'jacket', 'brown', 1.0, '워크 자켓'),
            top: P('맨투맨', 'sweatshirt', 'grey', 0.9, '맨투맨'),
            bottom: P('치노 팬츠', 'slacks', 'oatmeal', 1.0, '치노 팬츠'),
            shoes: P('데저트 부츠', 'boot', 'taupe', 1.1, '데저트 부츠')
          },
          acc: [A('bag', '크로스백', 'bag-cross', '크로스백'), A('hat', '비니', 'beanie', '비니')] }
      ],
      summer: [
        { title: '반팔 + 린넨', mood: '린넨 셔츠 자켓과 린넨 팬츠',
          pieces: {
            outer: P('린넨 셔츠 자켓', 'shirt-jacket', 'oatmeal', 0.9, '린넨 셔츠 자켓'),
            top: P('코튼 반팔 티셔츠', 'tee', 'white', 0.75, '코튼 반팔 티셔츠'),
            bottom: P('린넨 팬츠', 'slacks', 'navy', 1.0, '린넨 팬츠'),
            shoes: P('캔버스 스니커즈', 'sneaker', 'white', 1.0, '캔버스 스니커즈')
          },
          acc: [A('bag', '크로스백', 'bag-cross', '크로스백'), A('hat', '볼캡', 'cap', '볼캡')] },
        { title: '폴로 + 쇼츠', mood: '네이비 윈드브레이커로 마무리한 여름 데일리',
          pieces: {
            outer: P('나일론 윈드브레이커', 'shell', 'navy', 0.9, '나일론 윈드브레이커'),
            top: P('피케 폴로 셔츠', 'polo', 'ivory', 0.9, '피케 폴로 셔츠'),
            bottom: P('와이드 반바지', 'shorts', 'charcoal', 0.8, '와이드 반바지'),
            shoes: P('메쉬 러너', 'runner', 'grey', 1.05, '메쉬 러너')
          },
          acc: [A('watch', '스포츠 손목시계', 'watch', '스포츠 손목시계'), A('bag', '백팩', 'bag-backpack', '백팩')] },
        { title: '오버핏 티 + 데님', mood: '스카이 셔츠와 차콜 티의 데일리 레이어',
          pieces: {
            outer: P('반팔 셔츠', 'shirt-jacket', 'sky', 0.75, '반팔 셔츠'),
            top: P('코튼 반팔 티셔츠', 'tee', 'charcoal', 0.75, '코튼 반팔 티셔츠'),
            bottom: P('와이드 데님', 'denim', 'denim', 1.0, '와이드 데님'),
            shoes: P('레더 스니커즈', 'sneaker', 'brown', 1.0, '레더 스니커즈')
          },
          acc: [A('hat', '볼캡', 'cap', '볼캡'), A('necklace', '체인 목걸이', 'necklace', '체인 목걸이')] }
      ]
    },

    street: {
      winter: [
        { title: '테크 쉘 스트릿', mood: '고어텍스 쉘과 카고의 고프코어 믹스',
          pieces: {
            outer: P('고어텍스 쉘 자켓', 'shell', 'grey', 1.15, '고어텍스 자켓'),
            top: P('후드티', 'hoodie', 'black', 0.95, '후드티'),
            bottom: P('카고 팬츠', 'cargo', 'charcoal', 1.0, '카고 팬츠'),
            shoes: P('트레일 러너', 'trail', 'grey', 1.15, '트레일 러너')
          },
          acc: [A('bag', '크로스백', 'bag-cross', '크로스백'), A('hat', '비니', 'beanie', '비니')] },
        { title: '무스탕 스트릿', mood: '브라운 무스탕과 워시드 데님',
          pieces: {
            outer: P('무스탕 자켓', 'blouson', 'brown', 1.15, '무스탕'),
            top: P('기모 맨투맨', 'sweatshirt', 'grey', 0.9, '기모 맨투맨'),
            bottom: P('와이드 데님', 'denim', 'denim', 1.0, '와이드 데님'),
            shoes: P('레더 스니커즈', 'sneaker', 'black', 1.0, '레더 스니커즈')
          },
          acc: [A('bag', '백팩', 'bag-backpack', '백팩'), A('hat', '볼캡', 'cap', '볼캡')] },
        { title: '숏 패딩 + 조거', mood: '블랙 패딩과 조거 팬츠의 스트릿 공식',
          pieces: {
            outer: P('숏 패딩', 'puffer', 'black', 1.15, '숏패딩'),
            top: P('후드티', 'hoodie', 'grey', 0.95, '후드티'),
            bottom: P('기모 조거 팬츠', 'jogger', 'charcoal', 0.9, '기모 조거 팬츠'),
            shoes: P('워커 부츠', 'boot', 'black', 1.1, '워커 부츠')
          },
          acc: [A('bag', '크로스백', 'bag-cross', '크로스백'), A('hat', '비니', 'beanie', '비니')] }
      ],
      fw: [
        { title: '바머 스트릿', mood: '블랙 바머에 올리브 카고',
          pieces: {
            outer: P('블루종 바머', 'blouson', 'black', 1.0, '바머 자켓'),
            top: P('후드티', 'hoodie', 'grey', 0.95, '후드티'),
            bottom: P('카고 팬츠', 'cargo', 'olive', 1.0, '카고 팬츠'),
            shoes: P('트레일 러너', 'trail', 'black', 1.15, '트레일 러너')
          },
          acc: [A('bag', '크로스백', 'bag-cross', '크로스백'), A('hat', '볼캡', 'cap', '볼캡')] },
        { title: '워크 자켓 + 데님', mood: '데님 워크 자켓과 와이드 데님의 셋업',
          pieces: {
            outer: P('데님 워크 자켓', 'jacket', 'denim', 1.0, '데님 워크 자켓'),
            top: P('헤비웨이트 티셔츠', 'tee', 'white', 0.8, '헤비웨이트 티셔츠'),
            bottom: P('와이드 데님', 'denim', 'denim', 1.0, '와이드 데님'),
            shoes: P('레더 스니커즈', 'sneaker', 'white', 1.0, '레더 스니커즈')
          },
          acc: [A('bag', '백팩', 'bag-backpack', '백팩'), A('necklace', '체인 목걸이', 'necklace', '체인 목걸이')] },
        { title: '하프집업 스트릿', mood: '그레이 바람막이와 하프집업',
          pieces: {
            outer: P('바람막이 자켓', 'shell', 'grey', 0.95, '바람막이 자켓'),
            top: P('하프집업 니트', 'knit-zip', 'charcoal', 1.0, '하프집업 니트'),
            bottom: P('스웻 팬츠', 'jogger', 'grey', 0.9, '스웻 팬츠'),
            shoes: P('러닝 스니커즈', 'runner', 'black', 1.05, '러닝 스니커즈')
          },
          acc: [A('bag', '크로스백', 'bag-cross', '크로스백'), A('hat', '비니', 'beanie', '비니')] }
      ],
      summer: [
        { title: '나일론 윈드 + 카고', mood: '세이지 윈드브레이커와 나일론 카고',
          pieces: {
            outer: P('나일론 윈드브레이커', 'shell', 'sage', 0.9, '나일론 윈드브레이커'),
            top: P('코튼 반팔 티셔츠', 'tee', 'white', 0.75, '코튼 반팔 티셔츠'),
            bottom: P('나일론 카고 팬츠', 'cargo', 'charcoal', 1.0, '나일론 카고 팬츠'),
            shoes: P('트레일 러너', 'trail', 'grey', 1.15, '트레일 러너')
          },
          acc: [A('bag', '크로스백', 'bag-cross', '크로스백'), A('hat', '볼캡', 'cap', '볼캡')] },
        { title: '오버핏 셔츠 스트릿', mood: '오버핏 반팔 셔츠와 데님 쇼츠',
          pieces: {
            outer: P('오버핏 반팔 셔츠', 'shirt-jacket', 'sky', 0.75, '오버핏 반팔 셔츠'),
            top: P('코튼 반팔 티셔츠', 'tee', 'black', 0.75, '코튼 반팔 티셔츠'),
            bottom: P('데님 쇼츠', 'shorts', 'denim', 0.8, '데님 쇼츠'),
            shoes: P('캔버스 스니커즈', 'sneaker', 'black', 1.0, '캔버스 스니커즈')
          },
          acc: [A('necklace', '체인 목걸이', 'necklace', '체인 목걸이'), A('bag', '백팩', 'bag-backpack', '백팩')] },
        { title: '니트 조끼 레이어', mood: '차콜 조끼로 만든 스트릿 레이어드',
          pieces: {
            outer: P('니트 조끼', 'vest', 'charcoal', 0.8, '니트 조끼'),
            top: P('코튼 반팔 티셔츠', 'tee', 'grey', 0.75, '코튼 반팔 티셔츠'),
            bottom: P('와이드 데님', 'denim', 'denim', 1.0, '와이드 데님'),
            shoes: P('메쉬 러너', 'runner', 'white', 1.05, '메쉬 러너')
          },
          acc: [A('hat', '볼캡', 'cap', '볼캡'), A('bag', '크로스백', 'bag-cross', '크로스백')] }
      ]
    },

    business: {
      winter: [
        { title: '울 코트 오피스', mood: '차콜 울 코트와 터틀넥의 출근 룩',
          pieces: {
            outer: P('울 코트', 'coat', 'charcoal', 1.3, '울 코트'),
            top: P('터틀넥 니트', 'knit-turtle', 'navy', 0.95, '터틀넥 니트'),
            bottom: P('테이퍼드 슬랙스', 'slacks', 'charcoal', 1.0, '테이퍼드 슬랙스'),
            shoes: P('첼시 부츠', 'boot', 'black', 1.1, '첼시 부츠')
          },
          acc: [A('watch', '가죽 손목시계', 'watch', '가죽 손목시계'), A('bag', '토트백', 'bag-tote', '토트백')] },
        { title: '니트 가디건 비즈니스', mood: '네이비 가디건과 옥스퍼드 셔츠',
          pieces: {
            outer: P('니트 가디건', 'cardigan', 'navy', 0.9, '니트 가디건'),
            top: P('옥스퍼드 셔츠', 'shirt', 'white', 0.9, '옥스퍼드 셔츠'),
            bottom: P('와이드 슬랙스', 'slacks', 'grey', 1.0, '와이드 슬랙스'),
            shoes: P('레더 스니커즈', 'sneaker', 'black', 1.0, '레더 스니커즈')
          },
          acc: [A('watch', '가죽 손목시계', 'watch', '가죽 손목시계'), A('belt', '가죽 벨트', 'belt', '가죽 벨트')] },
        { title: '퀼팅 자켓 출근', mood: '네이비 퀼팅 자켓과 그레이 니트',
          pieces: {
            outer: P('퀼팅 자켓', 'puffer', 'navy', 1.05, '퀼팅 자켓'),
            top: P('라운드 니트', 'knit', 'grey', 0.9, '라운드 니트'),
            bottom: P('슬랙스', 'slacks', 'charcoal', 1.0, '슬랙스'),
            shoes: P('데저트 부츠', 'boot', 'brown', 1.1, '데저트 부츠')
          },
          acc: [A('watch', '가죽 손목시계', 'watch', '가죽 손목시계'), A('bag', '크로스백', 'bag-cross', '크로스백')] }
      ],
      fw: [
        { title: '싱글 자켓', mood: '네이비 싱글 자켓과 로퍼',
          pieces: {
            outer: P('싱글 자켓', 'blazer', 'navy', 1.15, '싱글 자켓'),
            top: P('옥스퍼드 셔츠', 'shirt', 'white', 0.9, '옥스퍼드 셔츠'),
            bottom: P('슬랙스', 'slacks', 'charcoal', 1.0, '슬랙스'),
            shoes: P('로퍼', 'loafer', 'brown', 1.0, '로퍼')
          },
          acc: [A('watch', '가죽 손목시계', 'watch', '가죽 손목시계'), A('belt', '가죽 벨트', 'belt', '가죽 벨트')] },
        { title: '트렌치 비즈니스', mood: '카멜 트렌치와 차콜 니트',
          pieces: {
            outer: P('트렌치 코트', 'coat', 'camel', 1.25, '트렌치 코트'),
            top: P('라운드 니트', 'knit', 'charcoal', 0.9, '라운드 니트'),
            bottom: P('테이퍼드 슬랙스', 'slacks', 'charcoal', 1.0, '테이퍼드 슬랙스'),
            shoes: P('레더 스니커즈', 'sneaker', 'black', 1.0, '레더 스니커즈')
          },
          acc: [A('watch', '가죽 손목시계', 'watch', '가죽 손목시계'), A('bag', '토트백', 'bag-tote', '토트백')] },
        { title: '워크 자켓 캐주얼', mood: '올리브 자켓과 치노로 푼 비즈니스 캐주얼',
          pieces: {
            outer: P('워크 자켓', 'jacket', 'olive', 1.0, '워크 자켓'),
            top: P('스트라이프 셔츠', 'shirt', 'sky', 0.9, '스트라이프 셔츠'),
            bottom: P('치노 팬츠', 'slacks', 'oatmeal', 1.0, '치노 팬츠'),
            shoes: P('데저트 부츠', 'boot', 'taupe', 1.1, '데저트 부츠')
          },
          acc: [A('watch', '가죽 손목시계', 'watch', '가죽 손목시계'), A('scarf', '머플러', 'scarf', '머플러')] }
      ],
      summer: [
        { title: '린넨 블레이저 썸머', mood: '네이비 린넨 블레이저와 쿨링 슬랙스',
          pieces: {
            outer: P('린넨 블레이저', 'blazer', 'navy', 1.1, '린넨 블레이저'),
            top: P('코튼 반팔 티셔츠', 'tee', 'white', 0.75, '코튼 반팔 티셔츠'),
            bottom: P('쿨링 슬랙스', 'slacks', 'grey', 1.0, '쿨링 슬랙스'),
            shoes: P('레더 스니커즈', 'sneaker', 'brown', 1.0, '레더 스니커즈')
          },
          acc: [A('watch', '가죽 손목시계', 'watch', '가죽 손목시계'), A('bag', '토트백', 'bag-tote', '토트백')] },
        { title: '반팔 셔츠 비즈니스', mood: '스카이 반팔 셔츠와 네이비 슬랙스',
          pieces: {
            outer: P('반팔 셔츠', 'shirt-jacket', 'sky', 0.75, '반팔 셔츠'),
            top: P('코튼 반팔 티셔츠', 'tee', 'white', 0.75, '코튼 반팔 티셔츠'),
            bottom: P('슬랙스', 'slacks', 'navy', 1.0, '슬랙스'),
            shoes: P('로퍼', 'loafer', 'brown', 1.0, '로퍼')
          },
          acc: [A('watch', '가죽 손목시계', 'watch', '가죽 손목시계'), A('belt', '가죽 벨트', 'belt', '가죽 벨트')] },
        { title: '라이트 집업 출근', mood: '그레이 집업과 네이비 폴로',
          pieces: {
            outer: P('라이트 집업', 'zip', 'grey', 0.9, '라이트 집업'),
            top: P('피케 폴로 셔츠', 'polo', 'navy', 0.9, '피케 폴로 셔츠'),
            bottom: P('린넨 팬츠', 'slacks', 'charcoal', 1.0, '린넨 팬츠'),
            shoes: P('메쉬 러너', 'runner', 'black', 1.05, '메쉬 러너')
          },
          acc: [A('watch', '메탈 손목시계', 'watch', '메탈 손목시계', 1.1), A('bag', '크로스백', 'bag-cross', '크로스백')] }
      ]
    },

    outdoor: {
      winter: [
        { title: '고어텍스 쉘', mood: '올리브 쉘 자켓과 카고의 정석 고프코어',
          pieces: {
            outer: P('고어텍스 쉘 자켓', 'shell', 'olive', 1.15, '고어텍스 자켓'),
            top: P('후드티', 'hoodie', 'charcoal', 0.95, '후드티'),
            bottom: P('카고 팬츠', 'cargo', 'charcoal', 1.0, '카고 팬츠'),
            shoes: P('트레일 러너', 'trail', 'grey', 1.15, '트레일 러너')
          },
          acc: [A('bag', '백팩', 'bag-backpack', '백팩'), A('hat', '비니', 'beanie', '비니')] },
        { title: '롱 패딩 원마일', mood: '블랙 롱 패딩으로 완성한 겨울 아웃도어',
          pieces: {
            outer: P('롱 패딩', 'puffer-long', 'black', 1.4, '롱 패딩'),
            top: P('기모 맨투맨', 'sweatshirt', 'grey', 0.9, '기모 맨투맨'),
            bottom: P('기모 조거 팬츠', 'jogger', 'charcoal', 0.9, '기모 조거 팬츠'),
            shoes: P('워커 부츠', 'boot', 'brown', 1.1, '워커 부츠')
          },
          acc: [A('bag', '크로스백', 'bag-cross', '크로스백'), A('scarf', '머플러', 'scarf', '머플러')] },
        { title: '플리스 + 카고', mood: '아이보리 플리스와 올리브 카고',
          pieces: {
            outer: P('플리스 집업', 'zip', 'ivory', 0.85, '플리스 집업'),
            top: P('헤비웨이트 티셔츠', 'tee', 'grey', 0.8, '헤비웨이트 티셔츠'),
            bottom: P('카고 팬츠', 'cargo', 'olive', 1.0, '카고 팬츠'),
            shoes: P('트레일 러너', 'trail', 'black', 1.15, '트레일 러너')
          },
          acc: [A('hat', '볼캡', 'cap', '볼캡'), A('bag', '크로스백', 'bag-cross', '크로스백')] }
      ],
      fw: [
        { title: '바람막이 고프코어', mood: '세이지 바람막이와 카고 팬츠',
          pieces: {
            outer: P('바람막이 자켓', 'shell', 'sage', 0.95, '바람막이 자켓'),
            top: P('맨투맨', 'sweatshirt', 'charcoal', 0.9, '맨투맨'),
            bottom: P('카고 팬츠', 'cargo', 'charcoal', 1.0, '카고 팬츠'),
            shoes: P('트레일 러너', 'trail', 'grey', 1.15, '트레일 러너')
          },
          acc: [A('bag', '백팩', 'bag-backpack', '백팩'), A('hat', '볼캡', 'cap', '볼캡')] },
        { title: '워크 자켓 트레킹', mood: '올리브 자켓과 하프집업 니트',
          pieces: {
            outer: P('워크 자켓', 'jacket', 'olive', 1.0, '워크 자켓'),
            top: P('하프집업 니트', 'knit-zip', 'grey', 1.0, '하프집업 니트'),
            bottom: P('스웻 팬츠', 'jogger', 'charcoal', 0.9, '스웻 팬츠'),
            shoes: P('데저트 부츠', 'boot', 'taupe', 1.1, '데저트 부츠')
          },
          acc: [A('bag', '크로스백', 'bag-cross', '크로스백'), A('hat', '비니', 'beanie', '비니')] },
        { title: '쉘 + 카고', mood: '블랙 쉘 자켓과 올리브 카고',
          pieces: {
            outer: P('고어텍스 쉘 자켓', 'shell', 'black', 1.15, '고어텍스 자켓'),
            top: P('헤비웨이트 티셔츠', 'tee', 'white', 0.8, '헤비웨이트 티셔츠'),
            bottom: P('카고 팬츠', 'cargo', 'olive', 1.0, '카고 팬츠'),
            shoes: P('트레일 러너', 'trail', 'black', 1.15, '트레일 러너')
          },
          acc: [A('hat', '볼캡', 'cap', '볼캡'), A('bag', '크로스백', 'bag-cross', '크로스백')] }
      ],
      summer: [
        { title: '나일론 윈드 + 카고', mood: '세이지 윈드브레이커와 나일론 카고',
          pieces: {
            outer: P('나일론 윈드브레이커', 'shell', 'sage', 0.9, '나일론 윈드브레이커'),
            top: P('코튼 반팔 티셔츠', 'tee', 'white', 0.75, '코튼 반팔 티셔츠'),
            bottom: P('나일론 카고 팬츠', 'cargo', 'charcoal', 1.0, '나일론 카고 팬츠'),
            shoes: P('메쉬 러너', 'runner', 'grey', 1.05, '메쉬 러너')
          },
          acc: [A('hat', '볼캡', 'cap', '볼캡'), A('bag', '백팩', 'bag-backpack', '백팩')] },
        { title: '조끼 레이어링', mood: '올리브 조끼와 반바지의 여름 트레킹',
          pieces: {
            outer: P('니트 조끼', 'vest', 'olive', 0.8, '니트 조끼'),
            top: P('코튼 반팔 티셔츠', 'tee', 'ivory', 0.75, '코튼 반팔 티셔츠'),
            bottom: P('와이드 반바지', 'shorts', 'charcoal', 0.8, '와이드 반바지'),
            shoes: P('스포츠 샌들', 'sandal', 'black', 0.85, '스포츠 샌들')
          },
          acc: [A('bag', '크로스백', 'bag-cross', '크로스백'), A('hat', '볼캡', 'cap', '볼캡')] },
        { title: '라이트 쉘', mood: '그레이 집업과 차콜 폴로',
          pieces: {
            outer: P('라이트 집업', 'zip', 'grey', 0.9, '라이트 집업'),
            top: P('피케 폴로 셔츠', 'polo', 'charcoal', 0.9, '피케 폴로 셔츠'),
            bottom: P('린넨 팬츠', 'slacks', 'charcoal', 1.0, '린넨 팬츠'),
            shoes: P('트레일 러너', 'trail', 'grey', 1.15, '트레일 러너')
          },
          acc: [A('bag', '백팩', 'bag-backpack', '백팩'), A('watch', '스포츠 손목시계', 'watch', '스포츠 손목시계')] }
      ]
    }
  };

  /* ─────────────────────────────────────────────
   * 사이즈 표 (추정치 · 참고용)
   * 일반 체형 기준 권장 호칭과 대표 실측(가슴둘레·어깨·총장·소매) 추정값
   * ───────────────────────────────────────────── */
  const MEN_TOPS = {
    85: { label: 'XS', chest: 90, shoulder: 41, length: 64, sleeve: 58 },
    90: { label: 'S', chest: 95, shoulder: 43, length: 66, sleeve: 60 },
    95: { label: 'M', chest: 100, shoulder: 44.5, length: 68, sleeve: 61 },
    100: { label: 'L', chest: 105, shoulder: 46, length: 70, sleeve: 62.5 },
    105: { label: 'XL', chest: 110, shoulder: 47.5, length: 72, sleeve: 64 },
    110: { label: '2XL', chest: 115, shoulder: 49, length: 74, sleeve: 65.5 },
    115: { label: '3XL', chest: 120, shoulder: 50.5, length: 76, sleeve: 67 }
  };

  const WOMEN_TOPS = {
    80: { label: 'XS', chest: 80, shoulder: 36, length: 57, sleeve: 55 },
    85: { label: 'S', chest: 85, shoulder: 37.5, length: 59, sleeve: 56.5 },
    90: { label: 'M', chest: 90, shoulder: 39, length: 61, sleeve: 58 },
    95: { label: 'L', chest: 95, shoulder: 40.5, length: 63, sleeve: 59.5 },
    100: { label: 'XL', chest: 100, shoulder: 42, length: 65, sleeve: 61 }
  };

  /* trends.json 로드 실패(오프라인·file://) 시 사용하는 최소 폴백 */
  const TRENDS_FALLBACK = {
    meta: {
      editionBySeason: {
        winter: '2026 겨울 트렌드 업데이트 · 2026.12',
        fw: '2026 봄·가을 트렌드 업데이트 · 2026.12',
        summer: '2026 여름 트렌드 업데이트 · 2026.12'
      }
    },
    seasonMonths: { winter: [12, 1, 2], fw: [3, 4, 5, 9, 10, 11], summer: [6, 7, 8] },
    seasonLabels: { winter: '겨울', fw: '봄·가을', summer: '여름' },
    seasonNotes: {
      winter: '보온과 실루엣을 함께 챙기는 겨울 에디션 — 패딩·코트·니트에 우디·머스크 향을 더했습니다.',
      fw: '레이어링이 주인공인 봄·가을 에디션 — 자켓·가디건·셔츠에 시트러스·우디 향을 더했습니다.',
      summer: '가볍게 얹는 여름 에디션 — 린넨·반팔·쉘에 클린·아쿠아틱 향을 더했습니다.'
    },
    seasonKeywords: {
      winter: ['숏패딩', '롱패딩', '무스탕', '울 코트', '니트 가디건', '기모 맨투맨', '카고 팬츠', '첼시 부츠'],
      fw: ['트렌치 코트', '블루종 바머', '워크 자켓', '옥스퍼드 셔츠', '와이드 데님', '데저트 부츠'],
      summer: ['린넨 셔츠 자켓', '린넨 팬츠', '반팔 셔츠', '쿨링 슬랙스', '메쉬 러너', '스포츠 샌들']
    },
    seasonShoes: {
      winter: { label: '첼시 부츠', shape: 'boot', color: 'black', f: 1.1, query: '첼시 부츠' },
      fw: { label: '데저트 부츠', shape: 'boot', color: 'taupe', f: 1.1, query: '데저트 부츠' },
      summer: { label: '메쉬 러너', shape: 'runner', color: 'grey', f: 1.05, query: '메쉬 러너' }
    },
    perfumes: [
      { id: 'granhand-suhyang', brand: '그랑핸드', name: '수향', family: '앰버 우디', notes: '따뜻한 앰버 · 부드러운 우디',
        seasons: ['winter', 'fw'], genders: ['m', 'f', 'u'], ages: [10, 20, 30, 40, 50],
        styles: ['daily', 'minimal', 'street'], tiers: ['value'], price: [59000, 89000],
        query: '그랑핸드 수향 퍼퓸', note: '한국적 우디의 잔향, 데일리로 부담 없는 가격' },
      { id: 'nonfiction-forrest', brand: '논픽션', name: '포 레스트', family: '우디 머스크', notes: '숲 · 패출리 · 시더우드',
        seasons: ['winter', 'fw'], genders: ['m', 'f', 'u'], ages: [20, 30, 40, 50],
        styles: ['daily', 'minimal', 'business'], tiers: ['basic', 'premium'], price: [128000, 188000],
        query: '논픽션 포 레스트', note: '이름처럼 숲속에 있는 듯한 안정적인 우디' }
    ],
    highend: []
  };

  global.YOZM_DATA = {
    GENDERS: GENDERS,
    AGES: AGES,
    STYLES: STYLES,
    STYLE_ADJ: STYLE_ADJ,
    SEASONS: SEASONS,
    BUDGETS: BUDGETS,
    TIER_ADJ: TIER_ADJ,
    FITS: FITS,
    SLOTS: SLOTS,
    SLOT_NAMES: SLOT_NAMES,
    COLORS: COLORS,
    BRANDS: BRANDS,
    ACCESSORY_BRANDS: ACCESSORY_BRANDS,
    LOOKS: LOOKS,
    MEN_TOPS: MEN_TOPS,
    WOMEN_TOPS: WOMEN_TOPS,
    TRENDS_FALLBACK: TRENDS_FALLBACK
  };
})(window);
