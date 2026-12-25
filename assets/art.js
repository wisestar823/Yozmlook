/* 요즘룩 — 자체 SVG 일러스트 생성기 (외부 이미지·브랜드 로고 0%)
 * 각 아이템의 4:5 이미지 슬롯에 들어가는 에디토리얼 컬러 실루엣.
 * 이후 공식 제휴 API 실사 사진(image_url)이 준비되면 app.js가 사진으로 대체합니다.
 */
(function (global) {
  'use strict';

  function shade(hex, pct) {
    try {
      const n = parseInt(hex.slice(1), 16);
      let r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
      const t = pct < 0 ? 0 : 255;
      const p = Math.abs(pct);
      r = Math.round((t - r) * p + r);
      g = Math.round((t - g) * p + g);
      b = Math.round((t - b) * p + b);
      return '#' + ((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1);
    } catch (e) {
      return hex;
    }
  }

  const LINE = 'fill="none" stroke="#000" stroke-opacity=".22" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"';
  const LINE_SOFT = 'fill="none" stroke="#000" stroke-opacity=".12" stroke-width="1.2" stroke-linecap="round"';

  function ln(d, style) { return '<path d="' + d + '" ' + (style || LINE) + '/>'; }
  function fl(d, fill) { return '<path d="' + d + '" fill="' + fill + '"/>'; }
  function rect(x, y, w, h, r, fill, extra) {
    return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + r + '" fill="' + fill + '" ' + (extra || '') + '/>';
  }
  function circ(cx, cy, r, fill, extra) {
    return '<circle cx="' + cx + '" cy="' + cy + '" r="' + r + '" fill="' + fill + '" ' + (extra || '') + '/>';
  }
  function wrap(inner) {
    return '<svg class="silo" viewBox="0 0 120 120" role="img" aria-hidden="true" focusable="false">' + inner + '</svg>';
  }

  /* ───────────── 공용 파츠 ───────────── */
  const SLV_L = 'M39 32 C30 34 22 39 18 46 L13 86 C12 90 15 92 19 92 L28 91 C31 91 33 88 33 85 L37 54 Z';
  const SLV_R = 'M81 32 C90 34 98 39 102 46 L107 86 C108 90 105 92 101 92 L92 91 C89 91 87 88 87 85 L83 54 Z';
  const BODY_STD = 'M38 31 C48 25 72 25 82 31 L86 92 C74 96 46 96 34 92 Z';
  const BODY_LONG = 'M38 31 C48 25 72 25 82 31 L90 106 C74 112 46 112 30 106 Z';
  const COLLAR = 'M48 27 C54 32 66 32 72 27 L75 34 C66 38 54 38 45 34 Z';
  const SHADOW = '<ellipse cx="60" cy="109" rx="34" ry="4" fill="#000" opacity=".07"/>';

  /* ───────────── OUTER ───────────── */
  function outerArt(shape, c) {
    const dark = shade(c, -0.16);
    const light = shade(c, 0.3);
    let s = '';

    if (shape === 'puffer') {
      s += fl(SLV_L, c) + fl(SLV_R, c) + fl(BODY_STD, c) + fl(COLLAR, dark);
      s += ln('M36 43 H84 M35 55 H85 M35 67 H85 M35 79 H85 M35 89 H85');
      s += ln('M28 34 L20 86 M92 34 L100 86', LINE_SOFT);
      s += ln('M60 32 V92');
    } else if (shape === 'puffer-long') {
      s += fl(SLV_L, c) + fl(SLV_R, c) + fl(BODY_LONG, c) + fl(COLLAR, dark);
      s += ln('M36 43 H84 M35 55 H85 M34 67 H86 M33 79 H87 M32 91 H88 M31 103 H89');
      s += ln('M28 34 L20 86 M92 34 L100 86', LINE_SOFT);
      s += ln('M60 32 V106');
    } else if (shape === 'coat') {
      s += fl(SLV_L, c) + fl(SLV_R, c) + fl(BODY_LONG, c);
      s += ln('M60 31 L47 35 L57 56 M60 31 L73 35 L63 56');
      s += '<circle cx="60" cy="63" r="2.1" fill="#000" opacity=".35"/><circle cx="60" cy="76" r="2.1" fill="#000" opacity=".35"/><circle cx="60" cy="89" r="2.1" fill="#000" opacity=".35"/>';
      s += ln('M60 31 V106');
      s += ln('M36 70 H48 M72 70 H84', LINE_SOFT);
    } else if (shape === 'blouson') {
      s += fl(SLV_L, c) + fl(SLV_R, c) + fl(BODY_STD, c);
      s += rect(42, 90, 36, 7, 2.5, dark) + rect(14, 85, 14, 6, 2.5, dark) + rect(92, 85, 14, 6, 2.5, dark);
      s += fl('M49 26 H71 V34 C64 38 56 38 49 34 Z', dark);
      s += ln('M60 32 V90');
      s += ln('M34 58 L42 60 M86 58 L78 60', LINE_SOFT);
    } else if (shape === 'jacket') {
      s += fl(SLV_L, c) + fl(SLV_R, c) + fl(BODY_STD, c) + fl(COLLAR, dark);
      s += rect(43, 54, 13, 12, 2, 'none', 'stroke="#000" stroke-opacity=".24" stroke-width="1.3"');
      s += rect(64, 54, 13, 12, 2, 'none', 'stroke="#000" stroke-opacity=".24" stroke-width="1.3"');
      s += ln('M60 32 V93');
      s += ln('M38 86 H82', LINE_SOFT);
    } else if (shape === 'shell') {
      s += fl('M40 30 C40 14 80 14 80 30 C74 36 46 36 40 30 Z', dark);
      s += fl(SLV_L, c) + fl(SLV_R, c) + fl(BODY_STD, c) + fl(COLLAR, dark);
      s += ln('M60 32 V93');
      s += ln('M53 34 V48 M67 34 V48', LINE_SOFT);
      s += ln('M38 60 H44 M82 60 H76', LINE_SOFT);
    } else if (shape === 'cardigan') {
      s += fl(SLV_L, c) + fl(SLV_R, c) + fl(BODY_STD, c);
      s += ln('M60 32 V93');
      s += '<circle cx="60" cy="48" r="2" fill="#000" opacity=".32"/><circle cx="60" cy="62" r="2" fill="#000" opacity=".32"/><circle cx="60" cy="76" r="2" fill="#000" opacity=".32"/><circle cx="60" cy="88" r="2" fill="#000" opacity=".32"/>';
      s += ln('M48 30 L60 46 L72 30', LINE_SOFT);
      s += ln('M38 86 H82', LINE_SOFT);
    } else if (shape === 'zip') {
      s += fl(SLV_L, c) + fl(SLV_R, c) + fl(BODY_STD, c);
      s += fl('M50 25 H70 V34 C64 37 56 37 50 34 Z', dark);
      s += ln('M60 30 V93');
      s += ln('M38 86 H82', LINE_SOFT);
      s += ln('M28 34 L20 86 M92 34 L100 86', LINE_SOFT);
    } else if (shape === 'blazer') {
      s += fl(SLV_L, c) + fl(SLV_R, c) + fl('M38 31 C48 25 72 25 82 31 L86 95 C74 99 46 99 34 95 Z', c);
      s += ln('M60 31 L47 35 L57 56 M60 31 L73 35 L63 56');
      s += ln('M44 76 H54 M66 76 H76', LINE_SOFT);
      s += '<circle cx="60" cy="64" r="2.1" fill="#000" opacity=".35"/><circle cx="60" cy="76" r="2.1" fill="#000" opacity=".35"/>';
      s += ln('M60 56 V94');
    } else if (shape === 'shirt-jacket') {
      s += fl(SLV_L, c) + fl(SLV_R, c) + fl(BODY_STD, c);
      s += fl('M48 27 C54 33 66 33 72 27 L76 35 L60 42 L44 35 Z', light);
      s += ln('M60 40 V93');
      s += rect(43, 55, 13, 11, 2, 'none', 'stroke="#000" stroke-opacity=".24" stroke-width="1.3"');
      s += rect(64, 55, 13, 11, 2, 'none', 'stroke="#000" stroke-opacity=".24" stroke-width="1.3"');
      s += ln('M38 88 H82', LINE_SOFT);
    } else if (shape === 'vest') {
      s += fl('M41 31 C50 26 70 26 79 31 L83 92 C72 96 48 96 37 92 Z', c);
      s += ln('M41 32 C35 44 36 56 40 64 M79 32 C85 44 84 56 80 64');
      s += ln('M60 33 V93');
      s += ln('M44 30 L60 48 L76 30', LINE_SOFT);
      s += ln('M40 86 H80', LINE_SOFT);
    } else {
      s += fl(SLV_L, c) + fl(SLV_R, c) + fl(BODY_STD, c) + fl(COLLAR, dark);
      s += ln('M60 32 V93');
    }
    return wrap(SHADOW + s);
  }

  /* ───────────── TOP ───────────── */
  function topArt(shape, c) {
    const dark = shade(c, -0.16);
    const light = shade(c, 0.3);
    const BODY = 'M39 32 C49 28 71 28 81 32 L84 95 C72 99 48 99 36 95 Z';
    const LONG = fl(SLV_L, c) + fl(SLV_R, c);
    const SHORT = fl('M39 32 L20 40 L26 58 L38 54 Z', c) + fl('M81 32 L100 40 L94 58 L82 54 Z', c);
    const CREW = 'M47 29 C52 35 68 35 73 29 L74 35 C66 40 54 40 46 35 Z';
    let s = '';

    if (shape === 'tee') {
      s += SHORT + fl(BODY, c) + fl(CREW, dark);
    } else if (shape === 'polo') {
      s += SHORT + fl(BODY, c);
      s += fl('M51 29 L60 39 L53 46 L45 32 Z', light) + fl('M69 29 L60 39 L67 46 L75 32 Z', light);
      s += ln('M60 39 V58') + '<circle cx="60" cy="46" r="1.6" fill="#000" opacity=".35"/><circle cx="60" cy="53" r="1.6" fill="#000" opacity=".35"/>';
    } else if (shape === 'shirt') {
      s += LONG + fl(BODY, c);
      s += fl('M50 27 L60 38 L52 46 L44 31 Z', light) + fl('M70 27 L60 38 L68 46 L76 31 Z', light);
      s += ln('M60 38 V96');
      s += '<circle cx="60" cy="54" r="1.5" fill="#000" opacity=".32"/><circle cx="60" cy="66" r="1.5" fill="#000" opacity=".32"/><circle cx="60" cy="78" r="1.5" fill="#000" opacity=".32"/><circle cx="60" cy="90" r="1.5" fill="#000" opacity=".32"/>';
      s += ln('M46 60 V76 M74 60 V76', LINE_SOFT);
    } else if (shape === 'hoodie') {
      s += fl('M41 32 C41 15 79 15 79 32 C72 38 48 38 41 32 Z', dark);
      s += LONG + fl(BODY, c);
      s += ln('M47 72 H73 L71 89 H49 Z');
      s += ln('M56 35 V51 M64 35 V51', LINE_SOFT);
      s += ln('M38 91 H82', LINE_SOFT);
    } else if (shape === 'sweatshirt') {
      s += LONG + fl(BODY, c) + fl(CREW, dark);
      s += ln('M38 88 H82 M14 84 H30 M90 84 H106', LINE_SOFT);
    } else if (shape === 'knit') {
      s += LONG + fl(BODY, c) + fl(CREW, dark);
      s += ln('M46 46 V92 M52 48 V95 M58 48 V96 M64 48 V96 M70 48 V95 M76 46 V92', LINE_SOFT);
      s += ln('M38 90 H82', LINE_SOFT);
    } else if (shape === 'knit-turtle') {
      s += LONG + fl(BODY, c);
      s += fl('M49 19 H71 V35 C64 40 56 40 49 35 Z', dark);
      s += ln('M55 21 V34 M60 21 V36 M65 21 V34', LINE_SOFT);
      s += ln('M46 48 V91 M54 50 V94 M66 50 V94 M74 48 V91', LINE_SOFT);
    } else if (shape === 'knit-zip') {
      s += LONG + fl(BODY, c);
      s += fl('M50 24 H70 V35 C64 38 56 38 50 35 Z', dark);
      s += ln('M60 31 V95');
      s += ln('M46 48 V90 M54 50 V94 M66 50 V94 M74 48 V90', LINE_SOFT);
    } else {
      s += LONG + fl(BODY, c) + fl(CREW, dark);
    }
    return wrap(SHADOW + s);
  }

  /* ───────────── BOTTOM ───────────── */
  function bottomArt(shape, c) {
    const dark = shade(c, -0.18);
    const light = shade(c, 0.22);
    let s = '';
    const band = (w) => rect(60 - w / 2, 21, w, 9, 2, dark);

    if (shape === 'shorts') {
      s += fl('M36 30 H84 L86 66 H62 L60 48 L58 66 H34 Z', c) + band(48);
      s += ln('M54 31 V46 M66 31 V46', LINE_SOFT);
    } else if (shape === 'cargo') {
      s += fl('M36 30 H84 L88 102 H63 L60 50 L57 102 H32 Z', c) + band(48);
      s += rect(32, 58, 16, 19, 2, light) + rect(72, 58, 16, 19, 2, light);
      s += ln('M32 64 H48 M72 64 H88 M60 31 V50 M44 34 Q47 38 44 42 M76 34 Q73 38 76 42', LINE_SOFT);
    } else if (shape === 'jogger') {
      s += fl('M38 30 H82 L78 94 L68 96 L60 46 L52 96 L42 94 Z', c) + band(46);
      s += rect(41, 94, 13, 6, 2.5, dark) + rect(66, 94, 13, 6, 2.5, dark);
      s += ln('M55 30 V44 M65 30 V44', LINE_SOFT);
    } else if (shape === 'denim') {
      s += fl('M39 30 H81 L80 102 H64 L60 46 L56 102 H40 Z', c) + band(44);
      s += ln('M44 37 Q48 42 44 46 M76 37 Q72 42 76 46 M60 33 V46');
      s += ln('M40 58 L46 60 M80 58 L74 60', LINE_SOFT);
    } else {
      /* slacks (와이드/테이퍼드 공통 와이드 실루엣) */
      s += fl('M36 30 H84 L88 102 H63 L60 50 L57 102 H32 Z', c) + band(48);
      s += ln('M55 31 V48 M65 31 V48 M52 62 L46 96 M68 62 L74 96', LINE_SOFT);
    }
    return wrap(SHADOW + s);
  }

  /* ───────────── SHOES ───────────── */
  function shoeArt(shape, c) {
    const dark = shade(c, -0.18);
    const light = shade(c, 0.3);
    const SOLE = '#efeae0';
    const SOLE_LINE = 'fill="none" stroke="#000" stroke-opacity=".12" stroke-width="1.2" stroke-linecap="round"';
    let s = '<ellipse cx="60" cy="101" rx="46" ry="4" fill="#000" opacity=".07"/>';
    const sole = fl('M14 88 C14 84 18 82 24 82 L99 82 C106 82 110 86 108 91 C107 95 102 97 96 97 L24 97 C18 97 14 93 14 88 Z', SOLE)
      + ln('M18 90.5 C30 92.5 90 92.5 105 90.5', SOLE_LINE);
    const UPPER = 'M20 84 C18 70 22 56 30 48 C34 44 44 42 50 44 C56 46 60 52 64 58 C72 66 86 70 98 74 C103 76 106 80 106 84 Z';
    const HEEL = 'M20 84 C18 70 22 56 30 48 L38 51 C31 60 29 72 30 84 Z';
    const COLLAR_LINE = 'M34 47 C40 51 48 52 54 49';
    const LACES = 'M60 56 L66 54 M66 60 L72 58 M72 64 L78 62';

    if (shape === 'boot') {
      s += fl('M26 86 V40 C26 36 29 34 33 34 H45 C49 34 51 36 51 40 V56 C62 62 84 67 97 72 C103 74 107 79 108 86 Z', c);
      s += sole;
      s += rect(24, 92, 24, 7, 2.5, dark);
      s += ln('M34 44 H44 M34 52 H44 M34 60 H44');
      s += ln('M58 62 C70 66 84 70 97 74', LINE_SOFT);
      s += ln('M51 40 V56', LINE_SOFT);
    } else if (shape === 'loafer') {
      s += fl('M18 86 C18 76 26 66 40 62 C54 58 68 52 77 46 C87 47 98 57 104 69 C107 74 108 80 108 86 Z', c);
      s += sole;
      s += ln('M52 59 C60 63 68 63 77 59');
      s += ln('M42 63 C50 66 57 66 64 65', LINE_SOFT);
      s += ln('M77 46 C78 51 82 54 89 55', LINE_SOFT);
    } else if (shape === 'sandal') {
      s += fl('M16 84 C16 88 20 91 26 92 L102 92 C106 92 108 89 107 86 C106 82 102 80 98 80 L24 80 C19 80 16 81 16 84 Z', '#d8cdb8');
      s += '<path d="M22 80 L34 62 L48 80" fill="none" stroke="' + c + '" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>';
      s += '<path d="M50 80 L62 60 L76 80" fill="none" stroke="' + c + '" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>';
      s += '<path d="M80 80 C86 72 92 66 98 62" fill="none" stroke="' + dark + '" stroke-width="7" stroke-linecap="round"/>';
      s += '<path d="M88 64 L102 54" fill="none" stroke="' + dark + '" stroke-width="5" stroke-linecap="round"/>';
    } else if (shape === 'trail') {
      s += fl(UPPER, c);
      s += fl('M82 84 C84 74 92 70 100 72 C104 74 106 80 106 84 Z', dark);
      s += fl(HEEL, dark);
      s += sole;
      s += ln('M22 93 V97 M30 93 V97 M38 93 V97 M46 93 V97 M54 93 V97 M62 93 V97 M70 93 V97 M78 93 V97 M86 93 V97 M94 93 V97 M102 93 V97');
      s += ln(COLLAR_LINE);
      s += ln(LACES);
      s += ln('M44 60 C44 72 42 78 38 82', LINE_SOFT);
    } else if (shape === 'runner') {
      s += fl(UPPER, c);
      s += fl(HEEL, dark);
      s += sole;
      s += ln('M44 58 C60 66 78 72 94 76 M48 66 C62 72 78 76 92 80', LINE_SOFT);
      s += ln(COLLAR_LINE);
      s += ln(LACES);
    } else {
      /* sneaker */
      s += fl(UPPER, c);
      s += fl(HEEL, dark);
      s += sole;
      s += ln('M88 84 C88 78 92 74 99 72');
      s += ln(COLLAR_LINE);
      s += ln(LACES);
      s += ln('M42 52 C48 50 54 52 58 56', LINE_SOFT);
    }
    return wrap(s);
  }

  /* ───────────── ACCESSORIES ───────────── */
  function accArt(shape, c) {
    const dark = shade(c, -0.2);
    const light = shade(c, 0.3);
    const metal = '#cfc8bb';
    const metalDark = '#9a9386';
    let s = '<ellipse cx="60" cy="106" rx="34" ry="4" fill="#000" opacity=".07"/>';

    if (shape === 'bag-cross') {
      s += '<path d="M24 50 C34 16 86 16 96 50" fill="none" stroke="' + dark + '" stroke-width="5" stroke-linecap="round"/>';
      s += rect(32, 46, 56, 42, 9, c);
      s += fl('M32 54 C32 48 38 46 44 46 H76 C82 46 88 48 88 54 V62 C74 70 46 70 32 62 Z', light);
      s += rect(53, 60, 14, 10, 2.5, metal);
      s += '<circle cx="60" cy="65" r="2" fill="' + metalDark + '"/>';
    } else if (shape === 'bag-tote') {
      s += '<path d="M42 50 C42 22 78 22 78 50" fill="none" stroke="' + dark + '" stroke-width="5" stroke-linecap="round"/>';
      s += fl('M27 46 H93 L86 100 H34 Z', c);
      s += ln('M30 56 H90');
      s += rect(52, 60, 16, 12, 2, light);
    } else if (shape === 'bag-backpack') {
      s += '<path d="M50 34 C50 20 70 20 70 34" fill="none" stroke="' + dark + '" stroke-width="5" stroke-linecap="round"/>';
      s += rect(28, 34, 64, 64, 20, c);
      s += rect(40, 66, 40, 24, 7, light);
      s += ln('M40 76 H80');
      s += '<path d="M28 50 C18 52 18 84 28 88" fill="none" stroke="' + dark + '" stroke-width="4" stroke-linecap="round"/>';
      s += '<path d="M92 50 C102 52 102 84 92 88" fill="none" stroke="' + dark + '" stroke-width="4" stroke-linecap="round"/>';
    } else if (shape === 'bag-shoulder') {
      s += '<path d="M44 54 C44 20 88 22 84 58" fill="none" stroke="' + dark + '" stroke-width="5" stroke-linecap="round"/>';
      s += rect(30, 50, 60, 38, 12, c);
      s += fl('M30 58 C30 52 36 50 42 50 H78 C84 50 90 52 90 58 V64 C74 72 46 72 30 64 Z', light);
      s += rect(54, 62, 12, 8, 2, metal);
    } else if (shape === 'watch') {
      s += rect(46, 12, 28, 96, 10, c);
      s += ln('M52 20 H68 M52 26 H68 M52 92 H68 M52 98 H68', LINE_SOFT);
      s += circ(60, 60, 26, metal);
      s += circ(60, 60, 21, '#f7f2e8');
      s += ln('M60 46 V60 L70 66', 'fill="none" stroke="#2a2824" stroke-opacity=".75" stroke-width="2" stroke-linecap="round"');
      s += rect(85, 56, 6, 9, 1.5, metalDark);
      s += '<circle cx="60" cy="60" r="2" fill="#2a2824" opacity=".75"/>';
    } else if (shape === 'cap') {
      s += fl('M22 70 C22 44 42 32 64 32 C86 32 100 46 100 68 Z', c);
      s += fl('M99 66 C108 68 114 72 114 77 C108 80 92 80 80 78 L80 68 Z', dark);
      s += ln('M64 33 C56 44 54 56 55 69 M64 33 C74 44 78 56 78 69', LINE_SOFT);
      s += '<circle cx="64" cy="32" r="3" fill="' + dark + '"/>';
    } else if (shape === 'beanie') {
      s += fl('M30 78 C30 46 44 28 60 28 C76 28 90 46 90 78 Z', c);
      s += ln('M44 36 C42 50 42 62 44 74 M60 30 V74 M76 36 C78 50 78 62 76 74', LINE_SOFT);
      s += rect(27, 72, 66, 14, 6, dark);
      s += ln('M34 79 V82 M42 79 V82 M50 79 V82 M58 79 V82 M66 79 V82 M74 79 V82 M82 79 V82', 'fill="none" stroke="#000" stroke-opacity=".14" stroke-width="1.2"');
    } else if (shape === 'belt') {
      s += '<circle cx="60" cy="62" r="30" fill="none" stroke="' + c + '" stroke-width="10"/>';
      s += ln('M38 40 C48 32 64 32 76 38', 'fill="none" stroke="#000" stroke-opacity=".14" stroke-width="1.2"');
      s += rect(48, 20, 24, 18, 3, metal) + rect(54, 25, 12, 8, 1.5, '#f7f2e8');
    } else if (shape === 'necklace') {
      s += '<path d="M26 34 C34 76 86 76 94 34" fill="none" stroke="' + metalDark + '" stroke-width="3.2" stroke-dasharray="1 5.5" stroke-linecap="round"/>';
      s += circ(60, 82, 9, c);
      s += circ(60, 82, 4, light);
      s += ln('M60 73 V70');
    } else if (shape === 'scarf') {
      /* 목에 한 바퀴 감긴 루프 + 늘어뜨린 두 자락 */
      s += fl('M25 44 C25 22 95 22 95 44 C95 58 78 64 60 64 C42 64 25 58 25 44 Z', c);
      s += '<path d="M41 44 C41 34 48 31 60 31 C72 31 79 34 79 44 C79 51 71 54 60 54 C49 54 41 51 41 44 Z" fill="#f3eee4"/>';
      s += ln('M25 44 C25 58 42 64 60 64 C78 64 95 58 95 44', LINE_SOFT);
      s += fl('M32 58 C38 62 48 64 56 64 L55 104 L30 104 Z', c);
      s += fl('M64 64 C72 64 82 62 88 58 L92 100 L68 100 Z', dark);
      s += ln('M36 100 V104 M42 100 V104 M48 100 V104 M73 96 V100 M79 96 V100 M85 96 V100', LINE_SOFT);
    } else {
      s += circ(60, 60, 26, c);
    }
    return wrap(s);
  }

  /* ───────────── PERFUME ───────────── */
  const PERFUME_TINTS = {
    '앰버 우디': '#b9772f', '우디 머스크': '#8a5a36', '클린 코튼': '#cfc4b0', '클린 머스크': '#cfc4b0',
    '프레시 머스크': '#a9c0d4', '플로럴 시트러스': '#d4b36a', '프루티 플로럴': '#c96b7a', '우디 아쿠아틱': '#7f9aa8',
    '우디 스파이시': '#8a5a36', '우디 레더': '#6b4a34', '앰버 우디 ': '#b9772f', '플로럴 알데하이드': '#e2c6cb',
    '우디 바닐라': '#c59a5b', '플로럴 머스크': '#d9b7be', '아로마틱 우디': '#7d8a6a', '아로마틱 앰버': '#a8733c',
    '우디 아로마틱': '#6f7d5c', '화이트 플로럴': '#e7d3d6', '시트러스 아로마틱': '#c9c06a'
  };

  function perfumeArt(family) {
    const tint = PERFUME_TINTS[family] || '#b9772f';
    const dark = shade(tint, -0.35);
    const light = shade(tint, 0.55);
    let s = '<ellipse cx="60" cy="106" rx="28" ry="4" fill="#000" opacity=".08"/>';
    s += rect(48, 14, 24, 20, 5, '#2c2a26');
    s += rect(53, 32, 14, 8, 2, '#cfc8bb');
    s += rect(38, 40, 44, 62, 10, light, 'stroke="#000" stroke-opacity=".18" stroke-width="1.3"');
    s += rect(42, 54, 36, 44, 8, tint, 'opacity=".85"');
    s += rect(47, 60, 26, 26, 3, '#f6f1e7');
    s += ln('M52 67 H68 M52 72 H68 M52 77 H62', 'fill="none" stroke="#5a544b" stroke-opacity=".6" stroke-width="1.3" stroke-linecap="round"');
    s += ln('M46 44 V52', LINE_SOFT);
    return wrap(s);
  }

  function artSVG(slot, shape, hex) {
    if (slot === 'outer') return outerArt(shape, hex);
    if (slot === 'top') return topArt(shape, hex);
    if (slot === 'bottom') return bottomArt(shape, hex);
    if (slot === 'shoes') return shoeArt(shape, hex);
    if (slot === 'perfume') return perfumeArt(shape);
    return accArt(shape, hex);
  }

  global.YOZM_ART = { artSVG: artSVG, perfumeArt: perfumeArt, shade: shade };
})(window);
