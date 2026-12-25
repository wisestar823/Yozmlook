/* 요즘룩 (YOZM LOOK) — 사이트 단일 설정
 * 도메인을 연결하면 SITE_URL 한 곳만 바꾸면 됩니다. (HTML의 canonical/OG·sitemap.xml·robots.txt도 함께 교체 — README 참고)
 */
window.YOZM_CONFIG = {
  SITE_URL: 'https://yozmlook.com',
  SITE_URL_CANDIDATE: 'https://yozmlook.pages.dev',
  BRAND_KO: '요즘룩',
  BRAND_EN: 'YOZM LOOK',
  BRAND_TAGLINE: '실착 룩북으로 보는 요즘 코디와 내 사이즈',

  /* ── AI 에디토리얼 룩북 ─────────────────────────────────────
   * 모든 이미지는 스타일 참고용 AI 생성 이미지이며 실제 판매 상품이 아닙니다.
   * 브랜드 로고·상표·실존 인물은 사용하지 않았습니다.
   * 시즌이 바뀌면 assets/lookbook/ 에 파일을 추가하고 이 배열만 갈아끼우면 자동 반영됩니다.
   *   gender   : 필터 분류 ('m' 남성 | 'f' 여성 | 'u' 유니섹스)
   *   styles   : 이 컷이 정확히 대표하는 스타일 코드 ('daily' | 'minimal' | 'street' | 'business' | 'outdoor')
   *   seasons  : 이 컷을 보여 줄 계절 코드 ('winter' | 'fw' | 'summer')
   *   season   : 이 컷의 대표 계절 (코디 스펙 계산용 — 사진 속 옷차림과 가장 가까운 계절)
   *   look_index: 이 사진과 가장 비슷한 추천 코디 세트(0·1·2). 없으면 자동 매칭
   *   title    : 룩북 카드 제목 (짧게)
   *   subtitle : 룩북 카드 키워드 한 줄 (아이템 키워드)
   */
  LOOKBOOK_NOTICE: 'AI 스타일 참고 이미지 · 실제 판매 상품과 다를 수 있음',
  LOOKBOOK_IMAGES: [
    {
      id: 'm_minimal_winter',
      look_index: 1,
      file: '/assets/lookbook/m_minimal_winter.jpg',
      gender: ['m'], styles: ['minimal'], seasons: ['winter'], season: 'winter',
      title: '남성 미니멀 겨울',
      subtitle: '차콜 코트 · 아이보리 니트',
      caption: '남성 · 미니멀 · 겨울 출근·데이트 코디',
      items: ['차콜 울 코트', '아이보리 터틀넥', '스트레이트 슬랙스', '블랙 더비'],
      palette: [['#34373b', '차콜'], ['#ece4d2', '아이보리'], ['#2a2a2e', '다크 그레이'], ['#141414', '블랙']],
      alt: 'AI 생성 이미지: 차콜 울 코트와 아이보리 터틀넥, 스트레이트 슬랙스를 입고 카페 골목에 선 남성'
    },
    {
      id: 'm_daily_winter',
      look_index: 0,
      file: '/assets/lookbook/m_daily_winter.jpg',
      gender: ['m'], styles: ['daily'], seasons: ['winter'], season: 'winter',
      title: '남성 데일리 겨울',
      subtitle: '블랙 숏패딩 · 그레이 후드',
      caption: '남성 · 꾸안꾸 데일리 · 겨울 주말 코디',
      items: ['매트 블랙 숏패딩', '그레이 후드', '중청 스트레이트 데님', '러닝화'],
      palette: [['#1b1b1d', '매트 블랙'], ['#9a9a9c', '그레이'], ['#4b6c94', '중청'], ['#efefec', '화이트']],
      alt: 'AI 생성 이미지: 매트 블랙 숏패딩과 그레이 후드, 중청 스트레이트 데님, 러닝화를 입고 주택가 골목에 선 남성'
    },
    {
      id: 'm_business_winter',
      look_index: 0,
      file: '/assets/lookbook/m_business_winter.jpg',
      gender: ['m'], styles: ['business'], seasons: ['winter'], season: 'winter',
      title: '남성 비즈니스 겨울',
      subtitle: '네이비 코트 · 베이지 니트',
      caption: '남성 · 비즈니스 캐주얼 · 겨울 출근 코디',
      items: ['네이비 싱글 코트', '베이지 하프집업 니트', '차콜 그레이 슬랙스', '가죽 로퍼 · 브리프케이스'],
      palette: [['#1d2638', '네이비'], ['#c9b290', '베이지'], ['#52545a', '차콜 그레이'], ['#6b4a33', '브라운']],
      alt: 'AI 생성 이미지: 네이비 싱글 코트와 베이지 하프집업 니트, 차콜 그레이 슬랙스, 가죽 로퍼 차림으로 서류가방을 들고 사무실 앞을 걷는 남성'
    },
    {
      id: 'm_street_winter',
      look_index: 0,
      file: '/assets/lookbook/m_street_winter.jpg',
      gender: ['m'], styles: ['street'], near: ['outdoor'], seasons: ['winter'], season: 'winter',
      title: '남성 스트릿 겨울',
      subtitle: '올리브 테크 재킷 · 카고 팬츠',
      caption: '남성 · 스트릿·고프코어 · 겨울 캐주얼 코디',
      items: ['올리브 테크 쉘 재킷', '블랙 플리스·후드', '스트레이트 카고 팬츠', '트레일 스니커즈'],
      palette: [['#4f5541', '올리브'], ['#2b2c2e', '차콜'], ['#161617', '블랙'], ['#8d9092', '스톤 그레이']],
      alt: 'AI 생성 이미지: 올리브 테크 쉘 재킷과 블랙 카고 팬츠, 트레일 스니커즈를 입고 골목에 선 남성'
    },
    {
      id: 'f_minimal_winter',
      look_index: 1,
      file: '/assets/lookbook/f_minimal_winter.jpg',
      gender: ['f'], styles: ['minimal'], seasons: ['winter'], season: 'winter',
      title: '여성 미니멀 겨울',
      subtitle: '오트밀 롱 코트 · 블랙 니트',
      caption: '여성 · 미니멀 · 겨울 출근·데이트 코디',
      items: ['오트밀-캐멀 롱 코트', '블랙 니트', '스트레이트 크림 슬랙스', '레더 앵클부츠 · 토트백'],
      palette: [['#c2ac91', '오트밀'], ['#1b1a19', '블랙'], ['#ebe4d3', '크림'], ['#5c3f2c', '브라운']],
      alt: 'AI 생성 이미지: 오트밀-캐멀 롱 코트와 블랙 니트, 크림 스트레이트 슬랙스를 입고 카페 앞에 선 여성'
    },
    {
      id: 'f_daily_winter',
      look_index: 0,
      file: '/assets/lookbook/f_daily_winter.jpg',
      gender: ['f'], styles: ['daily'], near: ['street', 'outdoor'], seasons: ['winter'], season: 'winter',
      title: '여성 데일리 겨울',
      subtitle: '아이보리 패딩 · 생지 데님',
      caption: '여성 · 꾸안꾸 데일리 · 겨울 주말 코디',
      items: ['아이보리 크롭 숏패딩', '스트라이프 니트', '생지 스트레이트 데님', '화이트 스니커즈 · 크로스백'],
      palette: [['#e7dfcd', '아이보리'], ['#a6a29a', '그레이'], ['#27395a', '생지'], ['#f1efe9', '화이트']],
      alt: 'AI 생성 이미지: 아이보리 크롭 숏패딩과 스트라이프 니트, 생지 데님을 입고 크로스백을 멘 여성이 카페 거리를 걷는 모습'
    },
    {
      id: 'f_business_winter',
      look_index: 0,
      file: '/assets/lookbook/f_business_winter.jpg',
      gender: ['f'], styles: ['business'], seasons: ['winter'], season: 'winter',
      title: '여성 비즈니스 겨울',
      subtitle: '브라운 트위드 · 슬랙스',
      caption: '여성 · 비즈니스 캐주얼 · 겨울 출근 코디',
      items: ['다크 브라운 트위드 코트', '아이보리 블라우스·니트', '스트레이트 슬랙스', '가죽 로퍼'],
      palette: [['#4a3b33', '다크 브라운'], ['#ece4d6', '아이보리'], ['#3b3c40', '차콜'], ['#2a1f18', '에스프레소']],
      alt: 'AI 생성 이미지: 다크 브라운 트위드 코트와 아이보리 블라우스, 스트레이트 슬랙스를 입고 핸드백을 든 여성이 사무실 앞에 선 모습'
    },
    {
      id: 'u_casual_all',
      look_index: 2,
      file: '/assets/lookbook/u_casual_all.jpg',
      gender: ['u'], styles: ['daily', 'minimal', 'street', 'business', 'outdoor'], seasons: ['winter', 'fw', 'summer'], season: 'fw',
      title: '유니섹스 캐주얼',
      subtitle: '베이지 해링턴 · 화이트 티',
      caption: '유니섹스 · 캐주얼 · 봄·가을 주말 코디',
      items: ['베이지 해링턴 재킷', '화이트 티셔츠', '베이지 치노', '화이트 스니커즈'],
      palette: [['#c9ad8b', '베이지'], ['#222b40', '네이비'], ['#f0eee8', '화이트'], ['#6d7a55', '올리브']],
      alt: 'AI 생성 이미지: 베이지 해링턴 재킷과 화이트 티셔츠, 베이지 치노, 화이트 스니커즈를 입고 봄날 거리를 걷는 유니섹스 캐주얼 차림'
    }
  ]
};
