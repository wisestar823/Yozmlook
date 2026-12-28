# -*- coding: utf-8 -*-
"""요즘룩 (YOZM LOOK) Phase 11 (v5.3 · 241룩) 카탈로그 빌더.

2026-12-28 전수 검수 결과 반영 (임현규 차장 승인):
 1) 불량 2컷 제거 (243 → 241룩)
    - v8_daily_16 (#78) : 거꾸로 걸친 올리브 퀼팅 잠바
    - v7_f_02_tweed_a (#104) : 왼손 손가락 어색
    (각 룩의 assets/lookbook/<id>.jpg 삭제 · 상품 행 함께 제거)
 2) 연령 라벨 한 단계 상향 (키즈 20룩은 무변경)
    - 10대 → 20대 · 20대 → 30대 · 30대 → 40대 (신규 age_group '40대' → 필터 키 '40')
    - 기존 40대+ 27룩은 그대로 유지 (40대+ 필터 = 신규 40대 82 + 기존 40대+ 27 = 109)
    - title · age · style_note · fit_notes · notes · 상품 note 의 연령 표기 동시 치환
      (치환은 원본 age_group 기준 임시 매핑으로 정확히 1회만 이동)
    - 기존 10대 룩의 15~19세/학생/등굣길 문구는 20대 초반(대학생·캠퍼스) 표현으로 정리
 3) 뒷모습(back) 컷 분산 재배치
    - work/yozmlook_audit_1228/audit_1228.json 의 view(back/front/side) 기준
    - 맨 앞 0~2번 v10 3컷 고정 · 0~9번은 정면/측면만
    - 전체 · 여성 · 여+40대(구 30대) · 여+30대(구 20대) · 남성 · 연령 필터에서
      뒷모습 연속 노출 최소화 (시뮬레이티드 어닐링, 고정 시드)
 4) meta 갱신 (version v5.3-phase11 · total_looks 241 · stats · phase11 기록)

실행: python3 _build_p11_catalog.py
"""
import json
import math
import os
import random
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
CAT_PATH = os.path.join(ROOT, "assets", "catalog_v3.json")
LB_DIR = os.path.join(ROOT, "assets", "lookbook")
AUDIT_PATH = os.path.join(os.path.dirname(ROOT), "yozmlook_audit_1228", "audit_1228.json")

REMOVED = ["v8_daily_16", "v7_f_02_tweed_a"]
REMOVED_REASON = {
    "v8_daily_16": "거꾸로 걸친 올리브 퀼팅 잠바(앞판이 등 뒤로, 소매 비어 있음)",
    "v7_f_02_tweed_a": "손가락 길이·개수 어색(경미 의심)",
}
SHIFT = {"10대": "20대", "20대": "30대", "30대": "40대"}
V10_IDS = ["v10_f_01_fresh_mini", "v10_f_02_chic_mermaid", "v10_f_03_denim_street"]

AGE_TOKEN_RE = re.compile(r"(10대|20대|30대)(?!\+)")


def shift_tokens(s):
    """10대→20대 · 20대→30대 · 30대→40대 를 동시(1회) 치환. 40대/40대+ 는 그대로."""
    return AGE_TOKEN_RE.sub(lambda m: SHIFT[m.group(1)], s)


# 기존 10대 룩(→20대) 문구 정리: 15~19세·여학생/남학생·등굣길·학원 → 20대 초반 여성/남성·캠퍼스
TEN_REPLACE = {
    # style_note 머리
    "18~19세 여학생.": "20대 초반 여성.",
    "10대(15세~) 여성.": "20대 초반 여성.",
    "16세(15세~) 여학생.": "20대 초반 여성.",
    "17세(15세~) 여학생.": "20대 초반 여성.",
    "18세 전후 남학생.": "20대 초반 남성.",
    "10대(15세~) 남성.": "20대 초반 남성.",
    "16세(15세~) 남학생.": "20대 초반 남성.",
    "17세(15세~) 남학생.": "20대 초반 남성.",
    # style_note 본문
    "단정하고 사랑스러운 가을 등굣길 룩": "단정하고 사랑스러운 가을 캠퍼스 룩",
    "단정하고 산뜻한 등굣길 룩": "단정하고 산뜻한 캠퍼스 룩",
    "G-SHOCK과 백팩으로 학생다운 실용성을 더하고": "G-SHOCK과 백팩으로 캐주얼한 실용성을 더하고",
    # fit_notes
    "스트레이트 데님으로 10대답게 가볍습니다.": "스트레이트 데님으로 20대 초반답게 가볍습니다.",
    "로퍼로 마무리해 학원·데이트 모두 무난합니다.": "로퍼로 마무리해 학교·데이트 모두 무난합니다.",
    "단정하고 깔끔한 등굣길 모노톤 룩이에요.": "단정하고 깔끔한 캠퍼스 모노톤 룩이에요.",
    "단정하고 산뜻한 등굣길 룩이고": "단정하고 산뜻한 캠퍼스 룩이고",
    "10대 데이트·등교에 모두 어울리는 단정한 캐주얼이고": "20대 데이트·등교에 모두 어울리는 단정한 캐주얼이고",
    "편안한 등굣길 룩이에요.": "편안한 캠퍼스 룩이에요.",
    "등굣길에는 캐주얼 신발과 매치하는 게 좋고": "등굣길·캠퍼스에는 캐주얼 신발과 매치하는 게 좋고",
    # 상품 note
    "은은한 비누·솜 향 — 10대 데일리 향으로 가볍게 뿌리기 좋아요": "은은한 비누·솜 향 — 20대 데일리 향으로 가볍게 뿌리기 좋아요",
    "동글한 블랙 프레임 — 10대도 부담 없는 미니멀 안경/선글라스": "동글한 블랙 프레임 — 20대도 부담 없는 미니멀 안경/선글라스",
    "얇은 블랙 스퀘어 프레임 — 10대도 부담 없는 미니멀 안경/선글라스": "얇은 블랙 스퀘어 프레임 — 20대도 부담 없는 미니멀 안경/선글라스",
    "20대 m_20_daily_fw와 동일 향 재사용 — 10대는 11mL 미니 사이즈 추천": "30대 m_20_daily_fw와 동일 향 재사용 — 20대는 11mL 미니 사이즈 추천",
    "화이트 메탈 실버 톤 — 손목이 가는 10대는 시계줄 한 칸 조정 권장": "화이트 메탈 실버 톤 — 손목이 가는 20대는 시계줄 한 칸 조정 권장",
    "이미지의 실버 메탈 손목시계 — 카시오 MTP-1303D-7A (10대 손목에 맞게 시계줄 조정)": "이미지의 실버 메탈 손목시계 — 카시오 MTP-1303D-7A (20대 손목에 맞게 시계줄 조정)",
    "실버 메탈 손목시계 — 10대 손목에 맞게 시계줄 조정": "실버 메탈 손목시계 — 20대 손목에 맞게 시계줄 조정",
    "다크 브라운 페니 로퍼 — 10대 구두 입문으로 무난한 클래식": "다크 브라운 페니 로퍼 — 20대 구두 입문으로 무난한 클래식",
    "데이트·입시 면접 모두 무난": "데이트·면접 모두 무난",
    # look notes
    "10대(15세~) 룩도 성인과 동일하게 기본 4종 + 선택 5종(악세서리·안경/선글라스·가방·향수·벨트) 모두 활성화. 안경/선글라스는 블루엘리펀트 미니멀 프레임 1종을 실제 링크로 연결.":
        "기본 4종 + 선택 5종(악세서리·안경/선글라스·가방·향수·벨트) 모두 활성화. 안경/선글라스는 블루엘리펀트 미니멀 프레임 1종을 실제 링크로 연결.",
}


def deep_replace(obj, fn):
    """dict/list 안의 모든 문자열에 fn 적용 (새 객체 반환)."""
    if isinstance(obj, str):
        return fn(obj)
    if isinstance(obj, list):
        return [deep_replace(x, fn) for x in obj]
    if isinstance(obj, dict):
        return {k: deep_replace(v, fn) for k, v in obj.items()}
    return obj


def shift_look(l):
    """룩 1개 연령 상향 + 문구 정리 (새 dict 반환).

    - 키즈: 완전 무변경
    - 40대+: 자기 연령 표기는 유지, 상품 note 의 다른 룩 참조(예: '30대 f_30_business_fw와 동일 모델 재사용')만 함께 상향
    - 10대/20대/30대: 10대 전용 문구를 먼저 센티널로 치환한 뒤 연령 토큰을 1회만 상향
    """
    orig = l["age_group"]
    if orig == "키즈":
        return l
    if orig == "40대+":
        nl = json.loads(json.dumps(l, ensure_ascii=False))
        nl["items"] = deep_replace(nl["items"], shift_tokens)
        return nl
    if orig not in SHIFT:
        return l
    nl = json.loads(json.dumps(l, ensure_ascii=False))
    # 제목·age: 맨 앞 연령 토큰 1회
    nl["title"] = shift_tokens(nl["title"])
    if "age" in nl and nl["age"]:
        nl["age"] = shift_tokens(nl["age"])

    ten_items = sorted(TEN_REPLACE.items(), key=lambda kv: -len(kv[0]))

    def fix(s):
        saved = []
        for a, b in ten_items:
            if a in s:
                tok = "\x00%d\x00" % len(saved)
                s = s.replace(a, tok)
                saved.append(b)
        s = shift_tokens(s)
        for i, b in enumerate(saved):
            s = s.replace("\x00%d\x00" % i, b)
        return s

    nl["style_note"] = fix(nl["style_note"])
    nl["fit_notes"] = deep_replace(nl["fit_notes"], fix)
    if nl.get("notes"):
        nl["notes"] = fix(nl["notes"])
    nl["items"] = deep_replace(nl["items"], fix)
    nl["age_group"] = SHIFT[orig]
    return nl


# ── 뒷모습 분산 배치 ─────────────────────────────────────────
def max_run(seq_view):
    m = c = 0
    for v in seq_view:
        if v == "back":
            c += 1
            if c > m:
                m = c
        else:
            c = 0
    return m


def extra_runs(seq_view, target):
    """target 초과 구간의 초과분 합 (연속 2회 이상이면 가중)."""
    tot = extra = 0
    for v in seq_view:
        if v == "back":
            tot += 1
        else:
            if tot > target:
                extra += tot - target
            tot = 0
    if tot > target:
        extra += tot - target
    return extra


def arrange(looks, view):
    """looks(리스트) 순서를 구성적으로 재배열해 반환. view: id→'back'/'front'/'side'.

    구성 (수학적으로 최소 연속 노출을 달성):
    - 여+40대(구 30대) A: 뒷모습 46 · 정면 22 → 'BBF' ×22 + 'BB' 로만 배열 (연속 2 = 이론 최소)
    - 여+30대(구 20대) B: 뒷모습 53 · 정면 24 → 21개 주기(3×11 + 2×10)로 나누어 연속 3 이하
    - 전체: 정면 사이에 뒷모습 최대 2
    - 남성(뒷모습 3)은 맨 앞 3~9번 포함 분산 삽입, 30대 연령 필터의 3연속은 남+30대 정면으로 분해
    """
    rng = random.Random(20261228)
    by_id = {l["id"]: l for l in looks}
    A = [l for l in looks if l["gender"] == "f" and l["age_group"] == "40대"]
    B = [l for l in looks if l["gender"] == "f" and l["age_group"] == "30대"]
    O = [l for l in looks if l["gender"] == "f" and l["age_group"] in ("키즈", "20대", "40대+")]
    M = [l for l in looks if l["gender"] == "m"]
    A_B = [l["id"] for l in A if view[l["id"]] == "back"]
    A_F = [l["id"] for l in A if view[l["id"]] != "back"]
    B_B = [l["id"] for l in B if view[l["id"]] == "back"]
    B_F = [l["id"] for l in B if view[l["id"]] != "back"]
    O_F = [l["id"] for l in O]
    assert (len(A_B), len(A_F), len(B_B), len(B_F), len(O_F), len(M)) == (46, 22, 53, 24, 34, 62), (len(A_B), len(A_F), len(B_B), len(B_F), len(O_F), len(M))
    assert all(view[x] != "back" for x in O_F)
    assert all(x in B_F for x in V10_IDS)
    for lst in (A_B, A_F, B_B, O_F, M):
        rng.shuffle(lst)
    b_f_rest = [x for x in B_F if x not in V10_IDS]
    rng.shuffle(b_f_rest)
    B_F_rest = b_f_rest[:]

    # ── 1) f-시퀀스 슬롯 구성: 슬롯 = (앞에 놓일 뒷모습 리스트, 정면 프론트)
    #   주기 21개: 뒷모습 3×11 + 2×10 = 53 (마지막 슬롯 프론트 = B_F → 여+30대 연속 3에서 리셋)
    #   연속 3 주기 4개는 [2,1] 슬롯(한 슬롯에 뒷모습 2개)으로 합쳐 슬롯 4개·O_F 4개를 확보
    #   → 확보한 O_F 4개는 맨 앞 3~6번(여성 정면) 배치
    cycles = []  # 각 주기 = 슬롯별 뒷모습 수 리스트
    for i in range(11):
        cycles.append([2, 1] if i < 4 else [1, 1, 1])
    for _ in range(10):
        cycles.append([1, 1])
    single = []  # (gap_backs list, front_is_bf)
    for cyc in cycles:
        for ci, cl in enumerate(cyc):
            backs = [B_B.pop() for _ in range(cl)]
            single.append([backs, ci == len(cyc) - 1])  # 마지막 슬롯만 B_F 프론트
    assert len(single) == 49 and not B_B, (len(single), len(B_B))
    # 마지막 2개 단일 슬롯은 A의 마지막 BB 쌍 (마지막 A_F 뒤에 배치)
    single.append([[A_B.pop()], False])
    single.append([[A_B.pop()], False])
    assert len(single) == 51

    # ── 2) A_F 슬롯 22개를 단일 슬롯 사이에 삽입 (마지막 A_F 뒤에 단일 슬롯 3개가 남도록)
    cut_positions = []
    for j in range(1, 23):
        k = int(round(j * 49.0 / 22.0))
        cut_positions.append(k)
    assert len(set(cut_positions)) == 22 and cut_positions[-1] == 49, cut_positions
    # 프론트 자원: B_F 21 + O_F 30 (34 중 4는 맨 앞 여성 정면) = 51 단일 슬롯 프론트
    head_f = []
    for _ in range(4):
        # 맨 앞 여성 정면은 키즈가 아닌 O_F(20대·40대+)에서 고른다
        for idx, oid in enumerate(O_F):
            if "kids" not in oid:
                head_f.append(O_F.pop(idx))
                break
    assert len(head_f) == 4
    slots = []
    si = 0
    ai_cut = 0
    for k in range(0, 52):
        if ai_cut < 22 and k == cut_positions[ai_cut]:
            slots.append(([A_B.pop(), A_B.pop()], A_F.pop()))
            ai_cut += 1
        if si < 51:
            gap, is_bf = single[si]
            if is_bf:
                front = B_F_rest.pop()
            else:
                front = O_F.pop()
            slots.append((gap, front))
            si += 1
    assert not A_F and not B_F_rest and not O_F and len(slots) == 73, (len(A_F), len(B_F_rest), len(O_F), len(slots))
    # 슬롯 단위: [앞 뒷모습] + [프론트] → 아이템 id 나열 (A_F 슬롯은 gap 2개 + 프론트 1개 = 3개)
    seq = []
    # v10 3컷 맨 앞 (남성 정면 7개를 3~9번에 삽입 예정)
    seq.extend(V10_IDS)
    slot_front_idx = []  # 슬롯의 프론트 위치(seq 인덱스)
    for gap, front in slots:
        seq.extend(gap)
        slot_front_idx.append(len(seq))
        seq.append(front)
    assert len(seq) == 3 + 68 + (77 - 3) + 30  # v10 3 + A 68 + B(77-3) + O 30 (나머지 4는 맨 앞) = 175
    assert len(seq) == 175

    # ── 3) 남성 아이템 삽입
    m_back = [l["id"] for l in M if view[l["id"]] == "back"]
    m_front = [l["id"] for l in M if view[l["id"]] != "back"]
    assert len(m_back) == 3
    # 30대 남성: 정면 14 + 뒷모습 1
    m30_back = [l["id"] for l in M if l["age_group"] == "30대" and view[l["id"]] == "back"]
    m30_front = [l["id"] for l in M if l["age_group"] == "30대" and view[l["id"]] != "back"]
    m40_back = [l["id"] for l in M if l["age_group"] == "40대" and view[l["id"]] == "back"]
    m40_front = [l["id"] for l in M if l["age_group"] == "40대" and view[l["id"]] != "back"]
    m40p_back = [l["id"] for l in M if l["age_group"] == "40대+" and view[l["id"]] == "back"]
    m40p_front = [l["id"] for l in M if l["age_group"] == "40대+" and view[l["id"]] != "back"]
    mk_front = [l["id"] for l in M if l["age_group"] in ("키즈", "20대")]
    assert (len(m30_back), len(m30_front), len(m40_back), len(m40_front), len(m40p_back), len(m40p_front), len(mk_front)) == (1, 14, 1, 13, 1, 12, 20), (len(m30_back), len(m30_front), len(m40_back), len(m40_front), len(m40p_back), len(m40p_front), len(mk_front))
    for lst in (m30_front, m40_front, m40p_front, mk_front):
        rng.shuffle(lst)

    # 3a) 여+30대 연속 3 구간(11개)마다 남+30대 정면 1개를 사이에 삽입 → 30대 연령 필터 연속 2 달성
    # B 뒷모습 위치: seq 에서 여+30대 뒷모습 id
    b_ids = set(l["id"] for l in B if view[l["id"]] == "back")
    bpos = [i for i, x in enumerate(seq) if x in b_ids]
    assert len(bpos) == 53
    # 주기별로 끊기: B_F 프론트가 나오기 전까지가 한 run. bpos 를 순서대로 3개씩(3-주기) 묶어 끊는다.
    # 3주기(=연속 3) 그룹 찾기: bpos 사이에 B_F 프론트가 없는 경우가 같은 run
    bf_set = set(x for x in B_F if x not in V10_IDS)
    runs = []
    cur = [bpos[0]]
    for p in bpos[1:]:
        between = seq[cur[-1] + 1:p]
        if any(x in bf_set for x in between):
            runs.append(cur)
            cur = [p]
        else:
            cur.append(p)
    runs.append(cur)
    assert sorted(len(r) for r in runs) == [2] * 10 + [3] * 11, [len(r) for r in runs]
    inserts = {}  # index → list of ids to insert BEFORE index
    for r in runs:
        if len(r) == 3:
            inserts.setdefault(r[1], []).append(m30_front.pop())
    assert len(m30_front) == 3

    # 3b) 남성 뒷모습 3개: 각각 남+해당연령 정면으로 감싼 '정면-뒷모습-정면' 안전 블록
    triples = []
    for b, fl in ((m30_back[0], m30_front), (m40_back[0], m40_front), (m40p_back[0], m40p_front)):
        f1 = fl.pop(); f2 = fl.pop()
        triples.append([f1, b, f2])
    assert len(m30_front) == 1 and len(m40_front) == 11 and len(m40p_front) == 10
    # 3c) 남성 정면 분산 삽입
    #   맨 앞 3~9번 = 여성 정면 4개(확보한 O_F) + 남성 정면 3개(남+30대·40대·40대+ 각 1) → 맨 앞 10컷 전부 정면/측면
    head_m = [m30_front.pop(), m40_front.pop(), m40p_front.pop()]
    pool_front = m40_front + m40p_front + mk_front  # 10 + 9 + 20 = 39
    assert len(pool_front) == 39 and len(head_f) == 4
    rng.shuffle(pool_front)
    # 삽입 위치 후보: v10 3 뒤의 슬롯 프론트 뒤(비뒷모습 바로 뒤)
    front_positions = [i for i in range(3, len(seq) - 1) if view[seq[i]] != "back"]
    # 위치를 고르게 분산해 52개 삽입
    n_front = len(pool_front)
    spots = []
    step = len(front_positions) / float(n_front)
    for j in range(n_front):
        spots.append(front_positions[min(len(front_positions) - 1, int((j + 0.5) * step))])
    insert_after = {}
    for p, mid in zip(spots, pool_front):
        insert_after.setdefault(p, []).append(mid)
    # 뒷모습 안전 블록 3개: 슬롯 프론트 중 3곳 뒤에 붙임 (head 가 아닌 곳)
    block_spots = [front_positions[int(len(front_positions) * q)] for q in (0.33, 0.66, 0.9)]
    for p, blk in zip(block_spots, triples):
        insert_after.setdefault(p, []).extend(blk)
    # 3d) 최종 조립: v10 3 + 여성 정면 4 + 남성 정면 3 = 맨 앞 10컷 전부 정면/측면
    out = [seq[0], seq[1], seq[2]] + head_f + head_m
    assert len(out) == 10
    for i in range(3, len(seq)):
        out.extend(inserts.get(i, []))
        out.append(seq[i])
        out.extend(insert_after.get(i, []))
    assert len(out) == 241 and len(set(out)) == 241, (len(out), len(set(out)))
    assert all(x in by_id for x in out)
    # 검증: 모든 슬라이스 목표 달성
    checks = [
        ("all", lambda l: True, 2),
        ("f", lambda l: l["gender"] == "f", 2),
        ("m", lambda l: l["gender"] == "m", 2),
        ("f+40대", lambda l: l["gender"] == "f" and l["age_group"] == "40대", 2),
        ("f+30대", lambda l: l["gender"] == "f" and l["age_group"] == "30대", 3),
        ("30대", lambda l: l["age_group"] == "30대", 2),
        ("40대", lambda l: l["age_group"] == "40대", 2),
        ("40대+", lambda l: l["age_group"] in ("40대", "40대+"), 2),
    ]
    for name, pred, target in checks:
        sv = [view[x] for x in out if pred(by_id[x])]
        mr = max_run(sv)
        if mr > target:
            raise SystemExit("arrange check failed: %s maxrun=%d target=%d" % (name, mr, target))
    assert [view[x] for x in out[:10]].count("back") == 0
    return [by_id[x] for x in out]


def run_report(looks, view):
    def rep(name, sub):
        sv = [view[l["id"]] for l in sub]
        return "%s n=%d back=%d maxrun=%d extra=%d" % (
            name, len(sub), sum(1 for v in sv if v == "back"), max_run(sv),
            0)
    rows = []
    rows.append(rep("전체", looks))
    rows.append(rep("여성", [l for l in looks if l["gender"] == "f"]))
    rows.append(rep("남성", [l for l in looks if l["gender"] == "m"]))
    for ag in ("키즈", "10대", "20대", "30대", "40대", "40대+"):
        rows.append(rep("연령 " + ag, [l for l in looks if l["age_group"] == ag]))
    for g in ("f", "m"):
        for ag in ("키즈", "20대", "30대", "40대", "40대+"):
            rows.append(rep("%s+%s" % (g, ag), [l for l in looks if l["gender"] == g and l["age_group"] == ag]))
    return rows


def main():
    cat = json.load(open(CAT_PATH, encoding="utf-8"))
    looks = cat["looks"]
    if len(looks) != 243:
        raise SystemExit("expected 243 looks, got %d (already built?)" % len(looks))
    audit = json.load(open(AUDIT_PATH, encoding="utf-8"))
    view = {x["id"]: x["view"] for x in audit["looks"]}

    print("== BEFORE: age_group 분포 ==")
    from collections import Counter
    cnt0 = Counter(l["age_group"] for l in looks)
    print(dict(cnt0))
    print("views:", dict(Counter(view[l["id"]] for l in looks)))

    # 1) 불량 2컷 제거
    removed = []
    for rid in REMOVED:
        hit = [l for l in looks if l["id"] == rid]
        assert len(hit) == 1, rid
        removed.append({"id": rid, "title": hit[0]["title"], "reason": REMOVED_REASON[rid],
                        "items": sum(1 for v in hit[0]["items"].values() if v)})
        img = os.path.join(ROOT, "assets", "lookbook", rid + ".jpg")
        if os.path.exists(img):
            os.remove(img)
            print("removed image:", os.path.relpath(img, ROOT))
    looks = [l for l in looks if l["id"] not in REMOVED]
    assert len(looks) == 241

    # 2) 연령 상향
    shifted = [shift_look(l) for l in looks]
    # 키즈 무변경 검증
    for a, b in zip(looks, shifted):
        if a["age_group"] == "키즈":
            assert a == b, a["id"]
    looks = shifted
    print("== AFTER: age_group 분포 ==")
    print(dict(Counter(l["age_group"] for l in looks)))

    # 3) 뒷모습 분산 재배치
    order_before = [l["id"] for l in looks]
    looks = arrange(looks, view)
    assert [l["id"] for l in looks[:3]] == V10_IDS
    assert all(view[l["id"]] != "back" for l in looks[:10]), [view[l["id"]] for l in looks[:10]]
    print("== AFTER 배치 뒤집모습 분포 ==")
    for r in run_report(looks, view):
        print(" ", r)

    # 4) meta 갱신
    meta = cat["meta"]
    items_total = sum(1 for l in looks for v in l["items"].values() if v)
    with_url = sum(1 for l in looks for v in l["items"].values() if v and v.get("product_url"))
    verified = sum(1 for l in looks for v in l["items"].values() if v and v.get("link_verified"))
    botblocked = sum(1 for l in looks for v in l["items"].values() if v and v.get("http_status") == 403)
    nodl = sum(1 for l in looks for v in l["items"].values() if v and not v.get("product_url"))
    meta["version"] = "v5.3-phase11"
    meta["updated_at"] = "2026-12-28"
    meta["total_looks"] = len(looks)
    meta["age_groups"] = ["키즈", "10대", "20대", "30대", "40대", "40대+"]
    meta["stats"] = {
        "items_total": items_total,
        "items_with_url": with_url,
        "links_verified_http200_or_content": verified,
        "links_pdp_but_botblocked": botblocked,
        "links_no_deeplink": nodl,
        "unique_products": len({(v["brand"], v["model_name"], v.get("product_url")) for l in looks for v in l["items"].values() if v}),
    }
    meta["lookbook_style"] = (meta["lookbook_style"]
                              .replace("= 243 cuts", "= 243 cuts → Phase 11 v5.3 241 cuts (불량 2컷 v8_daily_16·v7_f_02_tweed_a 제거 · 연령 한 단계 상향 · 뒷모습 분산 배치 · 2026-12-28)"))
    # phase11 기록
    agc = Counter(l["age_group"] for l in looks)
    meta["phase11"] = {
        "built_at": "2026-12-28",
        "mode": "cleanup + age shift + back-view redistribution",
        "removed_looks": removed,
        "age_shift": {"10대→20대": True, "20대→30대": True, "30대→40대": True, "키즈": "유지", "40대+": "유지(기존 27룩)"},
        "age_group_after": {"키즈": agc.get("키즈", 0), "10대": agc.get("10대", 0), "20대": agc.get("20대", 0),
                            "30대": agc.get("30대", 0), "40대": agc.get("40대", 0), "40대+": agc.get("40대+", 0)},
        "filter_40": agc.get("40대", 0) + agc.get("40대+", 0),
        "back_view_order": "audit_1228.json view 기준 — 0~2 v10 고정 · 0~9 정면/측면만 · 전체/여성/여+40대(구 30대)/여+30대(구 20대)/연령 필터 뒷모습 연속 최소화",
        "total_looks": len(looks),
        "items_total": items_total,
        "items_with_url": with_url,
    }

    cat["meta"] = meta
    cat["looks"] = looks
    with open(CAT_PATH, "w", encoding="utf-8") as f:
        json.dump(cat, f, ensure_ascii=False, indent=1)
    print("wrote", os.path.relpath(CAT_PATH, ROOT))
    print("looks:", len(looks), "items_total:", items_total, "with_url:", with_url,
          "null_rows:", nodl, "unique_products:", meta["stats"]["unique_products"])
    print("order head:", [l["id"] for l in looks[:12]])


if __name__ == "__main__":
    main()
